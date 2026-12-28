"""Original editorial illustrations, not documentary evidence."""
from PIL import Image,ImageDraw,ImageFilter
import random, math
def demo(w,h,kind=0,phase=0):
 # Text-free scenes in editorial engraving style, with actual separate layered depths.
 r=random.Random(51+kind);s=w/640; H=h/360
 def xy(x,y):return (round(x*s),round(y*H))
 layers=[Image.new('RGBA',(w,h)) for _ in range(3)]
 d=ImageDraw.Draw(layers[0]);d.rectangle((0,0,w,h),fill=('#b8b9aa' if kind==0 else '#c9bba3'))
 for i in range(180):
  x=r.randrange(640);y=r.randrange(360);d.line([xy(x,y),xy(x+9,y+3)],fill=(100,98,84,28),width=1)
 sun=(440,77) if kind==0 else (440,77)
 d.ellipse([xy(sun[0]-35,sun[1]-35),xy(sun[0]+35,sun[1]+35)],fill='#d9b986')
 for i in range(3):
  pts=[xy(0,200+i*25)]+[xy(j*40,150+i*25+r.randrange(32)) for j in range(17)]+[xy(640,360),xy(0,360)]
  d.polygon(pts,fill=['#aab1a6','#8f9b90','#71887f'][i])
 m=ImageDraw.Draw(layers[1]);m.rectangle([xy(0,240),xy(640,310)],fill='#7b8070')
 for j in range(12):
  x=j*58-12; top=132+r.randrange(75); bw=35+r.randrange(20)
  m.rectangle([xy(x,top),xy(x+bw,270)],fill=['#807a68','#9b8e75','#716d60'][j%3],outline='#494f48',width=max(1,int(s)))
  m.polygon([xy(x-4,top),xy(x+bw/2,top-22),xy(x+bw+4,top)],fill='#454d46')
  for i in range(3):
   for y in range(int(top+12),260,22):
    u=x+6+i*bw/3;m.rectangle([xy(u,y),xy(u+5,y+9)],fill='#cbbd9e')
 m.rectangle([xy(0,288),xy(640,302)],fill='#454f48')
 f=ImageDraw.Draw(layers[2]);f.polygon([xy(0,315),xy(640,286),xy(640,360),xy(0,360)],fill='#394b43')
 for t in range(10):
  x=t*70-30; f.line([xy(x,340),xy(x+32,302)],fill='#b6a582',width=max(1,int(s*2)))
 # Foreground subject changes between scenes, with intentional bright circles aligned.
 if kind==0:
  f.rectangle([xy(88,100),xy(122,309)],fill='#3a4b43')
  f.ellipse([xy(57,60),xy(153,156)],fill='#56695d',outline='#283c36',width=max(1,int(s*3)))
  f.rectangle([xy(70,107),xy(139,116)],fill='#a79b7d')
 else:
  # Original stylized observatory / antenna, similar palette but distinct shapes.
  f.polygon([xy(74,304),xy(107,110),xy(146,304)],fill='#40534c')
  f.ellipse([xy(55,58),xy(155,158)],fill='#424f45',outline='#baa67b',width=max(1,int(s*4)))
  f.line([xy(105,110),xy(152,68)],fill='#b6a582',width=max(1,int(s*3)))
 if phase:
  x=35+570*phase
  f.rectangle([xy(x-32,284),xy(x+24,304)],fill='#b19b6a')
  for dx in (-22,15):f.ellipse([xy(x+dx-5,299),xy(x+dx+5,309)],fill='#252d29')
 out=layers[0].copy()
 for l in layers[1:]:out.alpha_composite(l)
 return out.convert('RGB'),layers
