"""Tiny causal Transformer, from random weights, using only NumPy.

Synthetic word-token grammar; no external model or dataset.
Every training step updates token/position embeddings, Q/K/V/O,
two layer norms, residual feed-forward layers, final norm and vocabulary head.
"""
from pathlib import Path
import json
import numpy as np

SEED = 20261230
STYLES = ("please", "kindly", "quickly", "simply", "now")
CONTEXTS = ("today", "again", "once", "here", "next")
RULES = {
    ("red", "fruit"): "cherry",
    ("red", "vehicle"): "firetruck",
    ("blue", "fruit"): "blueberry",
    ("blue", "vehicle"): "submarine",
    ("green", "fruit"): "pear",
    ("green", "vehicle"): "tractor",
    ("yellow", "fruit"): "banana",
    ("yellow", "vehicle"): "taxi",
}
VOCAB = ["<bos>", "<eos>", "ask", "->", *STYLES, *CONTEXTS,
         "red", "blue", "green", "yellow", "fruit", "vehicle", *RULES.values()]
TOKEN_ID = {token: i for i, token in enumerate(VOCAB)}
L = 8  # the input window; the full example has 9 tokens
D = 32
H = 64
ANSWER_POSITION = 6  # x[6] == '->'; target is x[7]


def encode(words):
    return np.array([TOKEN_ID[w] for w in words.split()] if isinstance(words, str)
                    else [TOKEN_ID[w] for w in words], dtype=np.int64)


def decode(ids):
    return " ".join(VOCAB[int(i)] for i in ids)


def dataset():
    train, validation = [], []
    for i, style in enumerate(STYLES):
        for j, context in enumerate(CONTEXTS):
            for (color, category), answer in RULES.items():
                row = encode(("<bos>", style, context, "ask", color, category,
                              "->", answer, "<eos>"))
                # Hold out WHOLE prefix combinations, not random duplicate rows.
                (validation if i == j else train).append(row)
    train, validation = np.stack(train), np.stack(validation)
    assert not {tuple(x) for x in train} & {tuple(x) for x in validation}
    return train, validation


def softmax(x):
    x = x - x.max(axis=-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=-1, keepdims=True)


def layer_norm(x, gain, bias):
    z = x - x.mean(axis=-1, keepdims=True)
    inv = 1.0 / np.sqrt(np.mean(z*z, axis=-1, keepdims=True) + 1e-5)
    z = z * inv
    return z * gain + bias, (z, inv, gain)


def ln_backward(dy, cache):
    z, inv, gain = cache
    dg = (dy*z).sum(axis=(0,1))
    db = dy.sum(axis=(0,1))
    dz = dy*gain
    dx = inv * (dz - dz.mean(axis=-1, keepdims=True)
                - z*(dz*z).mean(axis=-1, keepdims=True))
    return dx, dg, db


def mm_grad(x, dy):
    return x.reshape(-1, x.shape[-1]).T @ dy.reshape(-1, dy.shape[-1])


