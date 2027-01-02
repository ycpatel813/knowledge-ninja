"""Original greedy speculative-decoding lab with synthetic bigram logits."""
from dataclasses import dataclass, asdict
import argparse, json, platform, time, statistics
import numpy as np

VOCAB = 64

class Target:
    def __init__(self):
        # Synthetic logits: unique greedy next ID for every possible last ID.
        self.logits = np.full((VOCAB, VOCAB), -4., dtype=np.float32)
        self.logits[np.arange(VOCAB), (np.arange(VOCAB) + 1) % VOCAB] = 4.
        self.calls = self.positions = 0

    def __call__(self, ids):
        # One vectorized evaluation gives one logit row per input position.
        # For this bigram model, only the last ID conditions the next one.
        self.calls += 1
        self.positions += len(ids)
        return self.logits[np.asarray(ids, dtype=np.int64)]

@dataclass
class Result:
    output: list[int]
    calls: int
    positions: int
    proposed: int = 0
    accepted: int = 0
    corrections: int = 0
    bonus: int = 0

def target_only(prompt, n):
    target = Target()
    output = list(prompt)
    for _ in range(n):
        output.append(int(target([output[-1]])[0].argmax()))
    return Result(output[len(prompt):], target.calls, target.positions)

def draft_next(last, quality):
    # Controlled error locations, NOT real assistant LLMs.
    wrong = quality == 'poor' or (quality == 'mixed' and last % 3 == 2)
    return (last + (2 if wrong else 1)) % VOCAB

def speculative(prompt, n, k=4, quality='mixed'):
    if n < 0 or k < 1 or not prompt:
        raise ValueError('non-empty prompt, n >= 0 and k >= 1 required')
    target = Target()
    output = list(prompt)
    proposed = accepted = corrections = bonus = 0
    goal = len(prompt) + n
    while len(output) < goal:
        remaining = goal - len(output)
        candidates = []
        last = output[-1]
        for _ in range(min(k, remaining)):
            last = draft_next(last, quality)
            candidates.append(last)
        proposed += len(candidates)
        # One target call evaluates current last token plus ALL candidates.
        # Row i predicts candidate i; final row predicts the bonus token.
        verified = target([output[-1]] + candidates).argmax(axis=1)
        for i, candidate in enumerate(candidates):
            if candidate != int(verified[i]):
                output.append(int(verified[i]))
                corrections += 1
                break   # discard the rejected candidate and all later guesses
            output.append(candidate)
            accepted += 1
        else:
            if len(output) < goal:
                output.append(int(verified[len(candidates)]))
                bonus += 1
    return Result(output[len(prompt):], target.calls, target.positions,
                  proposed, accepted, corrections, bonus)

def benchmark():
    prompt, n, k = [0], 32, 4
    baseline = target_only(prompt, n)
    rows = {}
    for quality in ('perfect', 'mixed', 'poor'):
        result = speculative(prompt, n, k, quality)
        assert result.output == baseline.output
        assert result.accepted + result.corrections + result.bonus == n
        times = []
        for _ in range(21):
            t=time.perf_counter_ns()
            speculative(prompt, n, k, quality)
            times.append((time.perf_counter_ns()-t)/1e6)
        rows[quality] = {**asdict(result), 'median_ms': statistics.median(times),
                         'acceptance_pct': round(100*result.accepted/result.proposed,1)}
    base_times = []
    for _ in range(21):
        t=time.perf_counter_ns();target_only(prompt,n)
        base_times.append((time.perf_counter_ns()-t)/1e6)
    return dict(python=platform.python_version(), numpy=np.__version__, prompt=prompt,
                new_tokens=n, draft_k=k, baseline={**asdict(baseline),
                'median_ms':statistics.median(base_times)}, scenarios=rows)

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--json', default=None)
    args=parser.parse_args()
    output=benchmark()
    if args.json:
        with open(args.json,'w',encoding='utf-8') as f: json.dump(output,f,indent=2)
    print(f"Python {output['python']} | NumPy {output['numpy']} | CPU")
    print('Synthetic bigram model | 32 new IDs | k=4 | 21 repeats')
    print('Baseline target calls:',output['baseline']['calls'])
    for name,row in output['scenarios'].items():
        print(f"{name:>7}: target calls={row['calls']:2d} | verified positions={row['positions']:3d} | accepted={row['accepted']:2d}/{row['proposed']:3d} ({row['acceptance_pct']}%) | corrections={row['corrections']:2d} | bonus={row['bonus']:2d} | exact match PASS")
    print('Same output:',output['baseline']['output'])
    print('Timings are local toy-model wall time, NOT an LLM speed benchmark.')
