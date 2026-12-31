#!/usr/bin/env python3
"""Code-rendered reference plates for Webtoon Studio v1.3.0.

All diagrams drawn with PIL primitives + DejaVu Sans (Bitstream Vera /
public-domain DejaVu changes). Plates 11/12/17-20 embed only the owner's
own segment thumbnails (paths below, overridable by env vars).
Plates 17-20 are the owner's Nano Tech segments as DIRECT visual
reference (visual/structure only, never storyline). Plates 05-08
show the nano-default lettering preset at true-ish size.
No external art is bundled. Run: python3 make_plates.py
"""
import math, os, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = 1000
INK=(28,32,44); PAPER=(252,250,246); MUT=(95,102,120); LINE=(28,32,44)
TEAL=(20,150,150); CORAL=(235,95,80); AMBER=(240,175,55); GREEN=(70,165,95)
BLUE=(70,115,210); PINK=(240,140,175); LILAC=(150,130,215); CREAM=(255,243,214)
PALE=(232,238,248); RED=(205,45,45)
FD="/usr/share/fonts/truetype/dejavu/"
def F(sz,bold=False,obl=False):
    n="DejaVuSans-Bold.ttf" if bold else "DejaVuSans-Oblique.ttf" if obl else "DejaVuSans.ttf"
    return ImageFont.truetype(FD+n,sz)
def canvas(h,title,sub):
    im=Image.new("RGB",(W,h),PAPER); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,92],fill=INK)
    d.text((36,16),title,font=F(34,True),fill=(255,255,255))
    d.text((36,58),sub,font=F(20),fill=(200,210,230))
    d.text((36,h-34),"Code-rendered plate - copy the structure, not a style. See README.md in this folder.",font=F(16),fill=MUT)
    return im,d
def save(im,name):
    p=os.path.join(HERE,name)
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
        if code not in "FGH": slime(d,x+110,y+185,38,TEAL)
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
# 05 -----------------------------------------------------------------
def p05():
    im,d=canvas(1720,"05  Bubble system: nano-default registers","Shape = register. Geometry fixed for all webtoons; colours/font adapt to the series LOCK")
    rows=[
      ("SPEECH oval","Short bubble stays short: width follows text, clamp 220-680 at 800. Aspect 1.25-2.3, padding side 40+ / vertical 28+, font 34-38, max 4 centred lines."),
      ("URGENT THOUGHT spike-rim","Spike-rim oval, italic, alone in gutter, NO tail. Panic inside one head."),
      ("QUIET THOUGHT scalloped cloud","Scalloped cloud + dotted link circles 18/12/8 to the head. Calm inner voice."),
      ("SHOUT jagged","Jagged starburst, bold 46-60. One shout per beat."),
      ("DESPAIR black fuzzy","Black fuzzy bubble, light text. Dread, grief, a voice going dark."),
      ("SYSTEM flat tinted oval","Flat tinted oval (LOCK fill, never speech white). Game/system voice, short tail or none."),
      ("VOTE equal pair","Plain ovals, ALL-CAPS, exactly equal width, no tails. The choice is the panel."),
    ]
    y=125
    for i,(label,note) in enumerate(rows):
        cx,cy=250,y+72
        if i==0:
            oval_bubble(d,[70,cy-52,300,cy+52],"Wait.",24)
            oval_bubble(d,[330,cy-58,660,cy+58],"I kept the key\nthe whole time.",24)
            cx=365
        elif i==1: spike_rim(d,cx,cy,190,62,"Take mine. Take mine.",23)
        elif i==2:
            cloud(d,cx-30,cy,170,60,"he lied to me",23)
            for r,dx in ((15,215),(11,262),(7,298)):
                d.ellipse([cx+dx-r,cy+34-r,cx+dx+r,cy+34+r],fill=(255,255,255),outline=LINE,width=3)
        elif i==3: spiky(d,cx,cy,190,68,"RUN!",40)
        elif i==4: tinted_oval(d,[cx-190,cy-58,cx+190,cy+58],"no way back",fill=(24,20,18),sz=23,color=(247,242,231))
        elif i==5: tinted_oval(d,[cx-200,cy-52,cx+200,cy+52],"QUEST UPDATED",(216,221,227),22)
        elif i==6:
            oval_bubble(d,[60,cy-52,320,cy+52],"STAY",24)
            oval_bubble(d,[370,cy-52,630,cy+52],"RUN",24)
        wrap(d,label,690,y+8,280,20,True)
        y+=165
        d.line([(36,y-14),(964,y-14)],fill=(222,226,235),width=2)
    y+=6
    for label,note in rows:
        y=wrap(d,label+": "+note,36,y,928,19)+4
    wrap(d,"Same geometry, LOCK colours: speech oval recolour test -",36,y+8,560,20,True)
    tinted_oval(d,[610,y-2,830,y+58],"Wait.",fill=(255,243,214))
    tinted_oval(d,[845,y-2,964,y+58],"Wait.",fill=(216,221,227))
    save(im,"05-bubble-system.png")
