import torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.checkpoint import checkpoint as grad_checkpoint
# ══════════════════════════════════════════════════════════════════════════
#  ARCHITECTURE — OncoBridge-MMCAT v7
#
#  Components and why each exists:
#
#  1. GeneImportanceLayer (T-GEM inspired):
#     T-GEM learns gene-specific Query/Key/Value weights — each gene has its
#     own Q/K/V projection. We approximate this with a simpler learnable
#     sigmoid gate per gene. The gate starts at sigmoid(1.5)=0.82 (mostly
#     open), and during training learns to amplify informative genes and
#     suppress noisy ones. This is a dynamic refinement on top of our static
#     variance-based selection. Cost: num_genes params per modality (tiny).
#
#  2. ModalityEncoder (CNN + Transformer):
#     - Linear(1 → E): projects each scalar gene value into embed space
#     - Conv1d (stride=16): compresses gene sequence into shorter token seq
#       (e.g. 8000 genes → 500 tokens). Without this, self-attention on 8000
#       tokens would be 64M attention elements per head — too slow.
#     - CLS token: learnable summary token for the modality (like BERT CLS)
#     - TransformerEncoder (6 layers): models gene-gene interactions within
#       one modality. Uses pre-norm (norm_first=True) for training stability.
#
#  3. CrossModalAttention4 (4-modality):
#     Each modality attends to the concatenated sequences of ALL other 3.
#     This captures cross-omics interactions:
#       - mRNA attends to CNV+Mut+Meth: "which genes are expressed AND
#         amplified AND hypomethylated?" (triple evidence for oncogenes)
#       - Meth attends to mRNA+CNV+Mut: "which silenced genes also have CNV
#         loss?" (tumor suppressor evidence)
#     4 cross-attention layers lets information propagate fully across modalities.
#
#  4. GatedFusion4 (4-way soft gating):
#     Learns per-sample, per-modality weights.
#     For brain cancer: methylation and mRNA may dominate.
#     For skin cancer: mutation burden dominates.
#     The gate learns this automatically from data.
#
#  5. Classifier: 5×E → 2E → E → num_classes
#     Input = [cls_mrna | cls_cnv | cls_mut | cls_meth | fused] = 5×384 = 1920
#     Kept deep enough to separate 31 classes but not so deep as to overfit.
# ══════════════════════════════════════════════════════════════════════════


class GeneImportanceLayer(nn.Module):
    """
    Per-gene learnable sigmoid gate. T-GEM inspired.
    init_val=1.5 → sigmoid(1.5)=0.818 (mostly open at start).
    Network learns to close gate on noisy/irrelevant genes.
    """
    def __init__(self, num_genes, init_val=1.5):
        super().__init__()
        self.logits = nn.Parameter(torch.full((num_genes,), init_val))

    def forward(self, x):
        # x: (B, G) — gene expression values
        # gate: (G,) — per-gene importance in (0, 1)
        return x * torch.sigmoid(self.logits)