class TinyTransformer:
    def __init__(self):
        rng = np.random.default_rng(SEED)
        def w(i, o):
            return rng.normal(0, 1/np.sqrt(i), (i,o))
        self.p = {
            "E": rng.normal(0, 0.1, (len(VOCAB), D)),
            "P": rng.normal(0, 0.1, (L,D)),
            "Wq": w(D,D), "Wk": w(D,D), "Wv": w(D,D), "Wo": w(D,D),
            "W1": w(D,H), "b1": np.zeros(H), "W2": w(H,D), "b2": np.zeros(D),
            "g1": np.ones(D), "n1": np.zeros(D),
            "g2": np.ones(D), "n2": np.zeros(D),
            "gf": np.ones(D), "nf": np.zeros(D),
            "Wout": w(D,len(VOCAB)), "bout": np.zeros(len(VOCAB)),
        }

    def forward(self, ids):
        p = self.p
        t = ids.shape[1]
        x = p["E"][ids] + p["P"][None,:t]
        u, c1 = layer_norm(x, p["g1"], p["n1"])
        q, k, v = u@p["Wq"], u@p["Wk"], u@p["Wv"]
        scores = q @ k.swapaxes(-1,-2) / np.sqrt(D)
        causal = np.triu(np.ones((t,t), dtype=bool), 1)
        weights = softmax(np.where(causal, -np.inf, scores))
        a = weights@v
        r = x + a@p["Wo"]
        s, c2 = layer_norm(r, p["g2"], p["n2"])
        pre = s@p["W1"] + p["b1"]
        h = np.maximum(pre, 0)
        z = r + h@p["W2"] + p["b2"]
        n, cf = layer_norm(z, p["gf"], p["nf"])
        logits = n@p["Wout"] + p["bout"]
        return logits, (ids, u, c1, q, k, v, weights, a, s, c2, pre, h, n, cf)

    def loss(self, ids, targets, gradients=False):
        logits, cache = self.forward(ids)
        probs = softmax(logits)
        b, t = ids.shape
        row, col = np.arange(b)[:,None], np.arange(t)[None,:]
        value = -np.log(np.maximum(probs[row,col,targets], 1e-300)).mean()
        if not gradients:
            return float(value)
        p = self.p
        g = {}
        ids, u, c1, q, k, v, w, a, s, c2, pre, h, n, cf = cache
        dl = probs.copy()
        dl[row,col,targets] -= 1
        dl /= b*t
        g["Wout"] = mm_grad(n, dl)
        g["bout"] = dl.sum(axis=(0,1))
        dz, g["gf"], g["nf"] = ln_backward(dl@p["Wout"].T, cf)
        g["W2"] = mm_grad(h, dz)
        g["b2"] = dz.sum(axis=(0,1))
        dpre = (dz@p["W2"].T)*(pre>0)
        g["W1"] = mm_grad(s, dpre)
        g["b1"] = dpre.sum(axis=(0,1))
        dr_ff, g["g2"], g["n2"] = ln_backward(dpre@p["W1"].T, c2)
        dr = dz + dr_ff
        g["Wo"] = mm_grad(a, dr)
        da = dr@p["Wo"].T
        dw = da@v.swapaxes(-1,-2)
        dv = w.swapaxes(-1,-2)@da
        # Softmax Jacobian-vector product; masked weights are exactly zero.
        ds = w * (dw - (w*dw).sum(axis=-1, keepdims=True))
        dq = ds@k / np.sqrt(D)
        dk = ds.swapaxes(-1,-2)@q / np.sqrt(D)
        g["Wq"] = mm_grad(u, dq)
        g["Wk"] = mm_grad(u, dk)
        g["Wv"] = mm_grad(u, dv)
        du = dq@p["Wq"].T + dk@p["Wk"].T + dv@p["Wv"].T
        dx_att, g["g1"], g["n1"] = ln_backward(du, c1)
        dx = dr + dx_att
        g["E"] = np.zeros_like(p["E"])
        np.add.at(g["E"], ids, dx)
        g["P"] = np.zeros_like(p["P"])
        g["P"][:t] = dx.sum(axis=0)
        return float(value), g

    def generate(self, prompt, max_new_tokens=2):
        ids = encode(prompt).tolist()
        result = []
        for _ in range(max_new_tokens):
            logits, _ = self.forward(np.array([ids[-L:]]))
            token = int(logits[0,-1].argmax())
            result.append(VOCAB[token])
            ids.append(token)
            if VOCAB[token] == "<eos>":
                break
        return " ".join(result)


def evaluate(model, rows):
    logits, _ = model.forward(rows[:,:-1])
    pred = logits[:,ANSWER_POSITION].argmax(axis=-1)
    correct = int((pred == rows[:,ANSWER_POSITION+1]).sum())
    return {"loss": model.loss(rows[:,:-1], rows[:,1:]),
            "answer_correct": correct, "total": len(rows),
            "answer_accuracy": correct / len(rows)}