# 06 -----------------------------------------------------------------
def p06():
    im,d=canvas(1120,"06  Tails: stubby triangle, stops short","Length 28-60, base 18-36, tip stops 12-45px short of the head (at 800). H1: name the speaker")
    box(d,[36,130,470,800],fill=(235,248,240),outline=GREEN,width=4); tag(d,60,152,"DO",GREEN)
    d.rectangle([60,330,446,640],fill=PALE,outline=LINE,width=3)
    person(d,170,640,230,BLUE); person(d,360,640,165,CORAL)
    # straddle-top oval over panel edge, stubby tail stopping short
    d.polygon([(196,318),(228,318),(186,382)],fill=(255,255,255),outline=LINE,width=3)
    oval_bubble(d,[80,222,360,322],"You came back.",23)
    d.polygon([(352,452),(378,452),(362,492)],fill=(255,255,255),outline=LINE,width=3)
    oval_bubble(d,[245,368,455,456],"I promised.",23)
    wrap(d,"Speech oval straddles the panel top edge. Tail base on the speaker-side bottom quadrant, tip short of the head, never touching the face. Higher bubble reads first.",60,655,386,20)
    box(d,[530,130,964,800],fill=(253,238,238),outline=RED,width=4); tag(d,554,152,"DON'T",RED)
    d.rectangle([554,330,940,640],fill=PALE,outline=LINE,width=3)
    person(d,650,640,200,BLUE); person(d,830,640,200,CORAL)
    oval_bubble(d,[570,222,860,310],"Who said this?",23)
    d.polygon([(700,310),(720,310),(838,420)],fill=(255,255,255),outline=RED,width=3)
    d.polygon([(640,560),(660,560),(655,452)],fill=(255,255,255),outline=RED,width=3)
    wrap(d,"Tail into empty sky / wrong speaker / crossing a bubble / touching the face / over-long across the panel: all FAIL. A tail to nothing is the flaw never to copy.",554,655,386,20)
    wrap(d,"Quiet thought uses the dotted link 18/12/8 instead of a tail. Urgent thought and vote take no tail. Every bubble names tail_target in the plan; the auditor names every speaker without guessing (H1).",36,825,928,21,True)
    save(im,"06-tail-do-dont.png")
# 07 -----------------------------------------------------------------
def p07():
    im,d=canvas(1180,"07  Captions bare in gutter + SFX at source","Caption = bare text, no box (nano-default). SFX hand-lettered on art beside its visible source")
    # bare caption above panel
    wrap(d,"Inside Kiro.",60,140,500,34,obl=True)
    d.rectangle([36,205,600,560],fill=(238,232,220),outline=LINE,width=3)
    d.rectangle([380,290,540,560],fill=(150,105,70),outline=LINE,width=4)
    d.ellipse([498,420,524,446],fill=AMBER,outline=LINE,width=3)
    person(d,190,560,280,BLUE)
    d.text((110,300),"SLAM!",font=F(64,True),fill=CORAL,stroke_width=2,stroke_fill=INK)
    wrap(d,"Bare serif caption in the white gutter, clearance 56+ from art. Serif 36-42, 1-2 lines, split never shrink, law/place/time only. Peak SFX 100-170 CAPS at its source, no box.",36,580,564,20)
    wrap(d,"tap tap",60,700,300,40,obl=True,color=MUT)
    wrap(d,"small 34-52 lowercase",60,752,300,19,color=MUT)
    d.text((320,690),"stretch...",font=F(60,True),fill=TEAL)
    wrap(d,"medium 56-90",330,770,300,19,color=MUT)
    d.rectangle([36,820,340,930],fill=(40,44,60),outline=LINE,width=3)
    d.text((80,845),"splash",font=F(52,True),fill=(255,255,255),stroke_width=2,stroke_fill=INK)
    wrap(d,"light SFX on dark art, dark outline",36,942,340,19,color=MUT)
    # right column: display, verdict, capsule adapted, sound-first
    wrap(d,"This is the town.",620,140,344,34,True,align="center")
    wrap(d,"Opening display caption 52-64, once per episode.",640,196,324,19,color=MUT,align="center")
    d.rectangle([640,265,964,420],fill=PALE,outline=LINE,width=3)
    person(d,800,420,150,CORAL)
    wrap(d,"She had already decided.",620,438,344,27,obl=True,align="center")
    wrap(d,"Verdict caption below the panel, same bare form.",640,514,324,19,color=MUT,align="center")
    d.rounded_rectangle([655,565,949,640],radius=36,fill=(40,44,60),outline=LINE,width=3)
    bubble_text(d,802,602,"That night.",26,color=(255,255,255))
    tag(d,655,650,"ADAPTED",AMBER)
    wrap(d,"Capsule ONLY on a dark/full-bleed LOCK page. Adapted fallback, not Nano-derived. Never mixed with bare in one series.",640,698,324,19)
    wrap(d,"hiss...",640,815,324,40,obl=True,color=MUT,align="center")
    arrow(d,(802,872),(802,920),RED,5)
    d.rectangle([700,930,904,1010],fill=(255,243,214),outline=LINE,width=3)
    wrap(d,"Sound-first gutter SFX: heard before its source panel. One SFX per source, max 2 per panel.",640,1025,324,19)
    save(im,"07-caption-sfx.png")
