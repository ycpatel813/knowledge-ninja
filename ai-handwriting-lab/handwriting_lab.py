"""Original toy 3-NN digit demonstration. Requires Pillow."""
import json, random
from math import dist
from pathlib import Path
from PIL import Image, ImageDraw
DATA=json.loads("{\"train\":{\"1\":[[[[34,38],[50,19],[50,81]]],[[[31,36],[48,22],[51,80]],[[33,81],[69,81]]]],\"7\":[[[[22,24],[75,24],[46,81]]],[[[28,26],[73,24],[45,81]],[[37,51],[62,52]]]],\"9\":[[[[74,42],[65,22],[44,21],[29,34],[32,50],[46,56],[65,49],[73,37],[70,66],[57,82]]],[[[68,42],[65,25],[49,21],[33,27],[30,44],[42,55],[63,50],[70,40],[68,69],[53,84]]]]},\"tests\":{\"A\":{\"target\":7,\"strokes\":[[[23,29],[36,26],[60,24],[76,25],[65,47],[55,62],[48,79]]]},\"B\":{\"target\":9,\"strokes\":[[[69,37],[61,23],[45,20],[31,30],[28,44],[38,54],[53,55],[67,47],[72,35],[73,55],[69,70],[58,82]]]},\"C\":{\"target\":1,\"strokes\":[[[23,29],[46,24],[70,24],[63,41],[57,56],[54,72],[53,81]]]}}}")
def pixels(strokes,width=7):
    im=Image.new('L',(100,100)); d=ImageDraw.Draw(im); r=width/2
    for s in strokes:
        d.line([tuple(p) for p in s],fill=255,width=width,joint='curve')
        for x,y in s: d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    crop=im.crop(im.getbbox()); crop.thumbnail((18,18),Image.Resampling.LANCZOS)
    grid=Image.new('L',(20,20)); grid.paste(crop,((20-crop.width)//2,(20-crop.height)//2))
    return list(grid.tobytes())

# Additional labeled training shapes only. None of these are test strokes.
ANGLED_ONES = [
    [[(29,36),(57,21),(56,43),(53,63),(54,83)]],
    [[(24,38),(48,27),(64,22),(59,52),(58,81)]],
]
# Three earlier demo drawings and three additional fixed test drawings.
HOLDOUT = DATA["tests"] | {
    "D": {"target":1, "strokes":[[(23,34),(42,24),(66,20),(64,39),(61,56),(57,83)]]},
    "E": {"target":7, "strokes":[[(21,24),(68,23),(76,27),(62,47),(46,79)],[(38,49),(65,48)]]},
    "F": {"target":9, "strokes":[[(68,42),(62,24),(49,22),(34,29),(30,43),(37,52),(52,56),(69,47),(70,36),(69,63),(62,83)]]},
}

def variants(templates, count, seed):
    rng=random.Random(seed)
    examples=[]
    for label, shapes in templates.items():
        for shape in shapes:
            for _ in range(count):
                sx=rng.uniform(.84,1.16)
                sy=rng.uniform(.9,1.1)
                shear=rng.uniform(-.20,.20)
                strokes=[[(round(50+sx*(x-50)+shear*(y-50)+rng.randint(-3,3)),
                           round(50+sy*(y-50)+rng.randint(-3,3))) for x,y in stroke] for stroke in shape]
                examples.append((int(label),pixels(strokes,rng.randint(5,10)),strokes))
    return examples

def predict(p, examples):
    nearest=sorted((dist(p, data),i,label) for i,(label,data,_) in enumerate(examples))[:3]
    votes=[row[2] for row in nearest]
    return {"guess":max(votes,key=votes.count), "votes":votes}

def compare(extra_variants=8):
    baseline=variants(DATA["train"],12,17)
    expanded=baseline+variants({1:ANGLED_ONES},extra_variants,31)
    tests={}
    for key,case in HOLDOUT.items():
        p=pixels(case["strokes"])
        tests[key]={"target":case["target"],"before":predict(p,baseline),"after":predict(p,expanded)}
    return {"before_examples":len(baseline),"after_examples":len(expanded),"tests":tests,
            **{f"{stage}_correct":sum(r[stage]["guess"]==r["target"] for r in tests.values())
               for stage in ("before","after")}}

if __name__=="__main__":
    from argparse import ArgumentParser
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--extra-variants",type=int,default=8,help="Variants per new training template")
    parser.add_argument("--json",action="store_true",help="Print machine-readable measured results")
    args=parser.parse_args()
    if not 0<=args.extra_variants<=100:
        parser.error("--extra-variants must be between 0 and 100")
    results=compare(args.extra_variants)
    if args.json:
        print(json.dumps(results,indent=2))
    else:
        print("Training examples:",results["before_examples"],"->",results["after_examples"])
        print("Case  Truth  Before  After")
        for key,row in results["tests"].items():
            print(f"{key:4}  {row['target']:5}  {row['before']['guess']:6}  {row['after']['guess']:5}")
        total=len(results["tests"])
        print(f"Correct: {results['before_correct']}/{total} -> {results['after_correct']}/{total}")
        print("Toy test only; not a benchmark.")
