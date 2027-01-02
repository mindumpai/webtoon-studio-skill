import json
OUT='/home/claude/webtoon-studio-skill/examples/demo-comedy-ep01/lettering/'
BG=[206,224,238]; GR=[176,146,112]
D=dict(body_color=[222,168,52],skin=[214,160,120],hair=[34,28,26],hair_style="long")
B=dict(body_color=[46,128,104],skin=[246,206,170],hair=[156,68,40],hair_style="short")
Y=dict(kind="device",body_color=[150,96,176])
def face(panel,who,box,expr,extra,**kw):
    f=dict(panel=panel,who=who,box=box,expression=expr); f.update(extra); f.update(kw); return f
def panel(pid,x,y,w,h,beat,**kw):
    p=dict(id=pid,x=x,y=y,w=w,h=h,beat=pid,beat_text=beat,bg=BG,ground=0.8,ground_color=GR); p.update(kw); return p
def bub(panel,order,speaker,text,**kw):
    d=dict(kind="bubble",panel=panel,order=order,speaker=speaker,register="speech",text=text); d.update(kw); return d
segs={}
# seg 1: P01 y60 h900 | gap160 | P02 y1120 h400 | gap200 | P03 y1720 h700 | gap 180 | P04 ...
y1=60; y2=y1+900+160; y3=y2+400+200; y4=y3+700+180
segs['01']=dict(canvas=dict(w=800,h=y4+860+500),panels=[
  panel("P01",0,y1,800,900,"Dilnoza and Bartek glare across a tower of dirty dishes"),
  panel("P02",300,y2,460,400,"a hand slams a cheap smart speaker onto the counter"),
  panel("P03",50,y3,700,700,"Dilnoza presents the speaker as the judge; it says hello"),
  panel("P04",0,y4,800,860,"both promise the speaker's word is final and shake on it")],
 faces=[face("P01","Dilnoza",[50,y1+450,170,180],"anger",D),
        face("P01","Bartek",[580,y1+620,170,180],"anger",B),
        face("P02","Yessa",[340,y2+230,150,120],"neutral",Y),
        face("P03","Dilnoza",[80,y3+260,160,170],"joy",D),
        face("P03","Yessa",[520,y3+550,170,130],"neutral",Y),
        face("P04","Dilnoza",[80,y4+400,180,190],"joy",D),
        face("P04","Bartek",[540,y4+600,180,190],"neutral",B)],
 keep_clear=[dict(panel="P01",box=[340,y1+560,120,44],what="stacked dirty plate",shape="box",color=[240, 240, 232]),dict(panel="P01",box=[315,y1+612,170,44],what="stacked dirty plate",shape="box",color=[226, 232, 214]),dict(panel="P01",box=[330,y1+664,140,44],what="stacked dirty plate",shape="box",color=[240, 240, 232]),dict(panel="P01",box=[305,y1+716,190,44],what="stacked dirty plate",shape="box",color=[232, 222, 200]),dict(panel="P01",box=[325,y1+768,150,44],what="stacked dirty plate",shape="box",color=[240, 240, 232]),dict(panel="P01",box=[300,y1+820,200,44],what="stacked dirty plate",shape="box",color=[226, 232, 214]),
   dict(panel="P02",box=[345,y2+24,150,110],what="Dilnoza's hand",color=[214,160,120],sleeve=[222,168,52]),
   dict(panel="P04",box=[310,y4+700,100,80],what="Dilnoza's hand",color=[214,160,120],sleeve=[222,168,52]),dict(panel="P04",box=[410,y4+700,100,80],what="Bartek's hand",color=[246,206,170],sleeve=[46,128,104])],
 items=[dict(kind="caption",panel="P01",order=1,beat="P01",text="Flat 4B. Day 19 of the dish war."),
   bub("P01",2,"Dilnoza","Your turn, Bartek. Obviously."),
   bub("P01",3,"Bartek","I did them Tuesday, Dilnoza!"),
   dict(kind="sfx",panel="P02",order=1,text="THUNK",source="Yessa"),
   bub("P03",1,"Dilnoza","Our new judge. Still updating."),
   bub("P03",2,"Yessa","Hello. You are right.",register="device"),
   bub("P04",1,"Dilnoza","Deal? Whatever it says, goes."),
   bub("P04",2,"Bartek","Deal. Whatever it says, goes.")])
