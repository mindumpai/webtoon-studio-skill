import sys
from PIL import Image, ImageDraw, ImageFont
EP='/home/claude/webtoon-studio-skill/examples/demo-comedy-ep01/'
F='/home/claude/webtoon-studio-skill/assets/fonts/'
art=Image.open(EP+'art/01.textfree.png')
cov=Image.new('RGB',(800,1100),(206,224,238))
# the P01 stand-in scene (faces + plate tower), cropped from the text-free master
crop=art.crop((0,480,800,960))
cov.paste(crop,(0,560))
d=ImageDraw.Draw(cov)
t=ImageFont.truetype(F+'luckiestguy/LuckiestGuy-Regular.ttf',96)
s=ImageFont.truetype(F+'notosans/NotoSans.ttf',34)
for i,line in enumerate(["YES, YOU","ARE RIGHT"]):
    wdt=d.textlength(line,font=t); d.text(((800-wdt)/2,110+i*115),line,font=t,fill=(150,96,176),stroke_width=6,stroke_fill=(20,24,31))
line="Episode 1"; wdt=d.textlength(line,font=s); d.text(((800-wdt)/2,380),line,font=s,fill=(20,24,31))
line="stand-in blocking art, not final art"; s2=ImageFont.truetype(F+'notosans/NotoSans.ttf',26); wdt=d.textlength(line,font=s2); d.text(((800-wdt)/2,440),line,font=s2,fill=(20,24,31))
d.rectangle([0,0,799,1099],outline=(20,24,31),width=4)
cov.save(EP+'webtoon/cover.png')
print('cover ok')
