#!/usr/bin/env python3
"""Code-rendered reference plates for Webtoon Studio (v1.5.0).

Portable: every font comes from ../../assets/fonts (SIL OFL 1.1), no
system font paths, no owner machine paths. Lettering on plates 05-08,
11 (new half), 22 (PASS half) and 23-25 is drawn by the SAME engine
the skill uses (scripts/lettering_core.py) and every DO example is
run through its checker before it is saved, so a plate can never
teach what a gate fails. DON'T examples print the gate codes the
checker actually returns.

Plates 12 and 17-20 re-use the owner's thumbnails already inside the
committed plate files (left column); only their notes are redrawn.
If a committed plate is missing, the thumbnail slot says so.

Run:  python3 make_plates.py [--out DIR] [--only 05,06]
"""
import math, os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import lettering_core as core   # noqa: E402
import letter as letter_cli     # noqa: E402
OUT = HERE
W = 1000
INK=(28,32,44); PAPER=(252,250,246); MUT=(95,102,120); LINE=(28,32,44)
TEAL=(20,150,150); CORAL=(235,95,80); AMBER=(240,175,55); GREEN=(70,165,95)
BLUE=(70,115,210); PINK=(240,140,175); LILAC=(150,130,215); CREAM=(255,243,214)
PALE=(232,238,248); RED=(205,45,45)
FD=os.path.join(REPO,"assets","fonts")
_FC={}
def F(sz,bold=False,obl=False):
    key=(sz,bold,obl)
    if key not in _FC:
        n=("comicneue/ComicNeue-Bold.ttf" if bold else
           "comicneue/ComicNeue-Italic.ttf" if obl else
           "comicneue/ComicNeue-Regular.ttf")
        _FC[key]=ImageFont.truetype(os.path.join(FD,n),sz)
    return _FC[key]
def canvas(h,title,sub):
    im=Image.new("RGB",(W,h),PAPER); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,92],fill=INK)
    d.text((36,16),title,font=F(34,True),fill=(255,255,255))
    d.text((36,58),sub,font=F(20),fill=(200,210,230))
    d.text((36,h-34),"Code-rendered plate - copy the structure, not a style. See README.md in this folder.",font=F(16),fill=MUT)
    return im,d
FOOT="Code-rendered plate - copy the structure, not a style. See README.md in this folder."
def _trim(im):
    """Cut empty paper between the last content and the footer, so no plate
    ships with a blank band (v1.5.0 review: 05/06/07 had 300-500px of it)."""
    import numpy as np
    a=np.asarray(im.convert("RGB")).astype(int)
    h=a.shape[0]; body=a[:h-50]
    diff=np.abs(body-np.array(PAPER)).sum(axis=2)>24
    rows=np.where(diff.any(axis=1))[0]
    last=int(rows.max()) if len(rows) else 120
    newh=min(h,last+30+50)
    if newh>=h-4: return im
    out=Image.new("RGB",(im.width,newh),PAPER)
    out.paste(im.crop((0,0,im.width,last+30)),(0,0))
    ImageDraw.Draw(out).text((36,newh-34),FOOT,font=F(16),fill=MUT)
    return out
def save(im,name):
    im=_trim(im)
    p=os.path.join(OUT,name)
    im.save(p,optimize=True)
    print(name,im.size,os.path.getsize(p)//1024,"KB")
def wrap(d,txt,x,y,w,sz=21,bold=False,color=INK,lh=None,align="left",obl=False):
    f=F(sz,bold,obl); lh=lh or int(sz*1.32)
    # wrap by pixel width
    words,lines,cur=txt.split(),[],""
    for wd in words:
        t=(cur+" "+wd).strip()
        if d.textlength(t,font=f)<=w or not cur: cur=t
        else: lines.append(cur); cur=wd
    if cur: lines.append(cur)
    for i,ln in enumerate(lines):
        xx=x if align=="left" else x+(w-d.textlength(ln,font=f))/2
        d.text((xx,y+i*lh),ln,font=f,fill=color)
    return y+len(lines)*lh
def box(d,xy,fill=(255,255,255),outline=LINE,width=3,r=14):
    d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=width)
def arrow(d,a,b,color=INK,width=5):
    d.line([a,b],fill=color,width=width)
    ang=math.atan2(b[1]-a[1],b[0]-a[0])
    for s in (2.65,-2.65):
        d.line([b,(b[0]+20*math.cos(ang+s),b[1]+20*math.sin(ang+s))],fill=color,width=width)
def face(d,cx,cy,r,skin=(255,214,170),expr="calm"):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=skin,outline=LINE,width=3)
    d.ellipse([cx-r*.45,cy-r*.25,cx-r*.2,cy],fill=INK)
    d.ellipse([cx+r*.2,cy-r*.25,cx+r*.45,cy],fill=INK)
    if expr=="shock": d.ellipse([cx-r*.18,cy+r*.3,cx+r*.18,cy+r*.65],outline=INK,width=3)
    elif expr=="sad": d.arc([cx-r*.35,cy+r*.35,cx+r*.35,cy+r*.85],200,340,fill=INK,width=3)
    else: d.arc([cx-r*.35,cy+r*.05,cx+r*.35,cy+r*.6],20,160,fill=INK,width=3)
def slime(d,cx,base,r,color=TEAL,expr="calm"):
    pts=[]
    for i in range(41):
        t=math.pi*i/40
        pts.append((cx+r*math.cos(t),base-r*1.25*math.sin(t)))
    d.polygon(pts+[(cx+r,base),(cx-r,base)],fill=color,outline=LINE,width=3)
    face(d,cx,base-r*.62,int(r*.48),skin=color,expr=expr)
def person(d,cx,base,h,color=BLUE,skin=(255,214,170)):
    r=h*.16; face(d,cx,base-h+r,int(r),skin=skin)
    d.polygon([(cx-r*1.5,base),(cx-r*.8,base-h+2*r),(cx+r*.8,base-h+2*r),(cx+r*1.5,base)],fill=color,outline=LINE,width=3)
def bubble_text(d,cx,cy,txt,sz=22,bold=False,obl=False,color=INK):
    lines=txt.split("\n"); f=F(sz,bold,obl)
    for i,ln in enumerate(lines):
        d.text((cx-d.textlength(ln,font=f)/2,cy+(i-(len(lines)-1)/2)*sz*1.3-sz*.55),ln,font=f,fill=color)
def oval_bubble(d,xy,txt,sz=22):
    d.ellipse(xy,fill=(255,255,255),outline=LINE,width=3)
    bubble_text(d,(xy[0]+xy[2])/2,(xy[1]+xy[3])/2,txt,sz)
def dashed_oval(d,xy,txt,sz=20):
    for a in range(0,360,18):
        d.arc(xy,a,a+10,fill=MUT,width=3)
    d.ellipse([xy[0]+6,xy[1]+6,xy[2]-6,xy[3]-6],fill=(255,255,255))
    for a in range(0,360,18):
        d.arc(xy,a,a+10,fill=MUT,width=3)
    bubble_text(d,(xy[0]+xy[2])/2,(xy[1]+xy[3])/2,txt,sz,obl=True,color=MUT)
def spiky(d,cx,cy,rx,ry,txt,sz=26,n=18,fill=(255,255,255)):
    pts=[]
    for i in range(n*2):
        a=math.pi*i/n; k=1.0 if i%2==0 else .78
        pts.append((cx+rx*k*math.cos(a),cy+ry*k*math.sin(a)))
    d.polygon(pts,fill=fill,outline=LINE,width=3)
    bubble_text(d,cx,cy,txt,sz,bold=True)
def cloud(d,cx,cy,rx,ry,txt,sz=21):
    for i in range(14):
        a=2*math.pi*i/14; x,y=cx+rx*.82*math.cos(a),cy+ry*.8*math.sin(a)
        d.ellipse([x-34,y-26,x+34,y+26],fill=(255,255,255),outline=LINE,width=3)
    d.ellipse([cx-rx*.85,cy-ry*.8,cx+rx*.85,cy+ry*.8],fill=(255,255,255))
    bubble_text(d,cx,cy,txt,sz,obl=True)
def wavy(d,cx,cy,rx,ry,txt,sz=20):
    pts=[]
    for i in range(72):
        a=2*math.pi*i/72; k=1+.07*math.sin(a*9)
        pts.append((cx+rx*k*math.cos(a),cy+ry*k*math.sin(a)))
    d.polygon(pts,fill=(255,255,255),outline=MUT,width=3)
    bubble_text(d,cx,cy,txt,sz,obl=True,color=MUT)
