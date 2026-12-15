"""Causal readouts. All features are available after processing each evidence block."""

import torch
from torch import nn
from torch.nn import functional as F

# Same vector inputs for hybrid_mlp versus hybrid_gru. The shuffled control
# scrambles earlier observations only, keeping the initial and current fixed.
ARMS = (
    "question",
    "confidence",
    "confidence_gru",
    "embeds_gru",
    "static",
    "two",
    "mean",
    "local_gru",
    "global_gru",
    "delta_gru",
    "hybrid_mlp",
    "hybrid_gru",
    "hybrid_lstm",
    "shuffled_gru",
)


def features(arm, a):
    h = F.layer_norm(a["global_h"], (a["global_h"].size(-1),))
    local = F.layer_norm(a["local_h"], (h.size(-1),))
    prev = torch.cat((h[:1], h[:-1]))
    if arm == "question":
        return local[0].expand_as(local)
    if arm.startswith("confidence"):
        return a["stats"]
    if arm == "embeds_gru":
        return F.layer_norm(a["pooled"], (h.size(-1),))
    if arm == "static":
        return h
    if arm == "two":
        return torch.cat((prev, h), dim=-1)
    if arm == "mean":
        return h.cumsum(0) / torch.arange(1, len(h) + 1, device=h.device)[:, None]
    if arm == "local_gru":
        return local
    if arm == "global_gru":
        return h
    if arm == "delta_gru":
        return h - prev
    if arm not in ARMS:
        raise ValueError("Unknown arm")
    return torch.cat((h, local, h - prev), dim=-1)


class Tracker(nn.Module):
    def __init__(self, arm, width, hidden):
        super().__init__()
        self.project = nn.Sequential(nn.Linear(width, hidden), nn.GELU(), nn.LayerNorm(hidden))
        self.shuffled = arm == "shuffled_gru"
        if arm.endswith(("_gru", "_lstm")):
            cell = nn.LSTM if arm.endswith("_lstm") else nn.GRU
            self.core = cell(hidden, hidden, batch_first=True)
        else:
            # Parameter-matched pointwise MLP control against the one-layer GRU.
            self.core = nn.Sequential(
                nn.Linear(hidden, 3 * hidden), nn.GELU(), nn.Linear(3 * hidden, hidden)
            )
        self.head = nn.Linear(hidden, 6)

    def forward(self, x):
        x = self.project(x)
        if self.shuffled:
            steps = []
            for t in range(x.size(1)):
                gen = torch.Generator().manual_seed(274 + t)
                interior = torch.randperm(max(0, t - 1), generator=gen).tolist()
                order = [0] + [i + 1 for i in interior] + [t] if t else [0]
                steps.append(self.core(x[:, order])[0][:, -1])
            h = torch.stack(steps, 1)
        elif isinstance(self.core, nn.Sequential):
            h = self.core(x)
        else:
            h = self.core(x)[0]
        # First logit forecasts current correctness. The next four logits
        # describe joint correctness. The last predicts a warranted change.
        return self.head(h)


def loss(score, y, joint, update):
    use = y >= 0
    cost = F.binary_cross_entropy_with_logits(score[..., 0][use], y[use].float())
    valid = joint >= 0
    if valid.any():
        cost = cost + F.cross_entropy(score[..., 1:5][valid], joint[valid])
    changes = update >= 0
    if changes.any():
        cost = cost + F.binary_cross_entropy_with_logits(
            score[..., 5][changes], update[changes].float()
        )
    return cost