class ModalityEncoder(nn.Module):
    """
    Single-modality encoder: GeneGate → Linear → CNN → CLS + TransformerEncoder
    Same design as v3 which achieved 91.94%. Proven architecture.
    """
    def __init__(self, num_genes, embed_dim, num_heads, num_layers,
                 cnn_kernel, cnn_stride, ff_dim, dropout,
                 gate_init=1.5, use_ckpt=False):
        super().__init__()
        self.use_ckpt = use_ckpt

        # T-GEM inspired gene importance gating
        self.gene_gate = GeneImportanceLayer(num_genes, init_val=gate_init)

        # Project each scalar gene value into embed_dim space
        # Each gene becomes a vector of size embed_dim
        self.input_proj = nn.Linear(1, embed_dim)

        # 1D CNN: compresses gene sequence to manageable token count
        # Without this: 8000 genes → 8000 tokens → O(64M) attention per head
        # With stride=16: 8000 genes → ~500 tokens → O(250K) attention per head
        self.cnn = nn.Sequential(
            nn.Conv1d(embed_dim, embed_dim,
                      kernel_size=cnn_kernel, stride=cnn_stride,
                      padding=cnn_kernel // 2),
            nn.GELU(),
            nn.BatchNorm1d(embed_dim),
        )

        # CLS token — global summary learnable vector for this modality
        self.cls_token = nn.Parameter(torch.randn(1, 1, embed_dim) * 0.02)

        # Positional embedding sized to compressed sequence length
        compressed = (num_genes + cnn_kernel // 2 * 2 - cnn_kernel) // cnn_stride + 1 + 1
        self.pos_emb = nn.Parameter(torch.randn(1, compressed, embed_dim) * 0.02)

        # Pre-norm TransformerEncoder (norm_first=True = more stable training)
        enc_layer = nn.TransformerEncoderLayer(
            d_model=embed_dim, nhead=num_heads,
            dim_feedforward=ff_dim, dropout=dropout,
            batch_first=True, norm_first=True,
        )
        self.transformer = nn.TransformerEncoder(enc_layer, num_layers=num_layers)
        self.norm = nn.LayerNorm(embed_dim)

    def _tfm(self, x): return self.transformer(x)

    def forward(self, x):
        # x: (B, G)
        x = self.gene_gate(x)            # per-gene importance weighting
        x = x.unsqueeze(-1)              # (B, G, 1)
        x = self.input_proj(x)           # (B, G, E)
        x = x.transpose(1, 2)           # (B, E, G) for Conv1d
        x = self.cnn(x)                 # (B, E, G//stride)
        x = x.transpose(1, 2)           # (B, G//stride, E)

        B = x.size(0)
        cls = self.cls_token.expand(B, -1, -1)
        x = torch.cat([cls, x], dim=1)
        x = x + self.pos_emb[:, :x.size(1), :]

        if self.use_ckpt and self.training:
            x = grad_checkpoint(self._tfm, x, use_reentrant=False)
        else:
            x = self._tfm(x)

        return self.norm(x)              # (B, T+1, E)


class CrossModalAttention4(nn.Module):
    """
    4-modality cross-modal attention.
    Each modality queries the concatenated sequences of all other 3 modalities.
    Per-modality FFNs (not shared) — each modality learns its own post-attn transform.
    """
    def __init__(self, embed_dim, num_heads, ff_dim, dropout):
        super().__init__()
        mods = ['mrna', 'cnv', 'mut', 'meth']

        self.cross_attns = nn.ModuleDict({
            m: nn.MultiheadAttention(embed_dim, num_heads,
                                     dropout=dropout, batch_first=True)
            for m in mods
        })
        self.q_norms = nn.ModuleDict({m: nn.LayerNorm(embed_dim) for m in mods})

        def make_ffn():
            return nn.Sequential(
                nn.Linear(embed_dim, ff_dim), nn.GELU(), nn.Dropout(dropout),
                nn.Linear(ff_dim, embed_dim), nn.Dropout(dropout),
            )
        self.ffns      = nn.ModuleDict({m: make_ffn() for m in mods})
        self.ffn_norms = nn.ModuleDict({m: nn.LayerNorm(embed_dim) for m in mods})

    def forward(self, mrna_seq, cnv_seq, mut_seq, meth_seq):
        seqs = {'mrna': mrna_seq, 'cnv': cnv_seq, 'mut': mut_seq, 'meth': meth_seq}
        out  = {}

        for m, q_seq in seqs.items():
            # Context = concat of the OTHER THREE modalities' full sequences
            others = torch.cat([s for k, s in seqs.items() if k != m], dim=1)

            # Pre-norm cross-attention
            q = self.q_norms[m](q_seq)
            h, _ = self.cross_attns[m](q, others, others, need_weights=False)
            attn_out = q_seq + h           # residual

            # Pre-norm FFN
            h2 = self.ffns[m](self.ffn_norms[m](attn_out))
            out[m] = attn_out + h2         # residual

        return out['mrna'], out['cnv'], out['mut'], out['meth']


class GatedFusion4(nn.Module):
    """
    4-modality gated fusion.
    Learns per-sample weights for each modality via softmax gate.
    For brain cancer, methylation may dominate.
    For skin cancer, mutation burden may dominate.
    The gate learns this from data — no hard coding needed.
    """
    def __init__(self, embed_dim):
        super().__init__()
        # Input: 4 CLS tokens concatenated = 4*E
        # Output: 4 scalar gate scores → softmax → weighted sum
        self.gate = nn.Linear(embed_dim * 4, 4)

    def forward(self, cls_mrna, cls_cnv, cls_mut, cls_meth):
        # cls_*: (B, E)
        concat = torch.cat([cls_mrna, cls_cnv, cls_mut, cls_meth], dim=-1)  # (B, 4E)
        gates  = F.softmax(self.gate(concat), dim=-1)                        # (B, 4)

        # Weighted sum of the 4 CLS tokens
        fused = (gates[:, 0:1] * cls_mrna +
                 gates[:, 1:2] * cls_cnv  +
                 gates[:, 2:3] * cls_mut  +
                 gates[:, 3:4] * cls_meth)  # (B, E)
        return fused, gates


class OncoBridgeMMCAT_v7(nn.Module):
    """
    OncoBridge Multi-Modal Cross-Attention Transformer v7
    4 modalities: mRNA + CNV + Mutation + DNA Methylation

    Forward pass:
      [mRNA]  → GeneGate → CNN → Transformer(6L) → mrna_seq (B, T_m, E)
      [CNV]   → GeneGate → CNN → Transformer(6L) → cnv_seq  (B, T_c, E)
      [Mut]   → GeneGate → CNN → Transformer(6L) → mut_seq  (B, T_u, E)
      [Meth]  → GeneGate → CNN → Transformer(6L) → meth_seq (B, T_e, E)
          ↓
      CrossModalAttention × 4 layers:
        each modality attends to concat(other 3 sequences)
          ↓
      CLS tokens: cls_m, cls_c, cls_u, cls_e = each (B, E)
          ↓
      GatedFusion: fused = softmax_gate(cls_m, cls_c, cls_u, cls_e) → (B, E)
          ↓
      Concat: [cls_m | cls_c | cls_u | cls_e | fused] → (B, 5E)
          ↓
      Classifier: 5E → 2E → E → num_classes
    """
    def __init__(self, cfg):
        super().__init__()
        E   = cfg['embed_dim']
        H   = cfg['num_heads']
        NL  = cfg['num_encoder_layers']
        NC  = cfg['num_cross_layers']
        K   = cfg['cnn_kernel']
        S   = cfg['cnn_stride']
        FF  = cfg['ff_dim']
        D   = cfg['dropout']
        GI  = cfg['gate_init']
        UC  = cfg['use_grad_ckpt']

        self.mrna_enc = ModalityEncoder(cfg['num_mrna_genes'], E, H, NL, K, S, FF, D, GI, UC)
        self.cnv_enc  = ModalityEncoder(cfg['num_cnv_genes'],  E, H, NL, K, S, FF, D, GI, UC)
        self.mut_enc  = ModalityEncoder(cfg['num_mut_genes'],  E, H, NL, K, S, FF, D, GI, UC)
        self.meth_enc = ModalityEncoder(cfg['num_meth_genes'], E, H, NL, K, S, FF, D, GI, UC)

        # 4 cross-modal attention layers
        self.cross_layers = nn.ModuleList([
            CrossModalAttention4(E, H, FF, D) for _ in range(NC)
        ])

        # 4-way gated fusion
        self.fusion = GatedFusion4(E)

        # Classifier: input = 5 × E (4 CLS + 1 fused)
        self.classifier = nn.Sequential(
            nn.LayerNorm(E * 5),
            nn.Linear(E * 5, E * 2),
            nn.GELU(),
            nn.Dropout(D),
            nn.Linear(E * 2, E),
            nn.GELU(),
            nn.Dropout(D),
            nn.Linear(E, cfg['num_classes']),
        )

    def forward(self, mrna, cnv, mut, meth):
        # Encode each modality
        mrna_seq = self.mrna_enc(mrna)
        cnv_seq  = self.cnv_enc(cnv)
        mut_seq  = self.mut_enc(mut)
        meth_seq = self.meth_enc(meth)

        # Cross-modal attention (N layers)
        for layer in self.cross_layers:
            mrna_seq, cnv_seq, mut_seq, meth_seq = layer(
                mrna_seq, cnv_seq, mut_seq, meth_seq)

        # Extract CLS tokens (position 0 of each sequence)
        cls_m = mrna_seq[:, 0]   # (B, E)
        cls_c = cnv_seq[:,  0]
        cls_u = mut_seq[:,  0]
        cls_e = meth_seq[:, 0]

        # Gated fusion
        fused, gates = self.fusion(cls_m, cls_c, cls_u, cls_e)

        # Classifier
        combined = torch.cat([cls_m, cls_c, cls_u, cls_e, fused], dim=-1)
        return self.classifier(combined)


# ── Instantiate ───────────────────────────────────────────────────────────