def angular(d,xy,txt,sz=20):
    x0,y0,x1,y1=xy; c=26
    pts=[(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
    d.polygon(pts,fill=(225,240,255),outline=BLUE,width=3)
    bubble_text(d,(x0+x1)/2,(y0+y1)/2,txt,sz)
def caption(d,xy,txt,sz=20,fill=CREAM):
    d.rectangle(xy,fill=fill,outline=LINE,width=3)
    bubble_text(d,(xy[0]+xy[2])/2,(xy[1]+xy[3])/2,txt,sz,obl=True)
def spike_rim(d,cx,cy,rx,ry,txt,sz=21):
    pts=[]
    for i in range(48):
        a=math.pi*i/24; k=1.0 if i%2==0 else .93
        pts.append((cx+rx*k*math.cos(a),cy+ry*k*math.sin(a)))
    d.polygon(pts,fill=(255,255,255),outline=LINE,width=3)
    bubble_text(d,cx,cy,txt,sz,obl=True)
def tinted_oval(d,xy,txt,fill,sz=21,color=INK,bold=False):
    d.ellipse(xy,fill=fill,outline=LINE,width=3)
    bubble_text(d,(xy[0]+xy[2])/2,(xy[1]+xy[3])/2,txt,sz,bold=bold,color=color)
def tail(d,bx,by,mx,my,frac=.55,width=10):
    ex,ey=bx+(mx-bx)*frac,by+(my-by)*frac
    ang=math.atan2(my-by,mx-bx); px,py=math.cos(ang+math.pi/2),math.sin(ang+math.pi/2)
    d.polygon([(bx+px*width,by+py*width),(bx-px*width,by-py*width),(ex,ey)],fill=(255,255,255),outline=LINE,width=2)
    return ex,ey
def tag(d,x,y,txt,fill):
    f=F(19,True); w=d.textlength(txt,font=f)+28
    d.rounded_rectangle([x,y,x+w,y+36],radius=18,fill=fill)
    d.text((x+14,y+6),txt,font=f,fill=(255,255,255)); return x+w

# 01 -----------------------------------------------------------------
def p01():
    im,d=canvas(760,"01  Story: five stages, one episode","Hook -> want/price -> midpoint reversal -> climax choice -> aftermath / ending")
    stages=[("1 HOOK","Panels 1-3.\nCharacter + problem.\nNever lore first.",CORAL),
            ("2 WANT + PRICE","What they want.\nWhat it will cost.\nStakes named early.",AMBER),
            ("3 REVERSAL","Midpoint: new fact\nflips the plan.\nBut / therefore.",TEAL),
            ("4 CLIMAX","A choice, paid for\non panel. Action\nshows the change.",BLUE),
            ("5 AFTERMATH","New status quo +\nprofile ending in\nlast 3-5 panels.",LILAC)]
    x=36
    for i,(t,b,c) in enumerate(stages):
        y=210- (40 if i in (2,3) else 0)
        box(d,[x,y,x+168,y+300],fill=(255,255,255))
        d.rectangle([x,y,x+168,y+58],fill=c)
        wrap(d,t,x+10,y+12,148,19,True,(255,255,255),align="center")
        wrap(d,b,x+14,y+78,142,19,align="center")
        if i<4: arrow(d,(x+170,y+150),(x+192,210-(40 if i+1 in (2,3) else 0)+150))
        x+=192
    wrap(d,"One episode = one question + one meaningful change (information, relationship, cost, or decision). Recap is a visual reminder under 15% of panels, never replayed panels.",36,580,928,23,True)
    wrap(d,"Gate: episode_job written (question / change / ending_type / recap_panels) and the causality chain has no jumps before sheets or panels.",36,650,928,21,color=MUT)
    save(im,"01-story-five-stage.png")
# 02 -----------------------------------------------------------------
def p02():
    im,d=canvas(780,"02  Beats: because / therefore, not and-then","Every beat is caused by the last one and forces the next one")
    box(d,[36,130,470,650],fill=(235,248,240),outline=GREEN,width=4)
    tag(d,60,152,"DO: cause -> effect",GREEN)
    beats=["She hides the letter.","THEREFORE he searches\nthe wrong room.","BUT the stamp is fresh,\nso he knows she lied.","THEREFORE she must\nchoose: confess or run."]
    y=215
    for i,b in enumerate(beats):
        box(d,[70,y,436,y+82],fill=(255,255,255)); wrap(d,b,90,y+12,330,20,align="center")
        if i<3: arrow(d,(253,y+84),(253,y+104),GREEN)
        y+=106
    box(d,[530,130,964,650],fill=(253,238,238),outline=RED,width=4)
    tag(d,554,152,"DON'T: and then...",RED)
    beats2=["She hides the letter.","AND THEN they eat lunch.","AND THEN it rains.","AND THEN a stranger\narrives for no reason."]
    y=215
    for i,b in enumerate(beats2):
        box(d,[564,y,930,y+82],fill=(255,255,255)); wrap(d,b,584,y+12,330,20,align="center")
        if i<3:
            d.line([(747,y+84),(747,y+104)],fill=RED,width=4)
            d.text((762,y+80),"?",font=F(26,True),fill=RED)
        y+=106
    wrap(d,"Test each join aloud: 'because of that...' or 'but...' must fit. If only 'and then' fits, the beat is filler: cut it or give it a cause and a consequence.",36,678,928,22,True)
    save(im,"02-beat-cause-effect.png")
# 03 -----------------------------------------------------------------
def p03():
    im,d=canvas(1080,"03  Panel types A-H (a-h-scroll preset)","Geometry at 800px delivery width - form-grammar-anti-stiff.md owns the numbers")
    cells=[("A","Sky / place strip","400-560 x 90-180\nOffset L/R. Place/time.",(180,215,245)),
           ("B","Inset scene","560-700 x 350-700\nOffset. People/place far.",(200,230,210)),
           ("C","Full-width main","800 x 600-950\nMain beat, faces large.",(255,225,190)),
           ("D","Detail insert","380-560 x 300-600\nHand/object before reveal.",(245,205,220)),
           ("E","Tilted","560-800 x 500-850, 2-6 deg\nAnger / shock / rush.",(255,205,190)),
           ("F","Tall peak (borderless)","800 x 1150-1500\nReveal in lower 40% only.",(215,205,250)),
           ("G","Fade / memory","560-800 x 500-950\nFade band. Time change.",(210,225,240)),
           ("H","Narration-alone","No panel box. One caption\nin the white gutter.",CREAM)]
    for i,(code,name,desc,c) in enumerate(cells):
        x=36+(i%4)*238; y=125+(i//4)*400
        # mini panel shape scaled to cell
        if code=="A": d.rectangle([x+20,y+30,x+200,y+95],fill=c,outline=LINE,width=3)
        elif code=="B": d.rectangle([x+35,y+20,x+195,y+180],fill=c,outline=LINE,width=3)
        elif code=="C": d.rectangle([x+5,y+20,x+215,y+190],fill=c,outline=LINE,width=3)
        elif code=="D": d.rectangle([x+55,y+25,x+205,y+185],fill=c,outline=LINE,width=3)
        elif code=="E":
            pts=[(x+25,y+45),(x+205,y+15),(x+195,y+185),(x+15,y+205)]
            d.polygon(pts,fill=c,outline=LINE,width=3)
        elif code=="F":
            for k in range(16):
                d.rectangle([x+5,y+10+k*12,x+215,y+22+k*12],fill=(215-4*k,205-3*k,250-2*k))
            slime(d,x+110,y+195,42,PINK,"shock")
        elif code=="G":
            for k in range(16):
                v=210+int(42*k/15); d.rectangle([x+20,y+20+k*11,x+200,y+31+k*11],fill=(v,v+8,245))
            d.rectangle([x+20,y+20,x+200,y+196],outline=LINE,width=3)
        else:
            d.rectangle([x+5,y+10,x+215,y+80],outline=(200,205,215),width=2)
            caption(d,[x+35,y+95,x+185,y+155],"Three days later.",18)
        if code not in "AFGH": slime(d,x+110,y+185,38,TEAL)   # A is a place strip: no figure
        d.ellipse([x,y+215,x+44,y+259],fill=INK); d.text((x+13,y+222),code,font=F(24,True),fill=(255,255,255))
        wrap(d,name,x+54,y+220,168,20,True)
        wrap(d,desc,x,y+272,222,18,color=MUT)
    wrap(d,"Episode mix: at least 5 of 8 types, F or G at least once, D at least twice, H or sound-first SFX at least once. Never 3 same type / shot / size in a row.",36,960,928,22,True)
    save(im,"03-panel-types-a-h.png")
# 04 -----------------------------------------------------------------
def p04():
    im,d=canvas(1120,"04  Gutter = story time","Gap after each panel (px at 800 width) claims how much time passed")
    bands=[("continuous","30-50","same instant",TEAL,36),("cut","67-119","quick cut, same scene",GREEN,70),
           ("beat","120-206","held look",AMBER,110),("breath","207-326","dialogue pause",(240,140,70),150),
           ("contemplation","327-599","suspense builds",CORAL,210),("scene / reveal","600-1100","place/time change, fall, cliffhanger",LILAC,300)]
    y=130
    for name,px,desc,c,gap in bands:
        d.rectangle([36,y,330,y+64],fill=PALE,outline=LINE,width=3)
        slime(d,110,y+62,30,TEAL); slime(d,250,y+62,30,PINK)
        d.rectangle([36+gap*.55,y+8,36+gap*.55+gap*.45,y+56],fill=c)
        wrap(d,f"{name}  {px}px",470,y+2,490,23,True)
        wrap(d,desc,470,y+34,490,20,color=MUT)
        y+=92
    y+=6
    wrap(d,"Rhythm, not metronome: heights and gaps follow intensity. Three equal gaps in a row, fewer than 3 distinct gap values, or fewer than 3 distinct panel heights (6+ panels) = uniform-grid FAIL.",36,y,928,22,True); y+=86
    # rhythm strip
    heights=[70,120,60,170,90,140]; gaps=[14,44,10,80,22,0]; x=36
    for h,g in zip(heights,gaps):
        d.rectangle([x,y,x+110,y+h],fill=PALE,outline=LINE,width=3); x+=110+g
    wrap(d,"Vary panel height AND gap together. Deliberate repetition only with repeat_intent + reason, at most twice per episode.",36,y+196,928,20,color=MUT)
    save(im,"04-gutter-rhythm.png")
# 09 -----------------------------------------------------------------
def p09():
    im,d=canvas(1080,"09  Character sheet example (layout)","Own simple drawn example - every cast member gets a locked sheet before panels")
    box(d,[36,125,964,930],fill=(255,255,255))
    wrap(d,"MILO  -  v3 LOCKED  -  registry pin: milo@v3",60,145,880,28,True)
    # views
    for i,(lab,expr,col) in enumerate([("FRONT","calm",TEAL),("3/4","calm",TEAL),("SIDE","sad",TEAL),("BACK","calm",(20,120,125))]):
        x=90+i*215
        slime(d,x+80,470,72,col,expr)
        if lab=="BACK":
            d.ellipse([x+45,360,x+115,430],fill=col)
            wrap(d,"leaf patch\non back",x,300,160,17,True,TEAL,align="center")
        wrap(d,lab,x,485,160,20,True,align="center")
    d.line([(60,545),(940,545)],fill=(210,215,225),width=2)
    # expressions + scale + palette
    for i,(lab,expr) in enumerate([("calm","calm"),("shock","shock"),("sad","sad")]):
        x=80+i*150; face(d,x+55,640,48,skin=TEAL,expr=expr); wrap(d,lab,x,700,110,18,align="center")
    wrap(d,"EXPRESSIONS",80,745,400,19,True,MUT)
    for i,c in enumerate([TEAL,PINK,AMBER,INK]):
        d.rectangle([500+i*55,600,545+i*55,645],fill=c,outline=LINE,width=2)
    wrap(d,"PALETTE\n(locked hex in registry)",500,660,220,19,True,MUT)
    person(d,890,730,170,(190,195,205)); slime(d,805,730,40,TEAL)
    wrap(d,"SCALE vs human",760,745,200,19,True,MUT,align="center")
    wrap(d,"Identity locks: teal body, one curled crest, pink cheek patch left side only, no arms in calm pose. Forbidden drift: no extra crest, no human hair, palette never shifts. Attach THIS sheet for every panel Milo is in.",60,800,880,21)
    wrap(d,"Sheet = front / 3-4 / side / back, expressions, palette, scale, identity locks, forbidden drift, version pin. Minor characters: same sections, less prose - never no sheet.",36,955,928,21,True)
    save(im,"09-character-sheet-example.png")
# 10 -----------------------------------------------------------------
def p10():
    im,d=canvas(1000,"10  Place sheet / map example","Own drawn example - small mapped world, reused places, no teleporting")
    box(d,[36,125,640,760],fill=(235,245,235))
    # map: river, bridge, places
    d.polygon([(36,520),(300,470),(640,560),(640,660),(300,580),(36,640)],fill=(150,200,240))
    wrap(d,"RIVER",250,545,140,20,True,BLUE)
    d.rectangle([400,455,470,640],fill=(190,160,120),outline=LINE,width=3)
    wrap(d,"BRIDGE",385,645,120,17,True,MUT)
    places=[(150,240,"POOL\n(plate P-01)",TEAL),(470,262,"MARKET\n(plate P-02)",AMBER),(180,665,"HOME (P-03)",CORAL),(520,665,"GATE (P-04)",LILAC)]
    for x,y,lab,c in places:
        d.ellipse([x-42,y-42,x+42,y+42],fill=c,outline=LINE,width=3)
        ly = y-100 if y<400 else y+50          # top places: label above, clear of the route
        wrap(d,lab,x-80,ly,160,18,True,align="center")
    # route
    pts=[(150,240),(320,330),(435,470),(470,262)]
    for a,b in zip(pts,pts[1:]): d.line([a,b],fill=RED,width=4)
    wrap(d,"Ep.1 route: pool -> bridge -> market (screen direction L->R locked)",60,790,900,20,True)
    # right: plate card
    box(d,[670,125,964,760],fill=(255,255,255))
    wrap(d,"PLACE PLATE P-01\nThe Pool",694,145,246,24,True)
    d.rectangle([694,225,940,420],fill=(200,225,245),outline=LINE,width=3)
    d.ellipse([730,300,904,405],fill=(90,160,220),outline=LINE,width=3)
    wrap(d,"Empty-of-people plate.\nEntry: bottom-left steps.\nLight: dusk, from left.\nProps locked: stone rim,\nleaf cups stack (left).\nNever: extra pools,\nmirrored rim.",694,445,246,20)
    wrap(d,"Attach the place plate only for panels in that place. Travel is shown (arrive / enter / meet / decide / leave); geography and screen direction live in the continuity ledger.",36,850,928,22,True)
    save(im,"10-place-sheet-map-example.png")
# 11 / 12 : see the v1.5.0 block at the end of this file
# 13 -----------------------------------------------------------------
def p13():
    im,d=canvas(960,"13  Anti-'tagged AI image' test","A pretty image with no beat is not a panel. A panel proves five fields.")
    box(d,[36,130,470,760],fill=(235,248,240),outline=GREEN,width=4); tag(d,60,152,"PLANNED PANEL",GREEN)
    fields=[("story_beat","She decides to confess."),("composition","Close single, envelope detail lower-left."),
            ("continuity_link","Same envelope as P04; rain still falling."),("bubble_space","Top-right inside panel, clear of face."),
            ("camera_purpose","Reaction: cost lands before she speaks.")]
    y=215
    for k,v in fields:
        wrap(d,k,70,y,380,21,True,TEAL); y=wrap(d,v,70,y+30,380,20)+14
    box(d,[530,130,964,760],fill=(253,238,238),outline=RED,width=4); tag(d,554,152,"TAGGED AI IMAGE",RED)
    d.rectangle([580,215,914,500],fill=(200,215,245),outline=LINE,width=3)
    d.ellipse([700,250,800,350],fill=AMBER,outline=LINE,width=3)
    d.polygon([(580,500),(720,360),(830,460),(914,400),(914,500)],fill=(120,175,130),outline=LINE,width=3)
    wrap(d,"Beautiful sunset. Who is here? What changed? What happens next because of it? No beat, no link, no bubble space, no camera job.",580,525,340,21)
    wrap(d,"Validator: missing any of the five fields = FAIL, however pretty the art. Fix the plan, then generate once per planned panel.",36,785,928,23,True)
    save(im,"13-anti-tagged-ai-image.png")
# 14 -----------------------------------------------------------------
def p14():
    im,d=canvas(900,"14  Group staging: 2-3 big, not 8 tiny","At most 3 named characters in close/medium/detail. Group wide = establishing only.")
    box(d,[36,130,470,680],fill=(253,238,238),outline=RED,width=4); tag(d,60,152,"DON'T: 8 tiny + dialogue",RED)
    d.rectangle([60,210,446,470],fill=PALE,outline=LINE,width=3)
    cols=[BLUE,CORAL,TEAL,AMBER,LILAC,PINK,GREEN,(120,120,140)]
    for i,c in enumerate(cols):
        person(d,95+i*44,470,150,c)
    oval_bubble(d,[120,225,390,305],"We all agree!",19)
    wrap(d,"Faces unreadable at 390px, nobody knows who speaks, expressions lost. Caption explaining tiny faces is banned: crop closer.",60,495,386,20)
    box(d,[530,130,964,680],fill=(235,248,240),outline=GREEN,width=4); tag(d,554,152,"DO: establish, then 2-3 big",GREEN)
    d.rectangle([554,210,940,330],fill=PALE,outline=LINE,width=3)
    for i,c in enumerate(cols): person(d,590+i*44,330,95,c)
    wrap(d,"Wide establishing, NO dialogue.",554,340,386,18,True,MUT)
    d.rectangle([554,385,940,600],fill=PALE,outline=LINE,width=3)
    # v1.5.0: the DO panel is engine-lettered, so the bubble can never cover
    # a face (the v1.4.1 hand-drawn bubble hid the blue character's head).
    do={"canvas":{"w":772,"h":430},
        "panels":[{"id":"G","x":0,"y":0,"w":772,"h":430,"beat":"G","bg":list(PALE),"ground":0.99}],
        "faces":[F_("ava","G",[140,240,125,135]),F_("bo","G",[480,230,120,130],color=list(CORAL))],
        "items":[{"kind":"bubble","panel":"G","order":1,"speaker":"ava","text":"Then we go."}]}
    good=must_pass(engine(do),"plate 14 DO").resize((386,215),Image.LANCZOS)
    im.paste(good,(554,385)); d.rectangle([554,385,940,600],outline=LINE,width=3)
    wrap(d,"Dialogue lands on 2 big faces. Crowd behind = silhouettes, no dialogue from tiny faces.",554,615,386,20)
    wrap(d,"Sample segment must include group staging so this is proven before batch, judged by a neutral auditor.",36,720,928,22,True)
    save(im,"14-group-staging-do-dont.png")
# 15 -----------------------------------------------------------------
def p15():
    im,d=canvas(920,"15  Rendering styles: lock ONE per series","Same simple subject, three renderings - drift between them inside an episode is banned")
    labels=[("FLAT","Clean-flat serial (default).\nSolid fills, thin line,\nno texture.",TEAL),
            ("SOFT-CEL","Two-tone cel shading,\nsoft edge on shadow,\nsame line weight.",BLUE),
            ("PAINTERLY","Visible brush texture,\nblended colour, edges\nless hard. Lock first!",LILAC)]
    for i,(name,desc,c) in enumerate(labels):
        x=36+i*318
        d.rectangle([x,140,x+292,520],fill=(235,242,250),outline=LINE,width=3)
        if name=="FLAT":
            slime(d,x+146,470,95,TEAL)
        elif name=="SOFT-CEL":
            slime(d,x+146,470,95,TEAL)
            d.pieslice([x+51,352,x+241,470],300,80,fill=(15,115,120))
            face(d,x+146,411,46,skin=TEAL)
            d.ellipse([x+95,300,x+150,345],fill=(255,255,255))
        else:
            import random; random.seed(7)
            for k in range(260):
                a=random.uniform(0,math.pi); r=random.uniform(0,92)
                px,py=x+146+r*math.cos(a),470-1.25*r*math.sin(a)*.95
                col=random.choice([(20,150,150),(40,175,165),(15,125,135),(90,200,190)])
                d.ellipse([px-16,py-7,px+16,py+7],fill=col)
            face(d,x+146,411,46,skin=(60,185,180))
        wrap(d,name,x,540,292,26,True,align="center")
        wrap(d,desc,x+16,585,260,20,color=MUT,align="center")
    wrap(d,"Style law in the LOCK sheet: rendering, palette, material, line weight, forbidden drift. Painterly/cinematic only when locked before the sample. Patching old panels into a new look is banned.",36,760,928,22,True)
    save(im,"15-rendering-style-plates.png")
# 16 -----------------------------------------------------------------
def p16():
    im,d=canvas(960,"16  Reference selection: attach the minimum","One locked sheet per in-frame character + selected extras. Never dump-all.")
    box(d,[36,130,600,720],fill=(235,248,240),outline=GREEN,width=4); tag(d,60,152,"ATTACH (this panel: Milo at the pool)",GREEN)
    items=[("Milo sheet v3","in-frame character",TEAL),("Pool plate P-01","place of this panel",BLUE),
           ("Previous segment","continuity / screen direction",LILAC),("LOCK sheet","form + style + lettering law",CORAL)]
    y=220
    for name,why,c in items:
        d.rectangle([70,y,190,y+86],fill=(255,255,255),outline=c,width=4)
        if "Milo" in name: slime(d,130,y+82,30,c)
        else:   # a drawn "document" icon (v1.4.1 used a glyph the bundled font lacks)
            d.rectangle([110,y+14,150,y+72],fill=(255,255,255),outline=c,width=3)
            for k in range(3): d.line([(118,y+28+k*12),(142,y+28+k*12)],fill=c,width=3)
        wrap(d,name,215,y+8,360,23,True); wrap(d,why,215,y+42,360,20,color=MUT)
        y+=112
    box(d,[630,130,964,720],fill=(253,238,238),outline=RED,width=4); tag(d,654,152,"LEAVE OUT",RED)
    outs=["Sheets of characters\nnot in this panel","Every place plate\nin the world","Whole episode /\nseason dumps","Unlabelled images\n(no role named)"]
    y=220
    for o in outs:
        d.line([(668,y+6),(690,y+28)],fill=RED,width=5); d.line([(690,y+6),(668,y+28)],fill=RED,width=5)
        y=wrap(d,o,710,y+2,230,21)+34
    wrap(d,"Name the role of every supplied image at intake: editing target, identity reference, layout reference, or previous segment. Extra references dilute identity and drift the style.",36,760,928,22,True)
    save(im,"16-reference-selection-minimal.png")




# =====================================================================
# v1.5.0 block: plates drawn with the skill's own lettering engine.
# =====================================================================
import copy, json

SKIN=[246,206,170]; SKIN2=[214,160,120]
WHO={"ava":{"body_color":[70,110,200],"skin":SKIN,"hair":[40,30,28]},
     "bo":{"body_color":[200,80,70],"skin":SKIN2,"hair":[70,50,36]},
     "kai":{"body_color":[70,150,110],"skin":SKIN,"hair":[30,30,60]}}


def F_(who, panel, box, **kw):
    # plates state a face for every figure; calm unless the plate sets one
    kw.setdefault("expression", "calm")
    return dict({"panel":panel,"who":who,"box":box},**WHO.get(who,{}),**kw)


def engine(layout_dict, place=True):
    """Place (optional), check and draw a layout with the engine.
    Returns (RGB image, [Fail])."""
    data = copy.deepcopy(layout_dict)
    layout, fails = core.load_layout(data)
    if fails:
        raise SystemExit("plate layout broken: %s" % fails)
    if place:
        fails += core.place(layout)
    else:
        for it in layout["items"]:
            core.measure(layout, it)
            for k in ("cx","cy","rx","ry","x","y","tail"):
                if k in it.get("_manual",{}):
                    it[k]=it["_manual"][k]
    fails += core.check(layout)
    art = letter_cli.blocking_image(layout)
    return core.draw(art, layout), fails


def must_pass(img_fails, what):
    img, fails = img_fails
    if fails:
        raise SystemExit("DO example for %s fails its own gate:\n%s"
                         % (what, "\n".join(map(str, fails))))
    return img


def paste_scaled(im, src, x, y, w):
    h = int(src.height * w / src.width)
    im.paste(src.resize((w, h), Image.LANCZOS), (x, y))
    return h


def codes(fails):
    seen=[]
    for f in fails:
        if f.code not in seen: seen.append(f.code)
    return seen


# 05 ------------------------------------------------------------------
def p05():
    cells=[("speech","ava","You came back.","Speech: white oval, short tail to the mouth."),
           ("whisper","ava","Don't wake him.","Whisper: dashed oval, italic."),
           ("shout","bo","RUN!","Shout: burst outline, bigger bold text."),
           ("thought","ava","He lied to me.","Thought: cloud + three shrinking dots."),
           ("device","phone","Battery low.","Device/system: angular or tinted box."),
           ("speech","offpanel:right","It's me, Bo!","Off-panel voice: tail reaches the border; the line names who calls.")]
    panels,faces,items=[],[],[]
    for k,(reg,who,txt,_) in enumerate(cells):
        col,row=k%2,k//2
        x,y=10+col*395,10+row*510
        pid="R%d"%(k+1)
        panels.append({"id":pid,"x":x,"y":y,"w":385,"h":490,"beat":pid,
                       "bg":[232,238,248],"ground":0.82,"ground_color":[200,190,170]})
        if who=="phone":
            faces.append({"panel":pid,"who":"phone","kind":"device",
                          "box":[x+230,y+360,90,110],"mouth":[x+275,y+370]})
        elif not who.startswith("offpanel"):
            faces.append(F_(who,pid,[x+145,y+370,96,104],
                            expression="shout" if reg=="shout" else
                            ("sad" if reg=="thought" else "calm")))
        else:
            faces.append(F_("ava",pid,[x+60,y+360,96,104],look=-6,
                            expression="calm"))
        item={"kind":"bubble","panel":pid,"order":1,"speaker":who,
              "register":reg,"text":txt}
        if who.startswith("offpanel"):
            item.update(voice="bo", voice_named_in_line=True)
        items.append(item)
    lay={"canvas":{"w":800,"h":1550},"panels":panels,"faces":faces,"items":items,
         "sizes":{"dialogue":38}}  # half-width teaching cells; a full-width panel uses the default 42
    seg=must_pass(engine(lay),"plate 05")
    im,d=canvas(2420,"05  Bubble registers (v1.5.0)",
                "Every bubble sits INSIDE its own panel next to its speaker. Shape says how the line is said.")
    paste_scaled(im,seg,36,120,928)
    y=120+int(1550*928/800)+24
    for k,(reg,who,txt,note) in enumerate(cells):
        y=wrap(d,"%d. %s"%(k+1,note),36,y,928,23)+6
    y+=10
    rules=("Rules the engine enforces (scripts/letter.py check): bubble fully inside its panel, "
           "14px clear of the border; never in the gutter, never straddling the edge; off every face; "
           "nearer its speaker than anyone else; tail 28-60px (off-panel 48-60px), stops 12px short of the face, aims at the mouth; "
           "max 3 bubbles per panel, 15 words and 2 sentences per bubble; text at least 34px at 800, default 42 "
           "(16.6/20.5px on a 390px phone). Despair (black bubble) and urgent-thought (spike-rim cloud with dots) "
           "need a series lock, because at phone width a spike rim can read as a shout.")
    y=wrap(d,rules,36,y,928,21,True)
    save(im,"05-bubble-system.png")


# 06 ------------------------------------------------------------------
def p06():
    do={"canvas":{"w":800,"h":760},
        "panels":[{"id":"D","x":10,"y":10,"w":780,"h":740,"beat":"D","bg":[232,238,248],"ground":0.85}],
        "faces":[F_("ava","D",[130,330,160,175],expression="joy"),F_("bo","D",[500,420,150,165],expression="calm")],
        "items":[{"kind":"bubble","panel":"D","order":1,"speaker":"ava","text":"You came back."},
                 {"kind":"bubble","panel":"D","order":2,"speaker":"bo","text":"I promised."}]}
    good=must_pass(engine(do),"plate 06 DO")
    # DON'T: same scene, hand-placed the wrong way, then measured.
    # Shifted down 80px on a taller canvas so the straddling bubble is drawn
    # whole: it must read as "sits across the panel border", not as a crop.
    bad=copy.deepcopy(do); S=80
    bad["canvas"]["h"]+=S; bad["panels"][0]["y"]+=S
    for f in bad["faces"]:
        f["box"][1]+=S
        if "mouth" in f: f["mouth"][1]+=S
    lay,_=core.load_layout(copy.deepcopy(bad))
    for it in lay["items"]: core.measure(lay,it)
    a,b=lay["items"]
    ay=10+S
    a.update(cx=400,cy=ay,tail={"kind":"triangle","base":(400,ay+a["ry"]),"tip":(575,480+S),
             "poly":[(388,ay+a["ry"]),(412,ay+a["ry"]),(575,480+S)]})
    b.update(cx=260,cy=290+S,tail={"kind":"triangle","base":(260,290+S+b["ry"]),"tip":(205,420+S),
             "poly":[(248,290+S+b["ry"]),(272,290+S+b["ry"]),(205,420+S)]})
    fails=core.check(lay)
    badimg=core.draw(letter_cli.blocking_image(lay),lay)
    im,d=canvas(1040,"06  Tails: short, aimed, stopped short (v1.5.0)",
                "Left passes scripts/letter.py check. Right: same scene done wrong, with the checker's codes.")
    box(d,[30,120,490,650],fill=(235,248,240),outline=GREEN,width=4); tag(d,50,136,"DO",GREEN)
    paste_scaled(im,good,45,185,430)
    box(d,[510,120,970,650],fill=(253,238,238),outline=RED,width=4); tag(d,530,136,"DON'T",RED)
    paste_scaled(im,badimg,525,182,430)
    y=wrap(d,"Tail leaves the bubble middle, points at the mouth, ends about half way, never touches the face. Higher bubble reads first.",45,665,430,20)
    y2=665
    for c in codes(fails):
        y2=wrap(d,"FAIL "+c,525,y2,430,20,True,color=RED)+2
    wrap(d,"Who spoke must be answerable at a glance (H1). The checker follows the tail ray: the first face it meets must be the speaker's, and the bubble must sit nearer its speaker than anyone else.",36,max(y,y2)+24,928,21,True)
    save(im,"06-tail-do-dont.png")


# 07 ------------------------------------------------------------------
def p07():
    do={"canvas":{"w":800,"h":1120},
        "panels":[{"id":"C1","x":60,"y":90,"w":680,"h":330,"beat":"C1","bg":[250,206,160],"ground":0.7},
                  {"id":"C2","x":0,"y":500,"w":800,"h":300,"beat":"C2","bg":[200,214,232],"ground":0.75},
                  {"id":"C3","x":160,"y":880,"w":480,"h":220,"beat":"C3","bg":[230,226,214]}],
        "faces":[F_("ava","C2",[120,590,80,90]),F_("bo","C3",[500,960,70,80],expression="shock")],
        "keep_clear":[{"panel":"C3","box":[230,1000,80,90],"what":"door","color":[140,100,70]}],
        "items":[{"kind":"caption","panel":"C1","order":1,"beat":"C1","text":"Sundown, the last ferry."},
                 {"kind":"caption","panel":"C2","order":1,"beat":"C2","style":"box-inside","text":"Three years later."},
                 {"kind":"sfx","panel":"C3","order":1,"x":190,"y":905,"size":48,"text":"knock knock","source":"door"}]}
    good=must_pass(engine(do),"plate 07 DO")
    im,d=canvas(1460,"07  Narration and SFX (v1.5.0)",
                "Narration hugs the panel it narrates and says time, place or what THIS beat shows. SFX sits by its source.")
    paste_scaled(im,good,36,110,560)
    notes=[("BOX CAPTION","Default. Inside a corner of its own panel, off every face and prop; beat = that panel's beat (CAPTION-BEAT, TEXT-ON-PROP).",GREEN),
           ("BARE CAPTION","Only when the series locks it: hugs its own panel, 0-70px gap (CAPTION-UNANCHORED). Neutral readers took bare gutter text as floating between panels.",TEAL),
           ("SFX","Names its source and sits within 80px of it, never over a face or another text (SFX-NO-SOURCE, SFX-FAR-FROM-SOURCE, TEXT-OVERLAP).",BLUE),
           ("NEVER","Narration printed on a prop or book page (TEXT-ON-PROP); a spoken line used as a caption (DIALOGUE-AS-CAPTION); a caption floating half way between two panels.",RED)]
    y=130
    for head,body,col in notes:
        tag(d,620,y,head,col); y+=46
        y=wrap(d,body,620,y,350,20)+20
    y=max(y,110+int(1120*560/800))+20
    wrap(d,"Narration is a voice, not a label: one system per series, at most one caption per panel, never repeating what the picture already shows.",36,y,928,22,True)
    save(im,"07-caption-sfx.png")


# 08 ------------------------------------------------------------------
def p08():
    seg={"canvas":{"w":800,"h":1580},
         "panels":[{"id":"P1","x":0,"y":110,"w":800,"h":640,"beat":"P1","bg":[250,206,160],"ground":0.75},
                   {"id":"P2","x":120,"y":840,"w":560,"h":640,"beat":"P2","bg":[232,238,248],"ground":0.8}],
         "faces":[F_("ava","P1",[160,480,140,150]),F_("bo","P1",[510,490,130,140]),
                  F_("bo","P2",[330,1200,140,150],expression="shock")],
         "items":[{"kind":"caption","panel":"P1","order":1,"beat":"P1","text":"The night the ferry stopped."},
                  {"kind":"bubble","panel":"P1","order":2,"speaker":"ava","text":"You came back."},
                  {"kind":"bubble","panel":"P1","order":3,"speaker":"bo","text":"I promised."},
                  {"kind":"bubble","panel":"P2","order":1,"speaker":"bo","register":"shout","text":"The bell is gone!"}]}
    img=must_pass(engine(seg),"plate 08")
    im,d=canvas(1700,"08  Phone-width proof: 800 master vs real 390px",
                "Judge lettering only at the size readers get. Right column is pixel-true 390px (no zoom).")
    wrap(d,"800 master (shown 520 wide)",36,112,520,20,True)
    paste_scaled(im,img,36,140,520)
    wrap(d,"390px phone, actual size",590,112,390,20,True)
    phone=img.resize((390,int(img.height*390/800)),Image.LANCZOS)
    im.paste(phone,(590,140))
    y=140+max(int(1500*520/800),phone.height)+20
    for q in ["First-read test (references/audit-first-read.md): scroll once at 390px, no zoom, no re-read.",
              "P1: who spoke first? (Ava) then? (Bo). Where? (the ferry dock at night). What changed? (Bo is back).",
              "P2: who shouts? (Bo). What changed? (the bell is missing). Any miss, squint or re-read = FAIL.",
              "Text floor: 34px at 800 = 16.6px at 390. Every bubble inside its panel; captions hug their panel."]:
        y=wrap(d,q,36,y,928,21,q.startswith("First"))+6
    save(im,"08-lettering-proof-phone-width.png")


# 11 / 12 / 17-20: owner thumbnails re-used, notes redrawn ----------------
def _thumb(name):
    # Source crops live in thumbs/ (cut once from the owner's v1.4.1 plates),
    # so re-running this script never crops an already-annotated plate.
    src=os.path.join(HERE,"thumbs",name)
    if not os.path.exists(src):
        return None
    return Image.open(src).convert("RGB")


def thumb_plate(name,title,sub,notes,footer,arrows=()):
    th=_thumb(name)
    im,d=canvas(1500,title,sub)
    if th is not None:
        im.paste(th,(36,120))
    else:
        wrap(d,"Owner thumbnail not available in this checkout.",36,160,360,22,True)
    y=140
    for head,body,col in notes:
        tag(d,440,y,head,col); y+=52
        y=wrap(d,body,440,y,524,21)+22
    for ay in arrows:
        arrow(d,(432,ay),(402,ay),RED,5)
    wrap(d,footer,440,y,524,20,True)
    save(im,name)


def p11():
    thumb_plate("11-good-segment-own-work.png","11  Own work: keep the rhythm, fix the lettering",
      "Owner's Nano segment ep01/07 thumbnail. v1.5.0 re-audit: structure good, lettering fails two gates",
      [("KEEP: PANEL RHYTHM","Full-width establishing panel, offset detail panel, reaction panel; heights change with the beat.",GREEN),
       ("KEEP: DETAIL BEFORE DECISION","The water detail carries the price of the choice before anyone acts.",TEAL),
       ("KEEP: SFX AT SOURCE","'stretch...' sits at the droplet being pulled.",BLUE),
       ("FIX: BUBBLE OUTSIDE PANEL","The second speech oval sits above its panel in the white gap: BUBBLE-OUTSIDE-PANEL.",RED),
       ("FIX: FLOATING THOUGHT","The last thought is not inside any panel and has no tail: who thinks it?",RED),
       ("CHECK: TEXT SIZE","Dialogue looks small in this thumbnail; measure the real file with scripts/letter.py check (floor 34px at 800).",AMBER)],
      "Copy the rhythm, the detail insert and SFX placement. Letter with scripts/letter.py, never like this thumbnail.",
      arrows=(640,1380))


def p12():
    thumb_plate("12-bad-segment-annotated-own-work.png","12  Bad segment, annotated (own work)",
      "Owner's Night Ledger ep01/10 thumbnail - a failure example, never a style",
      [("FAIL 1: GUTTER PILLS","Every bubble is a rounded pill floating in the white gutter: BUBBLE-OUTSIDE-PANEL.",RED),
       ("FAIL 2: STABBING TAILS","Long thin tails cross borders and stab heads: TAIL-TOO-LONG, TAIL-STABS-FACE, TAIL-OUTSIDE-PANEL.",RED),
       ("FAIL 3: TINY GROUP FACES","Five named characters in one wide dialogue panel: faces too small to read who speaks.",RED),
       ("FAIL 4: UNIFORM PANELS","Same full-width boxes and framing; reads as slides.",RED),
       ("FIX","Lock dialogue first, prompt an empty bubble zone inside each panel, 2-3 big faces, letter with scripts/letter.py place.",GREEN)],
      "Use as the audit checklist. Any of these = FAIL.",arrows=(185,455,330,900))


def _nano(name,title,notes,footer,sub="Owner's Nano Tech segment thumbnail - visual/structure reference, never story"):
    thumb_plate(name,title,sub,notes,footer)


def p17():
    _nano("17-nano-opening-caption-rhythm.png","17  Nano visual: opening caption + rhythm",
      [("KEEP: DISPLAY CAPTION","Opening line as bare text hugging the first panel.",GREEN),
       ("KEEP: PANEL RHYTHM","Offset strips, varied widths and gaps that change with the beat.",TEAL),
       ("KEEP: SFX AT FEET","Small lowercase SFX beside its source.",BLUE),
       ("DO NOT COPY: EDGE BUBBLE","The speech oval crosses the panel's top edge. v1.5.0 fails it: BUBBLE-OUTSIDE-PANEL. Put it inside.",RED)],
      "Copy the rhythm and caption placement; letter every bubble inside its panel.")


def p18():
    _nano("18-nano-speech-thought-registers.png","18  Nano visual: speech + thought",
      [("KEEP: IN-PANEL SPEECH","Speech oval inside the panel top with a short tail.",GREEN),
       ("KEEP: SFX AT SOURCE","'stretch...' beside the droplet.",BLUE),
       ("DO NOT COPY: EDGE OVAL","Second oval crosses the detail panel edge: BUBBLE-OUTSIDE-PANEL.",RED),
       ("DO NOT COPY: GUTTER THOUGHT","Spike-rim thought floats in the white gap with no tail; readers cannot tell whose thought. Use a thought cloud inside the panel with dots to the thinker.",RED)],
      "Copy in-panel speech and SFX; never the edge oval or the floating thought.",
      sub="Same source segment as plate 11 (v1.4.1 shipped it twice); read here for registers only")


def p19():
    _nano("19-nano-caption-soundfirst-quietthought.png","19  Nano visual: caption, sound-first, thought",
      [("KEEP: SERIF CAPTION","Two-line caption hugging the panel it narrates, one alignment per series.",GREEN),
       ("CARE: SOUND FIRST","A sound heard before its source: only if the next panel shows the source at once.",AMBER),
       ("DO NOT COPY: THOUGHT OUTSIDE","The cloud sits outside the panel; put it inside, dots toward the head.",RED)],
      "Copy the caption placement; keep thoughts inside their panel.")


def p20():
    _nano("20-nano-system-shout-dark.png","20  Nano visual: system voice, shout, dark panels",
      [("KEEP: SYSTEM FILL","A tinted fill separates system voice from speech white.",TEAL),
       ("KEEP: LIGHT SFX ON DARK","Outlined SFX beside its source on dark art.",CORAL),
       ("KEEP: SAME GEOMETRY","Dark values, same lettering geometry.",BLUE),
       ("CHECK","Measure each bubble with scripts/letter.py check before copying any placement.",AMBER)],
      "Copy the fill logic and dark-page SFX; placement always comes from the engine.")


# 22: owner fail screenshots + gate codes + engine PASS ----------------
def p22():
    src=os.path.join(HERE,"22-gutter-bubble-fails.png")
    if not os.path.exists(src):
        return
    old=Image.open(src).convert("RGB")
    top=old.crop((0,0,1000,4265)) if old.height>=4300 else old
    # if already rebuilt, keep only the owner part
    if old.height>5000:
        top=old.crop((0,0,1000,4265))
    seg={"canvas":{"w":800,"h":760},
         "panels":[{"id":"A","x":0,"y":20,"w":800,"h":720,"beat":"A","bg":[236,230,220],"ground":0.8}],
         "faces":[F_("ava","A",[140,390,160,170]),F_("bo","A",[510,410,150,160])],
         "keep_clear":[{"panel":"A","box":[330,560,140,60],"what":"book","color":[230,220,190]}],
         "items":[{"kind":"bubble","panel":"A","order":1,"speaker":"ava","text":"Again. Slower."},
                  {"kind":"bubble","panel":"A","order":2,"speaker":"bo","text":"I didn't take that one."}]}
    img=must_pass(engine(seg),"plate 22 PASS")
    add=1150
    im=Image.new("RGB",(1000,top.height+add),PAPER)
    im.paste(top,(0,0))
    d=ImageDraw.Draw(im)
    y=top.height+10
    d.rectangle([0,y,1000,y+70],fill=(20,70,40))
    d.text((24,y+16),"v1.5.0: each FAIL above now fails a named gate",font=F(30,True),fill=(255,255,255))
    y+=90
    rows=["1 gutter bubble, giant tail -> BUBBLE-OUTSIDE-PANEL, TAIL-TOO-LONG, FAR-FROM-SPEAKER",
          "2 black oval, antenna tail -> REGISTER-LOCK (despair only, locked), TAIL-OUTSIDE-PANEL",
          "3 spiky burst in gutter -> BUBBLE-OUTSIDE-PANEL; shout burst only inside its panel",
          "4 bubble far from speaker -> FAR-FROM-SPEAKER, CLOSER-TO-WRONG-FACE",
          "5 clipped / overlapping / white blob -> BUBBLE-OUTSIDE-PANEL, BUBBLE-OVERLAP; art_check baked",
          "6 spear tail stabbing cheek -> TAIL-STABS-FACE, TAIL-TOO-LONG",
          "7 narration on a book page -> TEXT-ON-PROP (caption system only)",
          "8 detached floating tail -> DETACHED-TAIL, TAIL-WRONG-SPEAKER"]
    for r in rows:
        y=wrap(d,r,30,y,940,21)+4
    y+=10
    d.rectangle([0,y,1000,y+50],fill=(20,70,40))
    d.text((24,y+10),"PASS: the same situation lettered by scripts/letter.py",font=F(24,True),fill=(255,255,255))
    y+=60
    paste_scaled(im,img,100,y,800)
    save(im,"22-gutter-bubble-fails.png")


# 23 story pull ---------------------------------------------------------
def p23():
    im,d=canvas(1500,"23  Story pull: hook, want, stakes, payoff, earned cliffhanger",
                "Tension rises and releases in waves. Every wave is caused by the last. Never confuse to create suspense.")
    # tension curve
    x0,y0,x1,y1=60,160,940,620
    d.rectangle([x0,y0,x1,y1],outline=LINE,width=2,fill=(255,255,255))
    pts=[(0,.35),(.08,.6),(.15,.4),(.25,.62),(.31,.48),(.41,.74),(.55,.5),(.68,.82),(.75,.66),(.9,.95),(1,.9)]
    P=[(x0+p*(x1-x0),y1-v*(y1-y0)) for p,v in pts]
    d.line(P,fill=CORAL,width=6)
    labels=[(0.08,"HOOK\npanels 1-3"),(0.25,"WANT\n+ price"),(0.41,"STAKES\nrise"),(0.55,"payoff /\nreversal"),(0.68,"crisis"),(0.9,"CLIFF-\nHANGER")]
    for p,t in labels:
        x=x0+p*(x1-x0)
        d.line([(x,y0),(x,y1)],fill=(225,228,236),width=2)
        for i,ln in enumerate(t.split("\n")):
            d.text((x,y1+14+i*24),ln,font=F(19,True),fill=INK,anchor="ma")
    d.text((x0+8,y0+8),"tension",font=F(18,True),fill=MUT)
    y=y1+80
    rules=[("HOOK BY PANEL 3","A question the reader wants answered: who, what is wrong, or what is at risk. Orientation first, mystery second.",GREEN),
           ("WANT THE READER FEELS","Name what the lead wants and what it costs by the first third of the episode.",TEAL),
           ("PAYOFF EVERY FEW PANELS","Every 3-6 panels something lands: a reveal, a laugh, a choice, a reversal. Release keeps the tension readable.",BLUE),
           ("OPEN LOOPS, FAIRLY","Open at most 2-3 questions at once; close one before opening the next; every setup in the thread ledger pays off.",LILAC),
           ("EARNED CLIFFHANGER","The last panel follows from established facts and raises the stakes of a choice. Never fake danger, never withhold who/where.",CORAL),
           ("WHEN IT HARMS","Cliffhangers that depend on confusion, fake reveals or a swapped character damage trust more than a soft ending (research notes 3.8-3.11).",RED)]
    for head,body,col in rules:
        tag(d,36,y,head,col)
        y=wrap(d,body,330,y+4,630,20)+16
    save(im,"23-story-pull-rhythm.png")


# 24 image prompting anatomy -------------------------------------------
def p24():
    lay={"canvas":{"w":800,"h":900},
         "panels":[{"id":"P","x":0,"y":20,"w":800,"h":860,"beat":"P","bg":[232,238,248],"ground":0.78}],
         "faces":[F_("ava","P",[190,470,130,140]),F_("bo","P",[500,490,120,130])],
         "keep_clear":[{"panel":"P","box":[360,690,90,70],"what":"letter","color":[250,245,220]}],
         "items":[{"kind":"bubble","panel":"P","order":1,"speaker":"ava","text":"You kept my letter?"},
                  {"kind":"bubble","panel":"P","order":2,"speaker":"bo","text":"Every one of them."}]}
    layout,_=core.load_layout(copy.deepcopy(lay)); core.place(layout)
    guide=letter_cli.blocking_image(layout)
    gd=ImageDraw.Draw(guide)
    for it in layout["items"]:
        if "cx" in it:
            r=[it["cx"]-it["rx"],it["cy"]-it["ry"],it["cx"]+it["rx"],it["cy"]+it["ry"]]
            for k in range(int(r[0]),int(r[2]),16):
                gd.line([(k,r[1]),(k+40,r[3])],fill=(120,140,170),width=2)
            gd.rectangle(r,outline=(60,90,150),width=3)
    im,d=canvas(1460,"24  Image prompt anatomy (text-free art)",
                "Layout first, art second, letters last. The image model never draws text or bubbles.")
    paste_scaled(im,guide,36,120,420)
    block=("[STYLE LOCK] copy verbatim from series-lock.md\n"
           "[CHARACTERS] identity blocks verbatim for the 2 in frame; attach their sheets\n"
           "[PLACE] place block verbatim; attach the one view shown\n"
           "[SHOT] medium two-shot, eye level, one action: Bo hands Ava a letter\n"
           "[LAYOUT] match the attached blocking guide: Ava left, Bo right, faces where the guide puts them\n"
           "[EMPTY ZONES] keep the hatched upper area plain background, no objects, no faces\n"
           "[NO TEXT] no words, letters, numbers, signs, logos, speech bubbles, captions or sound effects\n"
           "[CHECK] same faces, hair, outfit, height as the sheets; 5 fingers; eyelines meet")
    y=130
    for ln in block.split("\n"):
        y=wrap(d,ln,480,y,490,19)+8
    y=max(y,120+int(900*420/800))+20
    steps=["1  scripts/prompt_builder.py writes this block per panel from the plan; do not hand-write it.",
           "2  Sample first: generate ONE panel, run scripts/art_check.py baked + a visual check, then batch.",
           "3  Reject and regenerate (never paint over) any panel with text, a bubble, extra fingers, identity drift or faces in the empty zone.",
           "4  Letter with scripts/letter.py place + render; keep the text-free master for art_check.py diff."]
    for s_ in steps:
        y=wrap(d,s_,36,y,928,21)+6
    save(im,"24-image-prompt-anatomy.png")


# 25 first-read audit ---------------------------------------------------
def p25():
    seg={"canvas":{"w":800,"h":1880},
         "panels":[{"id":"P1","x":0,"y":100,"w":800,"h":900,"beat":"P1","bg":[250,206,160],"ground":0.76},
                   {"id":"P2","x":60,"y":1080,"w":680,"h":760,"beat":"P2","bg":[214,232,204],"ground":0.8}],
         "faces":[F_("kai","P1",[110,700,200,215]),F_("ava","P1",[490,740,200,215]),
                  F_("ava","P2",[300,1440,200,215],expression="sad")],
         "items":[{"kind":"caption","panel":"P1","order":1,"beat":"P1","text":"The morning of the exam."},
                  {"kind":"bubble","panel":"P1","order":2,"speaker":"kai","text":"You forgot your pass."},
                  {"kind":"bubble","panel":"P1","order":3,"speaker":"ava","text":"No. I left it on purpose."},
                  {"kind":"bubble","panel":"P2","order":1,"speaker":"ava","register":"thought","text":"If I fail, they let me go."}]}
    img=must_pass(engine(seg),"plate 25")
    im,d=canvas(1440,"25  First-read audit at phone width",
                "A neutral auditor (not the generator) scrolls the 390px proof ONCE and answers. Any miss = FAIL.")
    phone=img.resize((390,int(img.height*390/800)),Image.LANCZOS)
    im.paste(phone,(36,120))
    y=130
    qa=[("P1 who spoke first?","Kai (tail names him; bubble on his side)"),
        ("P1 who answered?","Ava"),("P1 where / when?","home, exam morning (caption)"),
        ("P1 what changed?","Ava skips the exam on purpose"),
        ("P2 whose thought?","Ava (dots lead to her head)"),
        ("P2 why does it matter?","she wants out: the want + the price"),
        ("Age 10 retell?","'She didn't want to take the test so they would let her leave.'")]
    for q,a in qa:
        y=wrap(d,q,460,y,500,21,True)
        y=wrap(d,a,480,y,480,20,color=MUT)+10
    y=max(y,120+phone.height)+20
    wrap(d,"Record the answers in webtoon/blind-audit.md under 'First-read table' (template: templates/first-read-audit.md). "
           "Re-reading, zooming, guessing a speaker or a place, or an age-10 retell that misses the want = FAIL for that segment.",36,y,928,21,True)
    save(im,"25-first-read-audit.png")


# 21 Bangla, engine-lettered (v1.4.1 plate had a detached tail, a
# faceless figure and an SFX with no visible source) ----------------
def p21():
    seg={"canvas":{"w":800,"h":900},"lang":"bn",
         "panels":[{"id":"B1","x":0,"y":110,"w":800,"h":760,"beat":"B1","bg":[250,214,165],"ground":0.8}],
         "faces":[F_("ava","B1",[300,540,150,160])],
         "keep_clear":[{"panel":"B1","box":[560,160,200,230],"what":"rainy window","color":[120,150,190]}],
         "items":[{"kind":"caption","panel":"B1","order":1,"beat":"B1","text":"রাত ৩টা। ঢাকা।"},
                  {"kind":"sfx","panel":"B1","order":2,"size":56,"text":"ঝমঝম","source":"rainy window"},
                  {"kind":"bubble","panel":"B1","order":3,"speaker":"ava","text":"বৃষ্টি নামলেই ফেরি ছাড়বে।"}]}
    lay,_=core.load_layout(copy.deepcopy(seg)); core.place(lay)
    art=letter_cli.blocking_image(lay); ad=ImageDraw.Draw(art)
    for k in range(9):       # the rain the SFX names, drawn in the window
        x=575+k*21; ad.line([(x,175),(x-14,375)],fill=(225,235,250),width=3)
    fails=core.check(lay)
    if fails: raise SystemExit("plate 21 DO fails its own gate:\n"+"\n".join(map(str,fails)))
    good=core.draw(art,lay)
    im,d=canvas(1400,"21  Bangla lettering (v1.5.0, engine-lettered)",
                "Atma comic-hand dialogue, Hind Siliguri captions, Baloo Da 2 SFX (kit bn-comic) - all bundled OFL, shaped with raqm.")
    paste_scaled(im,good,36,110,560)
    notes=[("FLOOR","Bangla text 36px+ at 800 (SFX 44px+); the checker fails smaller (TEXT-TOO-SMALL).",GREEN),
           ("SHAPING","Needs Pillow with raqm; without it letter.py STOPs instead of breaking conjuncts.",TEAL),
           ("SFX SOURCE","The rain sound sits beside the window rain it names, never over a face.",BLUE),
           ("NATIVE","Native Bangla script for story text; no Roman Banglish main text.",AMBER)]
    y=130
    for head,body,col in notes:
        tag(d,620,y,head,col); y+=46
        y=wrap(d,body,620,y,350,20)+20
    y=max(y,110+int(900*560/800))+24
    bn=core.font("caption",34,"bn")
    d.text((36,y),"যুক্তাক্ষর পরীক্ষা: ক্ষত্রিয় স্ত্রী স্বপ্ন কৃষ্ণ",font=bn,fill=INK); y+=70
    wrap(d,"Conjunct proof line: if any of these four words shows a broken or detached mark at 390px, the font or shaping is wrong. Fix before lettering a Bangla episode (references/bangla-lettering.md).",36,y,928,21,True)
    save(im,"21-bangla-lettering.png")

# 26 ------------------------------------------------------------------
def p26():
    """Professional lettering (v1.5.1): the owner's reference look,
    measured on nine real episodes. DO is engine-lettered with the
    default caps kit; DON'T is the same scene in the old look."""
    do={"canvas":{"w":800,"h":1900},"type_kit":"comic-caps",
        "panels":[{"id":"A","x":0,"y":10,"w":800,"h":1000,"beat":"A","bg":[206,214,228],"ground":0.8},
                  {"id":"B","x":0,"y":1090,"w":800,"h":800,"beat":"B","bg":[228,222,206],"ground":0.8}],
        "faces":[F_("kai","A",[500,700,220,240],expression="calm"),
                 F_("ava","B",[90,1600,200,215],expression="calm"),
                 {"panel":"B","who":"screen","kind":"device","box":[600,1700,170,140],"mouth":[685,1720]}],
        "items":[{"kind":"bubble","panel":"A","order":1,"speaker":"kai","text":"A single cup after all these long years of waiting..."},
                 {"kind":"bubble","panel":"A","order":2,"speaker":"kai","join_prev":True,"text":"You're a cold-hearted one, that you are."},
                 {"kind":"bubble","panel":"B","order":1,"speaker":"ava","text":"Then pour me another."},
                 {"kind":"bubble","panel":"B","order":2,"speaker":"screen","register":"system","text":"Quest accepted."}]}
    good=must_pass(engine(do),"plate 26 DO")
    bad=copy.deepcopy(do); bad["type_kit"]="classic"; bad["sizes"]={"dialogue":34}
    for it in bad["items"]: it.pop("join_prev",None)
    bad["items"]=bad["items"][:1]+[dict(bad["items"][1],order=3)]+bad["items"][2:]
    bimg,_=engine(bad)
    im,d=canvas(1800,"26  Professional lettering (v1.5.1)",
                "Hand-lettered capitals, roomy ovals, phrase breaks, one joined shape. Left: DO. Right: the old look.")
    paste_scaled(im,good,36,120,440); paste_scaled(im,bimg,524,120,440)
    tag(d,36,120+int(1900*440/800)+12,"DO: comic-caps kit",GREEN)
    tag(d,524,120+int(1900*440/800)+12,"DON'T: thin text, split lines",RED)
    y=120+int(1900*440/800)+70
    rules=("Type: one kit per series (controls.json type_kit). Default comic-caps = Kalam Bold in capitals at 44 px "
           "(a 33 px cap, 16 px on a phone; the owner's pick, issue #14); captions in a different clean sans; system windows "
           "dark with a light rim. Other faces: references/font-library.md and plate 27. "
           "Line pitch 1.6x the cap. Breaks fall after punctuation, never after the/a/to/is, no lone word at the end. "
           "Ovals 1.3-2.1 times as wide as tall, about one cap height of air at the sides, 3 px outline, a short inked tail. "
           "Two lines of one speaker in a row: set join_prev: true on the second; the engine draws the lobes, neck and tail as "
           "ONE filled shape with ONE closed outline (JOIN-OUTLINE-OPEN fails a broken one). Sources: nine measured episodes in references/real-webtoon-typography.md.")
    wrap(d,rules,36,y,928,21,True)
    save(im,"26-professional-lettering.png")


def p27():
    """Font library sample sheet (issue #14): the same line in every
    bundled face, grouped by role, with its id and licence, so an agent
    picks from evidence, not from a name."""
    groups=[("Dialogue (default first)",("kalam-bold","patrick-hand","comic-neue-bold","balsamiq-bold","shantell","architects-daughter","gloria-hallelujah","neucha","gaegu-bold")),
            ("Shout",("shantell-heavy","luckiest-guy","baloo2-heavy")),
            ("Whisper / thought",("kalam","comic-neue-italic","balsamiq-bold-italic","shantell-italic","caveat","shadows-into-light","gaegu")),
            ("Caption / narration",("noto-sans","source-serif")),
            ("System window",("chakra-petch-bold","chakra-petch")),
            ("SFX / title",("bangers",)),
            ("Bangla dialogue",("atma-semibold","atma-bold","atma","hind-siliguri-semibold")),
            ("Bangla caption / system",("hind-siliguri-bold","noto-sans-bengali")),
            ("Bangla SFX / title",("baloo-da2-heavy","galada"))]
    shown_ids=[f for _,g in groups for f in g]
    missing=[f for f in core.FONT_LIBRARY if f not in shown_ids]
    if missing:
        raise SystemExit("plate 27 misses library fonts: %s" % missing)
    rows=sum(len(g) for _,g in groups); h=150+len(groups)*44+rows*70+260
    im,d=canvas(h,"27  Font library sample sheet (v1.5.1)",
                "Every bundled face, same line, engine size at the 800 master. Pick by role; lock one kit per series.")
    en="CATCH THE LAST BUS!"; enm="Catch the last bus!"
    bn="\u09b6\u09c7\u09b7 \u09ac\u09be\u09b8\u099f\u09be \u09a7\u09b0\u09cb!"
    y=116
    for title,ids in groups:
        d.text((36,y),title,font=F(24,True),fill=TEAL); y+=40
        for fid in ids:
            rel,_,script,roles=core.FONT_LIBRARY[fid]
            lic="Apache 2.0" if os.path.isfile(os.path.join(FD,os.path.dirname(rel),"LICENSE.txt")) else "SIL OFL 1.1"
            size=38 if script=="bengali" else 44
            role=roles[0].replace("bn-","")
            f=core.font(role,size,"bn" if script=="bengali" else "en",None,fid)
            txt=bn if script=="bengali" else (enm if fid in ("source-serif","noto-sans","chakra-petch","caveat","shadows-into-light") else en)
            d.text((36,y+6),fid,font=F(18,True),fill=INK)
            d.text((36,y+30),lic+" | "+", ".join(roles),font=F(14),fill=MUT)
            d.text((320,y+30),txt,font=f,fill=INK,anchor="lm")
            y+=70
        y+=4
    rules=("How to choose: keep the default kit (comic-caps: Kalam Bold capitals, the owner's pick) unless the series brief asks for "
           "another voice. Change a role for the whole series with layout \"fonts\": {\"dialogue\": \"patrick-hand\"}; one line may set "
           "\"font\". The engine FAILs FONT-UNKNOWN (not bundled), FONT-LICENCE-MISSING and FONT-SCRIPT-MISMATCH (Bangla text in a "
           "Latin face). Every face here is free for commercial use; licences sit beside each file in assets/fonts.")
    wrap(d,rules,36,y+10,928,20,True)
    save(im,"27-font-library.png")


def p28():
    """Gutter balloons and sound effects (issue #14): DO places a balloon
    in the white gap above a panel with a short tail, and big, leaning,
    white outlined SFX at their sources; DON'T is a spear tail and SFX
    over a body."""
    do={"canvas":{"w":800,"h":1700},"type_kit":"comic-caps","gutter_balloons":True,
        "panels":[{"id":"A","x":0,"y":10,"w":800,"h":700,"beat":"A","bg":[214,222,236],"ground":0.78},
                  {"id":"B","x":0,"y":960,"w":800,"h":720,"beat":"B","bg":[226,230,214],"ground":0.8}],
        "faces":[F_("ava","A",[300,330,200,215],expression="shock"),
                 F_("bo","B",[320,1010,190,205],expression="worried")],
        "keep_clear":[{"panel":"A","what":"puddle","box":[40,600,230,70]},
                      {"panel":"B","what":"cup","box":[630,1420,80,90]}],
        "items":[{"kind":"bubble","panel":"A","order":1,"speaker":"ava","text":"My new shoes!"},
                 {"kind":"sfx","panel":"A","order":2,"text":"SPLASH","source":"puddle","angle":-12},
                 {"kind":"bubble","panel":"B","order":1,"speaker":"bo","place":"gutter-above","text":"Told you it would rain."},
                 {"kind":"sfx","panel":"B","order":2,"text":"DRIP DRIP","source":"cup","size":54,"angle":9}]}
    good=must_pass(engine(do),"plate 28 DO")
    data=copy.deepcopy(do); layout,_=core.load_layout(data); core.place(layout)
    it={i["text"]:i for i in layout["items"]}
    sp=it["SPLASH"]; sp["x"],sp["y"]=300,470          # over Ava's body
    g=it["Told you it would rain."]; fc=[f for f in layout["faces"] if f["who"]=="bo"][0]
    g["cy"]-=90; tip=(fc["mouth"][0],fc["rect"][1]+6); bx,by=g["cx"],g["cy"]+g["ry"]-4
    g["tail"]={"kind":"triangle","poly":[(bx-13,by),(bx+13,by),tip],"tip":tip,"base":(bx,by),"target":fc["mouth"],"length":tip[1]-by}
    bad_codes=codes(core.check(layout))
    bimg=core.draw(letter_cli.blocking_image(layout),layout)
    im,d=canvas(1700,"28  Gutter balloons and sound effects (v1.5.1)",
                "Left: DO. Right: DON'T (spear tail, sound on a body). The engine fails the right side.")
    paste_scaled(im,good,36,120,440); paste_scaled(im,bimg,524,120,440)
    yb=120+int(1700*440/800)+12
    tag(d,36,yb,"DO: short tail, SFX at source",GREEN)
    tag(d,524,yb,"DON'T: spear tail, sound on a body",RED)
    bad_list=", ".join(c for c in bad_codes if c.startswith(("GUTTER","SFX")))
    if "SFX-COVERS-BODY" not in bad_list or "GUTTER" not in bad_list:
        raise SystemExit("plate 28 DON'T no longer fails the gates it teaches: %s" % bad_list)
    rules=("Gutter balloon: only when the series locks gutter_balloons: true. Set place: \"gutter-above\" on the line; the engine "
           "puts the balloon wholly in the white gap above the panel and a tail of at most 110 px (54 px on a phone) that crosses "
           "the border toward the speaker's head. Stage the head near the top border; a speaker deep in the panel gets "
           "GUTTER-NO-ROOM or GUTTER-TAIL-LONG. SFX: big display letters, white fill, thick dark outline, leaning -35 to 35 degrees "
           "(default -10), beside or on the thing that makes the sound. SFX-COVERS-FACE and SFX-COVERS-BODY fail a sound on a "
           "character; SFX-FAR-FROM-SOURCE fails a floating one. The right side fails: "+bad_list+".")
    wrap(d,rules,36,yb+56,928,21,True)
    save(im,"28-gutter-balloons-sfx.png")


def _paint(img, layout, tops):
    """Replace each panel's flat blocking colour with a soft vertical
    gradient and a few out-of-focus lights, so the plate shows looks on
    something like painted art (the figures stay)."""
    from PIL import ImageFilter
    out = img.copy()
    for p in layout["panels"].values():
        x0, y0, x1, y1 = [int(v) for v in p["rect"]]
        flat = tuple(p.get("bg") or (220, 220, 220))
        top, bot = tops.get(p["id"], (flat, flat))
        w, h = x1 - x0, y1 - y0
        g = Image.new("RGB", (1, h))
        for yy in range(h):
            t = yy / max(1, h - 1)
            g.putpixel((0, yy), tuple(int(top[c] + (bot[c] - top[c]) * t) for c in range(3)))
        g = g.resize((w, h))
        lights = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lights)
        for k in range(6):
            cx = (k * 97 + 31) % max(1, w); cy = (k * 53 + 17) % max(1, int(h * 0.6))
            r = 18 + (k * 11) % 26
            ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 46))
        lights = lights.filter(ImageFilter.GaussianBlur(6))
        g = g.convert("RGBA"); g.alpha_composite(lights); g = g.convert("RGB")
        crop = out.crop((x0, y0, x1, y1))
        px, gp = crop.load(), g.load()
        for yy in range(h):
            for xx in range(w):
                c = px[xx, yy]
                if abs(c[0] - flat[0]) + abs(c[1] - flat[1]) + abs(c[2] - flat[2]) < 10:
                    px[xx, yy] = gp[xx, yy]
        out.paste(crop, (x0, y0))
    return out


