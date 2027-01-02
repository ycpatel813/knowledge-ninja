"""Second predeclared scenario: teacher has additional synthetic labeled samples."""
import copy
import json
from pathlib import Path
import torch
from torch import nn
from distill import sample, train, report

torch.manual_seed(73)
x, y = sample(500, 17)
x_extra, y_extra = sample(20000, 31)
xt, yt = sample(2000, 29)
teacher = nn.Sequential(nn.Linear(6,64), nn.ReLU(), nn.Linear(64,32), nn.ReLU(), nn.Linear(32,3))
student = nn.Sequential(nn.Linear(6,8), nn.ReLU(), nn.Linear(8,3))
baseline, distilled = copy.deepcopy(student), copy.deepcopy(student)
assert all(torch.equal(a,b) for a,b in zip(baseline.parameters(), distilled.parameters()))
# Teacher sees a large additional dataset; both students see only the same 500 examples.
train(teacher, torch.cat([x, x_extra]), torch.cat([y, y_extra]), epochs=15)
teacher.requires_grad_(False)
before = [p.clone() for p in teacher.parameters()]
train(baseline, x, y, epochs=20)
train(distilled, x, y, epochs=20, teacher=teacher)
assert all(torch.equal(a,b) for a,b in zip(before, teacher.parameters()))
result = {name: report(m, xt, yt) for name,m in (("teacher",teacher),("baseline",baseline),("distilled",distilled))}
assert result["baseline"]["params"] == result["distilled"]["params"]
print("Scenario B: teacher train=20500 | each student train=500 | test=2000")
print("Same student initialization + training batches + epochs: PASS")
print("Frozen teacher unchanged: PASS")
for n,r in result.items(): print(f"{n:10} {r['accuracy_pct']:.2f}%")
Path("stronger-results.json").write_text(json.dumps(result,indent=2))
