"""CPU knowledge distillation on deterministic synthetic multiclass data."""
import copy
import json
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.benchmark import Timer

torch.set_num_threads(1)
torch.manual_seed(73)
T, ALPHA = 3.0, 0.5

def sample(n, seed):
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, 6, generator=g)
    a, b, c, d, e, f = x.T
    logits = torch.stack((1.7*a*b + c - 0.6*f,
                          1.3*b*d - a + 0.4*e,
                          1.4*torch.sin(c+d)+0.8*e-0.7*b), 1)
    y = torch.multinomial(F.softmax(logits, dim=1), 1, generator=g).squeeze(1)
    return x, y

def train(model, x, y, epochs, teacher=None):
    opt = torch.optim.Adam(model.parameters(), lr=0.01)
    rng = torch.Generator().manual_seed(99)
    for _ in range(epochs):
        for batch in torch.randperm(len(x), generator=rng).split(64):
            xb, yb = x[batch], y[batch]
            z = model(xb)
            hard = F.cross_entropy(z, yb)
            if teacher is not None:
                with torch.no_grad():
                    q = F.softmax(teacher(xb) / T, dim=1)
                soft = F.kl_div(F.log_softmax(z / T, dim=1), q, reduction="batchmean") * T**2
                loss = (1 - ALPHA) * hard + ALPHA * soft
            else:
                loss = hard
            opt.zero_grad()
            loss.backward()
            opt.step()
    return model.eval()

@torch.inference_mode()
def report(model, x, y):
    pred = model(x).argmax(dim=1)
    acc = (pred == y).float().mean().item()
    params = sum(p.numel() for p in model.parameters())
    size = sum(p.numel()*p.element_size() for p in model.parameters())
    probe = x[:128]
    for _ in range(20):
        model(probe)
    timer = Timer(stmt="model(probe)", globals={"model": model, "probe": probe}, num_threads=1)
    median_us = timer.blocked_autorange(min_run_time=0.5).median * 1e6
    return {"accuracy_pct": round(acc*100, 2), "params": params, "fp32_parameter_bytes": size,
            "median_batch128_us": round(median_us, 2)}

def main():
    x, y = sample(3000, 17)
    xt, yt = sample(2000, 29)
    teacher = nn.Sequential(nn.Linear(6,64), nn.ReLU(), nn.Linear(64,32), nn.ReLU(), nn.Linear(32,3))
    student = nn.Sequential(nn.Linear(6,8), nn.ReLU(), nn.Linear(8,3))
    baseline, distilled = copy.deepcopy(student), copy.deepcopy(student)
    assert all(torch.equal(a,b) for a,b in zip(baseline.parameters(), distilled.parameters()))
    train(teacher, x, y, epochs=30)
    teacher.requires_grad_(False)
    before = [p.clone() for p in teacher.parameters()]
    train(baseline, x, y, epochs=20)
    train(distilled, x, y, epochs=20, teacher=teacher)
    assert all(torch.equal(a,b) for a,b in zip(before, teacher.parameters()))
    result = {name: report(m, xt, yt) for name,m in (("teacher",teacher),("baseline",baseline),("distilled",distilled))}
    assert result["baseline"]["params"] == result["distilled"]["params"]
    assert result["teacher"]["params"] > result["distilled"]["params"]
    print(f"PyTorch {torch.__version__} | CPU | threads={torch.get_num_threads()}")
    print("Train=3000 | Test=2000 | Three classes | T=3 | alpha=0.5")
    print("Same student initialization + training batches + epochs: PASS")
    print("Frozen teacher unchanged: PASS")
    print("Model       Accuracy     Params    FP32 bytes    Median batch128")
    for n, r in result.items():
        print(f"{n:10} {r['accuracy_pct']:8.2f}% {r['params']:9d} {r['fp32_parameter_bytes']:13d} {r['median_batch128_us']:13.2f} us")
    print("Student architectures and parameter counts identical: PASS")
    Path("results.json").write_text(json.dumps(result, indent=2))
if __name__ == "__main__":
    main()