def _looks_plate(looks, pal, caps, cap_tops, fname, title, sub, note, zoom=True):
    """A sheet of balloon looks on painted panels (2 columns) plus a row
    of caption looks. Every balloon is placed and checked by the engine
    first, so the plate fails if a look breaks a gate."""
    rows = (len(looks) + 1) // 2
    H = 10 + rows * 442
    tops, panels, faces, items = {}, [], [], []
    who = ["ava", "bo", "kai"]
    for n, spec in enumerate(looks):
        look, reg, txt = spec[:3]
        shape = spec[3] if len(spec) > 3 else None
        col, row = n % 2, n // 2
        pid = "L%d" % n
        x, y = col * 405, 10 + row * 442
        panels.append({"id": pid, "x": x, "y": y, "w": 395, "h": 430,
                       "beat": look, "bg": list(pal[n][0]), "ground": 0.86})
        tops[pid] = pal[n]
        faces.append(F_(who[n % 3], pid, [x + 150, y + 300, 100, 104],
                        expression="shout" if reg == "shout" else "calm"))
        it = {"kind": "bubble", "panel": pid, "order": 1, "speaker": who[n % 3],
              "register": reg, "text": txt, "look": look}
        if look == "tint":
            it["fill"] = [226, 240, 255]       # this speaker's colour
        if shape:
            it["shape"] = shape
        items.append(it)
    lay = {"canvas": {"w": 800, "h": H}, "type_kit": "comic-caps",
           "register_locks": ["despair"],
           "panels": panels, "faces": faces, "items": items}
    layout, f0 = core.load_layout(copy.deepcopy(lay))
    fails = f0 + core.place(layout) + core.check(layout)
    if fails:
        raise SystemExit("%s looks fail their gates: %s" %
                         (fname, "; ".join(str(f) for f in fails)))
    good = core.draw(_paint(letter_cli.blocking_image(layout), layout, tops), layout)
    cp, ci, ctops = [], [], {}
    for n, look in enumerate(caps):
        pid = "C%d" % n
        x = n * 200
        cp.append({"id": pid, "x": x, "y": 10, "w": 192, "h": 300,
                   "beat": look, "bg": [190, 200, 214], "ground": 0.86})
        ctops[pid] = cap_tops[n]
        ci.append({"kind": "caption", "panel": pid, "order": 1, "beat": look,
                   "text": look.upper().replace("-", " "), "look": look, "size": 36})
    cl, cf0 = core.load_layout(copy.deepcopy({"canvas": {"w": 800, "h": 320},
                                             "type_kit": "comic-caps",
                                             "panels": cp, "faces": [],
                                             "items": ci}))
    cfails = cf0 + core.place(cl) + core.check(cl)
    if cfails:
        raise SystemExit("%s captions fail: %s" % (fname, "; ".join(str(f) for f in cfails)))
    cimg = core.draw(_paint(letter_cli.blocking_image(cl), cl, ctops), cl)
    hh = int(H * 560 / 800)
    im, d = canvas(120 + hh + 16 + int(320 * 928 / 800) + 110, title, sub)
    paste_scaled(im, good, 36, 120, 560)
    x2 = 36 + 560 + 24
    ytxt = 120
    if zoom:
        t = layout["items"][0]["tail"]["poly"]
        zx = int(min(q[0] for q in t)) - 40; zy = int(min(q[1] for q in t)) - 46
        z = good.crop((zx, zy, zx + 110, zy + 110)).resize((330, 330), Image.NEAREST)
        im.paste(z, (x2, 120)); d.rectangle([x2, 120, x2 + 330, 450], outline=INK, width=2)
        tag(d, x2, 460, "4x zoom: tail joint", GREEN)
        ytxt = 512
    wrap(d, note, x2, ytxt, 330, 19)
    yc = 120 + hh + 16
    paste_scaled(im, cimg, 36, yc, 928)
    tag(d, 36, yc + int(320 * 928 / 800) + 10, "Caption looks: " + ", ".join(caps), GREEN)
    save(im, fname)