# 08 -----------------------------------------------------------------
def p08():
    im,d=canvas(1320,"08  Phone-width lettering proof","Same segment at 800 and 390. Every text element once. H1-H5 pass criteria on the plate")
    def segment(ox,oy,scale):
        w=int(560*scale)
        d.text((ox,oy),"Inside Kiro.",font=F(max(12,int(38*scale)),False,True),fill=INK)
        py=oy+int(190*scale)
        d.rectangle([ox,py,ox+w,py+int(430*scale)],fill=(200,225,245),outline=LINE,width=3)
        # straddle speech oval
        bw,bh=int(330*scale),int(110*scale)
        d.polygon([(ox+int(150*scale),py-int(6*scale)),(ox+int(185*scale),py-int(6*scale)),(ox+int(140*scale),py+int(52*scale))],fill=(255,255,255),outline=LINE,width=2)
        d.ellipse([ox+int(40*scale),py-int(105*scale),ox+int(40*scale)+bw,py-int(105*scale)+bh],fill=(255,255,255),outline=LINE,width=3)
        bubble_text(d,ox+int(40*scale)+bw//2,py-int(105*scale)+bh//2,"You came back.",max(11,int(36*scale)))
        person(d,ox+int(150*scale),py+int(430*scale),int(300*scale),BLUE)
        person(d,ox+int(430*scale),py+int(430*scale),int(240*scale),CORAL)
        d.text((ox+int(330*scale),py+int(300*scale)),"tap tap",font=F(max(11,int(40*scale)),False,True),fill=INK)
        # gutter thought below
        gy=py+int(470*scale)
        spike_rim(d,ox+w//2,gy+int(55*scale),int(200*scale),int(55*scale),"Take mine.",max(11,int(34*scale)))
        return gy+int(130*scale)
    wrap(d,"800 master (shown 560 wide)",36,120,560,20,True)
    segment(36,180,1.0)
    wrap(d,"390 phone (shown 390 wide)",620,120,344,20,True)
    segment(620,180,390/560)
    y=1010
    for line in ["H1 tail target named without guessing.  H2 register read from shape alone.",
                 "H3 reading order top-to-bottom: caption, straddle bubble, SFX at source, gutter thought.",
                 "H4 no face/action covered; SFX beside its source.  H5 all text readable at 390, no zoom.",
                 "No text below 34px at 800. Contrast at least 4.5:1. A proof never passes a sample gate."]:
        y=wrap(d,line,36,y,928,21,True)+6
    save(im,"08-lettering-proof-phone-width.png")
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
        d.rectangle([520+i*70,600,580+i*70,660],fill=c,outline=LINE,width=2)
    wrap(d,"PALETTE (locked hex in registry)",520,675,420,19,True,MUT)
    person(d,880,730,190,(190,195,205)); slime(d,790,730,42,TEAL)
    wrap(d,"SCALE vs human",720,745,220,19,True,MUT,align="center")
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
    places=[(150,240,"POOL\n(plate P-01)",TEAL),(470,220,"MARKET\n(plate P-02)",AMBER),(180,665,"HOME (P-03)",CORAL),(520,665,"GATE (P-04)",LILAC)]
    for x,y,lab,c in places:
        d.ellipse([x-42,y-42,x+42,y+42],fill=c,outline=LINE,width=3)
        wrap(d,lab,x-80,y+50,160,18,True,align="center")
    # route
    pts=[(150,240),(320,330),(435,470),(470,220)]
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
# 11 / 12 --------------------------------------------------------------
def thumb_plate(src_path,name,title,sub,notes,footer,arrows=()):
    im,d=canvas(1500,title,sub)
    if os.path.exists(src_path):
        src=Image.open(src_path).convert("RGB")
        src.thumbnail((360,1330))
        src=src.quantize(colors=160,method=Image.MEDIANCUT).convert("RGB")
        im.paste(src,(36,120)); d.rectangle([36,120,36+src.width,120+src.height],outline=LINE,width=3)
    else:
        wrap(d,"Own-work thumbnail not found at build time.",36,160,360,22,True)
    y=140
    for head,body,col in notes:
        tag(d,440,y,head,col); y+=52
        y=wrap(d,body,440,y,524,21)+26
    for ay in arrows:
        arrow(d,(432,ay),(402,ay),RED,5)
    wrap(d,footer,440,y,524,20,True)
    save(im,name)
def p11():
    src=os.environ.get("GOOD_SEGMENT","/home/hatch/workspace/squishy-folk/drama-serial/nano-series/storyboard/ep01-final/07.webp")
    thumb_plate(src,"11-good-segment-own-work.png","11  Good segment (own work, thumbnail)",
      "Owner's Nano segment ep01/07, downscaled - structure to copy, art stays with its series",
      [("VARIED PANELS","Full-width establishing panel, then an offset detail panel, then a reaction panel. Heights and widths change with the beat.",GREEN),
       ("DETAIL BEFORE DECISION","The pool rim / water detail carries the price of the choice before anyone acts.",TEAL),
       ("SFX AT SOURCE","'stretch...' sits at the droplet being pulled, no balloon, short.",BLUE),
       ("FACES LARGE","Speaking faces read at phone width; expressions carry the emotion, captions do not explain them.",LILAC),
       ("CAUSE CHAIN","Refusal -> cost named -> sacrifice offered. Each panel forces the next.",CORAL)],
      "Copy: panel variety, detail insert, SFX placement, face size. Do NOT copy: these characters, palette, or dialogue into another series.")
def p12():
    src=os.environ.get("BAD_SEGMENT","/home/hatch/workspace/squishy-folk/anime/jelly-inspired-cast/webtoon-final/ep01/10.webp")
    thumb_plate(src,"12-bad-segment-annotated-own-work.png","12  Bad segment, annotated (own work)",
      "Owner's Night Ledger ep01/10, downscaled - kept as a failure example, not a style",
      [("FAIL 1: GUTTER PILLS","Every speech bubble is a rounded-rect pill floating in the white gutter. Banned shape, banned place.",RED),
       ("FAIL 2: STABBING TAILS","Long thin tails cross panel borders and stab into heads/hair. Tails stop 50-60% short, inside the panel.",RED),
       ("FAIL 3: TINY GROUP FACES","Five named characters in one wide panel with dialogue. Max 3 in close/medium; group wide = establishing, no dialogue.",RED),
       ("FAIL 4: UNIFORM PANELS","Same full-width boxes, same framing rhythm. No detail-first or pause beat; reads as slides.",RED),
       ("FIX","Lock dialogue first, reserve bubble_space inside panels, oval bubbles, crop to 2-3 big faces, vary type/gap per beat.",GREEN)],
      "Copy: nothing visual. Use as the audit checklist: gutter pills? crossing tails? tiny speakers? uniform boxes? Any yes = FAIL.",arrows=(185,455,330,900))
# 13 -----------------------------------------------------------------
def p13():
    im,d=canvas(920,"13  Anti-'tagged AI image' test","A pretty image with no beat is not a panel. A panel proves five fields.")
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
    wrap(d,"Validator: missing any of the five fields = FAIL, however pretty the art. Fix the plan, then generate once per planned panel.",36,735,928,23,True)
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
    person(d,650,600,200,BLUE); person(d,800,600,200,CORAL)
    tail(d,700,455,655,462,.55); oval_bubble(d,[575,395,790,470],"Then we go.",20)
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
        slime(d,130,y+82,30,c) if "Milo" in name else wrap(d,"▦",105,y+18,60,34,True,c,align="center")
        wrap(d,name,215,y+8,360,23,True); wrap(d,why,215,y+42,360,20,color=MUT)
        y+=112
    box(d,[630,130,964,720],fill=(253,238,238),outline=RED,width=4); tag(d,654,152,"LEAVE OUT",RED)
    outs=["Sheets of characters\nnot in this panel","Every place plate\nin the world","Whole episode /\nseason dumps","Unlabelled images\n(no role named)"]
    y=220
    for o in outs:
        d.text((665,y),"\u2717",font=F(30,True),fill=RED)
        y=wrap(d,o,710,y+2,230,21)+34
    wrap(d,"Name the role of every supplied image at intake: editing target, identity reference, layout reference, or previous segment. Extra references dilute identity and drift the style.",36,760,928,22,True)
    save(im,"16-reference-selection-minimal.png")


# 17-20 Nano direct visual reference (owner's own work) -----------------
NANO_DIR="/home/hatch/workspace/squishy-folk/drama-serial/nano-series/storyboard/ep01-final/"
def nano_plate(env,default,name,title,notes,footer):
    src=os.environ.get(env,NANO_DIR+default)
    thumb_plate(src,name,title,
      "Owner's Nano Tech segment - VISUAL/STRUCTURE ONLY, not storyline",
      notes,footer)
def p17():
    nano_plate("NANO_01","01.webp","17-nano-opening-caption-rhythm.png",
      "17  Nano visual: opening caption + panel rhythm",
      [("BARE DISPLAY CAPTION","Opening line sits as bare text in the white gutter. No box, no capsule. This is the nano-default caption.",GREEN),
       ("PANEL RHYTHM","Offset sky/town strips, varied panel widths and heights, large white gutters. Rhythm varies with the beat.",TEAL),
       ("SFX AT SOURCE","Small lowercase SFX beside the small character's feet, on the art, no box.",BLUE),
       ("STRADDLE SPEECH","Speech oval straddles the panel top edge, two centred lines. Check the tail target yourself (H1) - form is the lesson, aim must still name the speaker.",CORAL)],
      "Copy: bare gutter caption, offset strips, gutter rhythm, SFX at feet. Do NOT copy: characters, palette, dialogue, or story.")
def p18():
    nano_plate("NANO_07","07.webp","18-nano-speech-thought-registers.png",
      "18  Nano visual: speech + urgent thought registers",
      [("IN-PANEL SPEECH","Speech oval in the panel top with a short stubby tail stopping short of the speaker.",GREEN),
       ("STRADDLE SPEECH","Second oval straddles the detail panel top edge; reading order stays top-to-bottom.",TEAL),
       ("SFX AT SOURCE","'stretch...' beside the droplet being pulled, medium band, no box.",BLUE),
       ("URGENT THOUGHT","Spike-rim oval alone in the gutter, italic, no tail. Shape alone reads panic-thought.",LILAC)],
      "Copy: register shapes, stubby tails, gutter thought beat. Do NOT copy: characters, palette, dialogue, or story.")
def p19():
    nano_plate("NANO_14","14.webp","19-nano-caption-soundfirst-quietthought.png",
      "19  Nano visual: bare caption, sound-first, quiet thought",
      [("BARE SERIF CAPTION","Two-line serif caption, left-aligned in the gutter above the panel, clearance from art. One alignment per series.",GREEN),
       ("SOUND-FIRST SFX","Gutter SFX heard before the next panel shows its source. Suspense without a caption.",BLUE),
       ("QUIET THOUGHT","Scalloped cloud below the panel with a small dotted link circle toward the head. Calm register, distinct from spike-rim.",LILAC)],
      "Copy: bare caption placement, sound-first beat, scalloped cloud + dotted link. Do NOT copy: characters, palette, dialogue, or story.")
def p20():
    nano_plate("NANO_25","25.webp","20-nano-system-shout-dark.png",
      "20  Nano visual: system voice, shout, dark panels",
      [("BARE CAPTION","Short bare serif caption in the white gutter over dark panels. Gutter stays light, caption stays bare.",GREEN),
       ("SYSTEM OVAL","Silver-grey flat tinted oval in the panel top, short tail. Fill separates system voice from speech white.",TEAL),
       ("SHOUT + SFX","Jagged shout bubble; light SFX with outline on dark art beside its source.",CORAL),
       ("RENDERING","Dark panel values held inside the same form; lettering geometry unchanged by palette.",BLUE)],
      "Copy: system fill, jagged shout, light-on-dark SFX, bare caption on dark. Do NOT copy: characters, palette, dialogue, or story.")

if __name__=="__main__":
    for fn in (p01,p02,p03,p04,p05,p06,p07,p08,p09,p10,p11,p12,p13,p14,p15,p16,p17,p18,p19,p20):
        fn()
