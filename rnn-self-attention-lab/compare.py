"""Companion lab: plain tanh RNN vs one final-query attention row."""
import argparse
import json
import time
from pathlib import Path
import numpy as np

CLASSES, INPUT, HIDDEN = 8, 10, 24
SEEDS = (11, 22, 33)
LENGTHS = (8, 32, 64, 128)
STEPS, BATCH, TRAIN_LENGTH = 400, 64, 32

def make_batch(rng, batch, length):
    tokens = rng.integers(CLASSES, size=(batch, length-1))
    x = np.zeros((batch, length, INPUT))
    x[:, :-1, :CLASSES] = np.eye(CLASSES)[tokens]
    x[:, 0, CLASSES] = 1
    x[:, -1, CLASSES + 1] = 1
    return x, tokens[:, 0]

def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def init(kind, rng):
    def w(a, b):
        return rng.normal(0, 1/np.sqrt(a), (a,b))
    if kind == "rnn":
        return dict(Wx=w(INPUT,HIDDEN), Wh=w(HIDDEN,HIDDEN), bh=np.zeros(HIDDEN),
                    Wo=w(HIDDEN,CLASSES), bo=np.zeros(CLASSES))
    return dict(Wq=w(INPUT,HIDDEN), Wk=w(INPUT,HIDDEN), Wv=w(INPUT,HIDDEN),
                Wo=w(HIDDEN,CLASSES), bo=np.zeros(CLASSES))

def forward(kind, p, x):
    if kind == "rnn":
        h = np.zeros((len(x), HIDDEN))
        states = [h]
        for t in range(x.shape[1]):
            h = np.tanh(x[:,t] @ p["Wx"] + h @ p["Wh"] + p["bh"])
            states.append(h)
        return h @ p["Wo"] + p["bo"], (h, states)
    q = x[:,-1] @ p["Wq"]
    k, v = x @ p["Wk"], x @ p["Wv"]
    a = softmax(np.einsum("bd,btd->bt", q,k)/np.sqrt(HIDDEN))
    h = np.einsum("bt,btd->bd",a,v)
    return h @ p["Wo"] + p["bo"], (h,q,k,v,a)

def loss_grad(kind,p,x,y):
    logits, cache = forward(kind,p,x)
    probs = softmax(logits)
    loss = -np.log(probs[np.arange(len(y)),y]+1e-30).mean()
    dz = probs.copy()
    dz[np.arange(len(y)),y] -= 1
    dz /= len(y)
    g = {n:np.zeros_like(v) for n,v in p.items()}
    h = cache[0]
    g["Wo"],g["bo"] = h.T @ dz, dz.sum(axis=0)
    dh = dz @ p["Wo"].T
    if kind=="rnn":
        states = cache[1]
        for t in reversed(range(x.shape[1])):
            d = dh*(1-states[t+1]**2)
            g["Wx"] += x[:,t].T @ d
            g["Wh"] += states[t].T @ d
            g["bh"] += d.sum(axis=0)
            dh = d @ p["Wh"].T
    else:
        _,q,k,v,a=cache
        da = np.einsum("bd,btd->bt",dh,v)
        ds=a*(da-(a*da).sum(axis=1,keepdims=True))/np.sqrt(HIDDEN)
        dq=np.einsum("bt,btd->bd",ds,k)
        dk=ds[:,:,None]*q[:,None,:]
        dv=a[:,:,None]*dh[:,None,:]
        g["Wq"]=x[:,-1].T@dq
        g["Wk"]=x.reshape(-1,INPUT).T@dk.reshape(-1,HIDDEN)
        g["Wv"]=x.reshape(-1,INPUT).T@dv.reshape(-1,HIDDEN)
    return loss,g

def gradcheck():
    rng = np.random.default_rng(10)
    x,y = make_batch(rng,4,6)
    for kind in ("rnn","attention"):
        p=init(kind,rng)
        _,g=loss_grad(kind,p,x,y)
        for n in p:
            for i in range(min(4,p[n].size)):
                pos=np.unravel_index(i,p[n].shape)
                old=p[n][pos]; eps=1e-5
                p[n][pos]=old+eps; a=loss_grad(kind,p,x,y)[0]
                p[n][pos]=old-eps; b=loss_grad(kind,p,x,y)[0]
                p[n][pos]=old
                np.testing.assert_allclose((a-b)/(2*eps),g[n][pos],atol=1e-7,rtol=1e-5)
    print("Finite-difference checks: PASS")

def train(kind,seed,steps):
    p=init(kind,np.random.default_rng(seed))
    rng=np.random.default_rng(seed+1000)
    m={n:np.zeros_like(v) for n,v in p.items()}
    v={n:np.zeros_like(w) for n,w in p.items()}
    for step in range(1,steps+1):
        x,y=make_batch(rng,BATCH,TRAIN_LENGTH)
        loss,g=loss_grad(kind,p,x,y)
        norm=np.sqrt(sum(np.sum(a*a) for a in g.values()))
        if norm>1:
            g={n:a/norm for n,a in g.items()}
        for n in p:
            m[n]=.9*m[n]+.1*g[n]
            v[n]=.999*v[n]+.001*g[n]**2
            p[n]-=.003*(m[n]/(1-.9**step))/(np.sqrt(v[n]/(1-.999**step))+1e-8)
    return p

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--steps",type=int,default=STEPS)
    parser.add_argument("--out",default="results.json")
    args=parser.parse_args()
    gradcheck()
    results={}
    for kind in ("rnn","attention"):
        rows=[]
        for seed in SEEDS:
            p=train(kind,seed,args.steps)
            print(kind,seed,"parameters",sum(w.size for w in p.values()))
            vals={}
            for length in LENGTHS:
                x,y=make_batch(np.random.default_rng(seed+length+2000),512,length)
                scores,_=forward(kind,p,x)
                acc=float((scores.argmax(axis=1)==y).mean())
                for _ in range(3): forward(kind,p,x[:BATCH])
                times=[]
                for _ in range(15):
                    start=time.perf_counter()
                    forward(kind,p,x[:BATCH])
                    times.append((time.perf_counter()-start)*1000)
                vals[str(length)]={"accuracy":acc,"cpu_median_ms_batch64":float(np.median(times))}
                print(f"  length={length:3d} accuracy={acc*100:.2f}%")
            rows.append({"seed":seed,"parameters":sum(w.size for w in p.values()),"metrics":vals})
        results[kind]=rows
    for kind,rows in results.items():
        print(kind,"mean %:",*[round(100*np.mean([r["metrics"][str(l)]["accuracy"] for r in rows]),2) for l in LENGTHS])
    Path(args.out).write_text(json.dumps(results,indent=2)+"\n")

if __name__=="__main__":
    main()