def verify_causality(model, row):
    left = row[:-1].copy()[None,:]
    right = left.copy()
    right[:,4:] = TOKEN_ID["blue"]
    a, _ = model.forward(left)
    b, _ = model.forward(right)
    np.testing.assert_allclose(a[:,:4], b[:,:4], rtol=0, atol=1e-12)
    return True


def gradient_check(model, rows):
    x, y = rows[:3,:-1], rows[:3,1:]
    _, gradients = model.loss(x, y, True)
    rng = np.random.default_rng(44)
    worst = 0.0
    for name, arr in model.p.items():
        for _ in range(3):
            idx = tuple(rng.integers(s) for s in arr.shape)
            orig = arr[idx]
            arr[idx] = orig + 1e-5
            plus = model.loss(x,y)
            arr[idx] = orig - 1e-5
            minus = model.loss(x,y)
            arr[idx] = orig
            approx = (plus-minus)/2e-5
            exact = gradients[name][idx]
            error = abs(approx-exact)
            worst = max(worst, error)
            assert error < 2e-6, (name, idx, exact, approx, error)
    return worst


def main():
    train, val = dataset()
    model = TinyTransformer()
    rng = np.random.default_rng(SEED+1)
    n_params = sum(v.size for v in model.p.values())
    check = gradient_check(model, train)
    assert verify_causality(model, val[0])
    print(f"Vocab={len(VOCAB)} Params={n_params:,} Train={len(train)} Validation={len(val)}")
    print(f"Gradient finite-difference max abs error: {check:.3e}; causal mask PASS")
    n_steps = 400
    m = {k:np.zeros_like(v) for k,v in model.p.items()}
    v = {k:np.zeros_like(w) for k,w in model.p.items()}
    sample_rows = val[[0,7,14,19,30]]
    prompts = [decode(row[:7]) for row in sample_rows]
    expected = [decode(row[7:]) for row in sample_rows]
    before_samples = [model.generate(s) for s in prompts]
    history = []
    checkpoints = {0, 25,50,100,150,200,300,400}
    weights_before = {k:v.copy() for k,v in model.p.items()}
    for step in range(n_steps+1):
        if step in checkpoints:
            tr, va = evaluate(model, train), evaluate(model, val)
            history.append({"step":step, "train":tr, "validation":va})
            print(f"step={step:03d} train_loss={tr['loss']:.4f} val_loss={va['loss']:.4f} val_answer={va['answer_correct']}/{va['total']}", flush=True)
        if step == n_steps:
            break
        batch = train[rng.integers(len(train), size=32)]
        _, grads = model.loss(batch[:,:-1], batch[:,1:], True)
        t = step+1
        for k,w in model.p.items():
            m[k] = .9*m[k] + .1*grads[k]
            v[k] = .999*v[k] + .001*grads[k]**2
            w -= .004*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    assert verify_causality(model, val[0])
    assert all(np.any(model.p[k] != init) for k,init in weights_before.items())
    samples = [{"prompt":s, "expected":e, "before":b, "after":model.generate(s)}
               for s,e,b in zip(prompts,expected,before_samples)]
    for row in samples:
        print(f"Prompt: {row['prompt']} | expected: {row['expected']} | before: {row['before']} | after: {row['after']}")
    result = {"seed":SEED,"vocab":VOCAB,"params":n_params,"train_count":len(train),
              "validation_count":len(val),"architecture":{"layers":1,"head_count":1,"hidden_width":D,
              "feed_forward_width":H,"context":L},"history":history,"samples":samples,
              "gradient_check_max_abs_error":check,"causality_check":True,
              "all_parameter_arrays_updated":True,"split":"i==j style-context combinations held out; no exact row overlap",
              "example":decode(train[0]), "example_ids":train[0].tolist()}
    Path("results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    np.savez_compressed("weights.npz", **model.p)
    Path("train.txt").write_text("\n".join(map(decode,train))+"\n",encoding="utf-8")
    Path("validation.txt").write_text("\n".join(map(decode,val))+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
