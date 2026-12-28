from collections import defaultdict
gold = {'A', 'C'}
ranked = ['B', 'A', 'C']
allowed = {'A', 'C'}
precision = len(set(ranked) & gold) / len(ranked)
recall = len(set(ranked) & gold) / len(gold)
rr = 1 / next(i for i, doc in enumerate(ranked, 1) if doc in gold)
fused = defaultdict(float)
for ranks in [['B', 'A', 'C'], ['C', 'A', 'B']]:
    # Synthetic rankings for pedagogy. In production enforce ACL before retrieval.
    for i, doc in enumerate((d for d in ranks if d in allowed), 1):
        fused[doc] += 1 / (60 + i)
assert abs(precision - 2/3) < 1e-9
assert recall == 1 and rr == 0.5
assert 'B' not in fused and abs(fused['A'] - fused['C']) < 1e-10
print('Precision@3:', precision)
print('Recall@3:', recall)
print('Reciprocal rank:', rr)
print('RRF authorized:', dict(fused))
print('PASS')