def p29():
    """Balloon and caption looks, first set (v1.6.0)."""
    looks = [("classic", "speech", "Classic line."),
             ("soft", "speech", "Soft edge."),
             ("borderless", "speech", "No line."),
             ("tint", "speech", "My colour."),
             ("gradient", "speech", "Warm glow."),
             ("glow", "speech", "A memory."),
             ("neon", "device", "Phone voice."),
             ("dark", "despair", "It's over."),
             ("veil", "thought", "Inner voice."),
             ("impact", "shout", "RUN!")]
    pal = [((206, 222, 240), (150, 176, 214)), ((246, 226, 214), (214, 170, 160)),
           ((220, 236, 222), (150, 190, 160)), ((236, 230, 246), (186, 170, 214)),
           ((252, 232, 236), (226, 170, 188)), ((44, 52, 90), (20, 24, 48)),
           ((36, 44, 66), (16, 20, 34)), ((70, 60, 64), (30, 24, 28)),
           ((214, 226, 236), (160, 180, 200)), ((255, 232, 190), (240, 170, 110))]
    _looks_plate(looks, pal, ("paper", "dark", "clean", "float"),
                 [((230, 220, 200), (170, 150, 130)), ((120, 150, 190), (60, 70, 96))] * 2,
                 "29-balloon-looks.png", "29  Balloon and caption looks (v1.6.0)",
                 "Drawn at 4x and scaled down: smooth, sharp edges; one outline per shape; a rounded tail joint.",
                 "Set a series look with balloon_look in the lettering layout, or one line with look. "
                 "system lines are always neon, despair lines dark and flashback lines sepia. "
                 "Tint reads each speaker's colour from speaker_fills. Every look keeps its words at "
                 "7:1 contrast or better (LOOK-CONTRAST); an unknown name fails (LOOK-UNKNOWN). "
                 "Pick one look for ordinary speech per series, and use glow, neon, dark and impact "
                 "only where the story changes mode. More looks and shapes: plate 30.")


