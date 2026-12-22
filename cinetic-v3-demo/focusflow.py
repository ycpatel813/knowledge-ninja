"""Original 12-second product-concept film for Knowledge Ninja.
Uses Cinetic Studio's official stage renderer and easing helpers.
Run: python focusflow.py --accent mint --output focusflow.mp4
"""
import argparse, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent / 'upstream/skills/cinetic-studio/scripts'))
import stage as st

W, H, FPS, SECONDS = 1920, 1080, 30, 12
FONTS = '/usr/share/fonts/truetype/dejavu/'
def font(n,bold=False):
    return ImageFont.truetype(FONTS+('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'), n)
F={n:font(n) for n in [26,30,34,42,48,56]}
B={n:font(n,True) for n in [24,30,34,44,52,64,76,90,104]}
WHITE=(245,248,251); MUTED=(154,175,193); NAVY=(10,19,32)
Y,X=np.mgrid[0:H,0:W]
glow=np.exp(-((X-1350)**2/(2*730**2)+(Y-520)**2/(2*550**2)))
BG=np.stack([10+glow*13,19+glow*27,32+glow*38],-1).astype(np.uint8)
def text(d, xy, s, f, fill=WHITE, anchor='lt'):
    d.text(xy,s,font=f,fill=fill,anchor=anchor)
def card(d, box, color=(25,43,60), outline=(59,83,99), r=28):
    d.rounded_rectangle(box,radius=r,fill=color,outline=outline,width=2)

def make_scene(accent):
    def scene(t, frame):
        im=Image.fromarray(BG.copy());d=ImageDraw.Draw(im)
        # soft background grid, original vector artwork only
        for x in range(0,W,120): d.line((x,0,x,H),fill=(20,32,44),width=1)
        for y in range(0,H,120): d.line((0,y,W,y),fill=(20,32,44),width=1)
        text(d,(80,70),'FOCUSFLOW',B[30],accent)
        text(d,(1840,70),'PRODUCT CONCEPT',F[26],MUTED,'rt')
        if t<3:
            p=st.arrive(t,0.05,0.75)
            text(d,(960,int(290+(1-p)*90)),'Too many tasks?',B[104],WHITE,'mt')
            text(d,(960,445),'Turn chaos into clarity.',F[48],MUTED,'mt')
            for i,label in enumerate(['Inbox','Bug fix','Release','Review','Planning']):
                z=st.settle(t,.42+i*.16,1.20+i*.16)
                xx=int(230+i*292+(1-z)*130); yy=int(620+(1-z)*110)
                if z>0:
                    card(d,(xx,yy,xx+260,yy+152));text(d,(xx+25,yy+28),label,B[30],WHITE)
                    d.line((xx+25,yy+92,xx+190,yy+92),fill=accent,width=8)
        elif t<8.4:
            p=st.travel(t,3,3.7)
            text(d,(105,180),'One clear workflow.',B[76],WHITE)
            text(d,(108,283),'Plan. Act. Complete.',F[42],MUTED)
            cols=['TO DO','IN PROGRESS','DONE'];xxs=[104,694,1284]
            boardY=int(410+(1-p)*100)
            for x,col in zip(xxs,cols):
                card(d,(x,boardY,x+532,920),color=(15,30,44),outline=(48,70,86))
                text(d,(x+28,boardY+33),col,B[30],accent)
            for i,(x,yy,label) in enumerate([(104,boardY+110,'Write release notes'),(104,boardY+225,'Review accessibility'),(694,boardY+110,'Test new feature')]):
                card(d,(x+24,yy,x+508,yy+96),color=(30,49,66),r=18)
                text(d,(x+46,yy+29),label,B[24],WHITE)
            travel=st.travel(t,4.5,5.7)
            travel2=st.travel(t,6.1,7.3)
            xx=int(st.mix(128,718,travel)+st.mix(0,590,travel2)); yy=int(boardY+350-125*travel)
            card(d,(xx,yy,xx+484,yy+100),color=(40,65,73),outline=accent,r=18)
            text(d,(xx+22,yy+31),'Deploy v1.0',B[30],WHITE)
            if travel2>.98: text(d,(xx+444,yy+31),'✓',B[30],accent,'rt')
        else:
            p=st.arrive(t,8.4,9.2)
            cx,cy=960,443
            rad=int(108*p)
            d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill=(25,48,60),outline=accent,width=5)
            if p>.3:
                d.line((cx-49,cy+1,cx-11,cy+42,cx+57,cy-40),fill=accent,width=15,joint='curve')
            text(d,(960,615),'Make work flow.',B[90],WHITE,'mt')
            text(d,(960,748),'FOCUSFLOW  •  Motion design from code',F[34],MUTED,'mt')
        d.line((80,1002,1840,1002),fill=(54,78,95),width=2)
        text(d,(80,1028),'ORIGINAL DEMO  /  KNOWLEDGE NINJA',F[26],MUTED)
        return np.asarray(im,dtype=np.uint8)
    return scene

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--accent',choices=['mint','coral'],default='mint')
    ap.add_argument('--output',default='focusflow.mp4')
    args=ap.parse_args()
    accent=(80,236,183) if args.accent=='mint' else (255,131,112)
    st.render(make_scene(accent),args.output,SECONDS,width=W,height=H,fps=FPS,samples=1,crf=19,threads=4,cuts=[90,252],check=lambda f: print(f'frame {f:03d}/{FPS*SECONDS}',flush=True))
    print('Cinetic render complete:',args.output)