y5=60; y6=y5+700+220; y7=y6+820+160; y8=y7+400+160
segs['02']=dict(canvas=dict(w=800,h=y8+940+540),panels=[
  panel("P05",0,y5,800,700,"Dilnoza asks the judge; it agrees with her"),
  panel("P06",40,y6,720,820,"Bartek asks the opposite; it agrees with him too",tilt_deg=4),
  panel("P07",140,y7,520,400,"silent beat: the speaker sits there, light glowing, nobody speaks"),
  panel("P08",0,y8,800,940,"both realise the judge agrees with everybody")],
 faces=[face("P05","Dilnoza",[90,y5+270,160,170],"joy",D),
        face("P05","Yessa",[520,y5+540,160,130],"neutral",Y),
        face("P06","Bartek",[130,y6+300,160,170],"anger",B),
        face("P06","Yessa",[500,y6+640,160,130],"neutral",Y),
        face("P07","Yessa",[300,y7+180,200,150],"neutral",Y),
        face("P08","Dilnoza",[40,y8+360,200,210],"shock",D),
        face("P08","Bartek",[560,y8+680,200,210],"shock",B)],
 keep_clear=[],
 items=[bub("P05",1,"Dilnoza","Yessa, is it Bartek's turn?"),
   bub("P05",2,"Yessa","Yes. You are right.",register="device"),
   bub("P06",1,"Bartek","Yessa, is it Dilnoza's turn?"),
   bub("P06",2,"Yessa","Yes. You are right.",register="device"),
   bub("P08",1,"Dilnoza","It agrees with everybody!",register="shout"),
   bub("P08",2,"Bartek","So... we both wash?")])
y9=60; y10=y9+700+200; y11=y10+520+220
segs['03']=dict(canvas=dict(w=800,h=y11+1200+60),panels=[
  panel("P09",60,y9,680,700,"silent: they wash the dishes side by side, Dilnoza sulking, Bartek pleased"),
  panel("P10",200,y10,560,520,"Dilnoza whispers to the speaker; its light blinks"),
  panel("P11",0,y11,800,1200,"the updated speaker says she is wrong; both freeze",ground=0.5)],
 faces=[face("P09","Dilnoza",[120,y9+260,160,170],"anger",D),
        face("P09","Bartek",[520,y9+330,160,170],"joy",B),
        face("P10","Yessa",[560,y10+360,160,130],"neutral",Y),
        face("P11","Dilnoza",[60,y11+180,200,210],"shock",D,floor_y=y11+600),
        face("P11","Bartek",[540,y11+240,200,210],"shock",B,floor_y=y11+600),
        face("P11","Yessa",[230,y11+860,340,260],"neutral",Y)],
 keep_clear=[dict(panel="P09",box=[300,y9+540,200,130],what="sink full of soap suds",shape="box",color=[190,222,240]),dict(panel="P09",box=[340,y9+500,120,36],what="stacked dirty plate",shape="box",color=[240,240,232]),dict(panel="P09",box=[305,y9+560,80,70],what="Dilnoza's hand",color=[214,160,120],sleeve=[222,168,52]),dict(panel="P09",box=[415,y9+560,80,70],what="Bartek's hand",color=[246,206,170],sleeve=[46,128,104])],
 items=[bub("P10",1,"offpanel:left","Yessa... am I ever wrong?",register="whisper",voice="Dilnoza"),
   dict(kind="sfx",panel="P10",order=2,text="BLIP",source="Yessa"),
   bub("P11",1,"Yessa","Update complete. You are wrong.",register="device")])
for k,v in segs.items():
    v.update(lang="en",type_kit="comic-caps",register_locks=["shout"])
    json.dump(v,open(OUT+k+'.layout.json','w'),indent=1)
    print(k, v['canvas'])