def p30():
    """Balloon looks and shapes, second set (v1.6.0): series looks ink,
    grey, retro, pop; single-line looks warm, cool, sepia, ghost, fire,
    ice, toxic, royal; new shapes tremble, electric, flashback and
    fuzzy thought; caption looks night, sepia, bar, float-dark."""
    looks = [("ink", "speech", "Heavy ink."),
             ("grey", "speech", "Quiet talk."),
             ("retro", "speech", "Retro card."),
             ("pop", "speech", "Pop! Comedy!"),
             ("warm", "speech", "Good morning."),
             ("cool", "speech", "I'm fine."),
             ("sepia", "flashback", "Years ago..."),
             ("ghost", "fuzzy-thought", "Is it real?"),
             ("fire", "shout", "STOP!"),
             ("ice", "tremble", "S-so cold..."),
             ("toxic", "electric", "Signal lost."),
             ("royal", "speech", "Kneel."),]
    pal = [((236, 236, 236), (196, 196, 200)), ((30, 30, 34), (12, 12, 14)),
           ((246, 230, 196), (214, 180, 130)), ((255, 214, 64), (250, 150, 60)),
           ((255, 236, 200), (250, 190, 140)), ((200, 214, 232), (130, 150, 180)),
           ((214, 196, 160), (160, 130, 96)), ((40, 48, 80), (18, 22, 40)),
           ((60, 20, 14), (20, 8, 6)), ((220, 240, 252), (150, 196, 226)),
           ((20, 28, 20), (8, 14, 8)), ((90, 30, 60), (40, 12, 30))]
    _looks_plate(looks, pal, ("night", "sepia", "bar", "float-dark"),
                 [((60, 80, 130), (20, 30, 60)), ((214, 196, 160), (160, 130, 96)),
                  ((150, 170, 196), (90, 110, 140)), ((236, 240, 246), (200, 210, 224))],
                 "30-balloon-looks-more.png", "30  More looks and shapes (v1.6.0)",
                 "Four more series looks, eight single-line looks, four new balloon shapes.",
                 "Series looks (balloon_look): ink (heavy line), grey (background talk, dark pages), "
                 "retro and pop (hard offset shadow, comedy). Single lines (look): warm, cool, sepia, "
                 "ghost, fire, ice, toxic, royal. New registers: tremble (a shaking voice), electric "
                 "(phone, radio, TV), flashback (wavy edge, always sepia) and fuzzy-thought (fine "
                 "radiating edge, dots to the thinker). Caption looks: night, sepia, bar, float-dark.",
                 zoom=False)


def p31():
    """Containers and chains (v1.6.0): plain talk in an oval, box,
    rectangle, capsule, cushion or cut-corner box; and a long narration
    and a long speech split word for word into a chain, never cut."""
    looks = [("classic", "speech", "Oval.", "oval"),
             ("classic", "speech", "Box.", "box"),
             ("ink", "speech", "Sharp.", "rect"),
             ("soft", "speech", "Capsule.", "pill"),
             ("tint", "speech", "Cushion.", "cushion"),
             ("neon", "speech", "Cut.", "cut")]
    pal = [((206, 222, 240), (150, 176, 214)), ((246, 226, 214), (214, 170, 160)),
           ((236, 236, 236), (196, 196, 200)), ((220, 236, 222), (150, 190, 160)),
           ((236, 230, 246), (186, 170, 214)), ((36, 44, 66), (16, 20, 34))]
    tmp = os.path.join(OUT, "_p31_shapes.png")
    # build the shapes sheet with the shared looks plate, to a temp name
    _looks_plate(looks, pal, ("paper", "dark", "clean", "float"),
                 [((230, 220, 200), (170, 150, 130)), ((120, 150, 190), (60, 70, 96))] * 2,
                 "_p31_shapes.png", "31", "", "", zoom=False)
    shapes = Image.open(tmp).convert("RGB").crop((36, 120, 36 + 560, 120 + int((10 + 3 * 442) * 560 / 800)))
    os.remove(tmp)
    # the chain example: a 30-word narration and a 19-word speech
    lay = {"canvas": {"w": 800, "h": 2000}, "type_kit": "comic-caps",
           "panels": [{"id": "P1", "x": 0, "y": 0, "w": 800, "h": 800, "beat": "a",
                       "bg": [236, 214, 180], "ground": 0.8},
                      {"id": "P2", "x": 0, "y": 900, "w": 800, "h": 1100, "beat": "b",
                       "bg": [236, 214, 180], "ground": 0.8}],
           "faces": [F_("kai", "P1", [300, 470, 200, 210]),
                     F_("ava", "P2", [300, 1640, 220, 240])],
           "items": [{"kind": "caption", "panel": "P1", "order": 1, "beat": "a",
                      "text": "The city had been quiet for three winters. Nobody remembered "
                              "why the bells stopped ringing at dusk, or who had taken the "
                              "ropes down from the tower."},
                     {"kind": "bubble", "panel": "P2", "order": 1, "speaker": "ava",
                      "text": "I know you think the rule is stupid, but my mother wrote it "
                              "after the storm took my father."}]}
    chained, changed = core.chain_layout(copy.deepcopy(lay))
    if len(changed) != 2:
        raise SystemExit("plate 31: chain_layout no longer splits both lines")
    chain_img = must_pass(engine(chained), "plate 31 chain")
    H = 120 + int(2000 * 360 / 800) + 200
    im, d = canvas(max(H, 120 + int(shapes.height * 480 / shapes.width) + 340), "31  Containers and chains (v1.6.0)",
                   "Any container that suits the scene; a long line is split word for word, never cut.")
    im.paste(shapes.resize((480, int(shapes.height * 480 / shapes.width)), Image.LANCZOS), (36, 120))
    paste_scaled(im, chain_img, 560, 120, 360)
    y = 120 + int(shapes.height * 480 / shapes.width) + 14
    tag(d, 36, y, "shape: oval, box, rect, pill, cushion, cut", GREEN)
    tag(d, 560, 120 + int(2000 * 360 / 800) + 10, "letter.py chain", GREEN)
    wrap(d, "Plain talk (speech, vote, device) may sit in any container: set shape on the line or "
            "balloon_shape for the series. Whisper, shout, thought, tremble, electric and system keep "
            "their own shape (SHAPE-LOCKED). A line too long for one balloon, or a narration over 18 "
            "words, is never cut: letter.py chain splits it word for word into joined balloons or "
            "caption boxes stacked top to bottom. A piece may move on to the next panel. The script "
            "keeps the whole line; the text check rejoins the pieces.", 36, y + 50, 480, 19)
    save(im, "31-containers-and-chains.png")


ALL=[p01,p02,p03,p04,p05,p06,p07,p08,p09,p10,p11,p12,p13,p14,p15,p16,
     p17,p18,p19,p20,p21,p22,p23,p24,p25,p26,p27,p28,p29,p30,p31]

if __name__=="__main__":
    args=sys.argv[1:]
    if "--out" in args:
        OUT=os.path.abspath(args[args.index("--out")+1]); os.makedirs(OUT,exist_ok=True)
    only=None
    if "--only" in args:
        only={x.zfill(2) for x in args[args.index("--only")+1].split(",")}
    for fn in ALL:
        if only and fn.__name__[1:] not in only:
            continue
        fn()
