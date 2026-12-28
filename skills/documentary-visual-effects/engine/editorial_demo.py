"""Original, fictional ink-and-paper demonstration fixtures; not evidence."""
from PIL import Image, ImageDraw, ImageFont
import math, random
def editorial_demo(id,w,h,phase=0):
 s=w/640;v=h/360
 P=lambda x,y:(round(x*s),round(y*v))
 def box(x,y,x2,y2):return (*P(x,y),*P(x2,y2))
 def font(n):
  try:return ImageFont.truetype('DejaVuSans.ttf',max(10,round(n*s)))
  except:return ImageFont.load_default()
 paper=Image.new('RGBA',(w,h),'#e5ddc9');d=ImageDraw.Draw(paper)
 r=random.Random(42)
 for _ in range(270):
  x,y=r.randrange(640),r.randrange(360);d.line((P(x,y),P(x+3,y+2)),fill='#d9d1bf',width=1)
 if id in ('ink-highlight','redaction-peel','evidence-loupe','evidence-card-stack'):
  d.rectangle(box(105,45,535,320),fill='#f7f1e4',outline='#b5aa96',width=max(1,round(s*2)))
  d.text(P(140,73),'ILLUSTRATIVE RECORD',font=font(20),fill='#38473e')
  d.line((P(140,108),P(500,108)),fill='#a7a093',width=max(1,round(s*2)))
  lines=['Proposed expansion: 30 units','Reported capacity: 18 units','Final assessment: revised','Source: fictional demonstration']
  for i,line in enumerate(lines):d.text(P(145,138+i*35),line,font=font(16),fill='#303d36')
  ls=[paper]
  for i,(x,y,c,words) in enumerate([(49,90,'#d2ad75','PLAN'),(225,151,'#b6c3ac','EVIDENCE'),(403,215,'#c5ae9e','RESULT')]):
   layer=Image.new('RGBA',(w,h));ld=ImageDraw.Draw(layer)
   ld.rectangle(box(x+4,y+5,x+198,y+100),fill=(83,68,53,58))
   ld.rectangle(box(x,y,x+194,y+94),fill=c,outline='#595b4c',width=max(1,round(s)))
   ld.text(P(x+14,y+12),words,font=font(17),fill='#303e35')
   for j in range(3):ld.line((P(x+14,y+41+11*j),P(x+154-j*12,y+41+11*j)),fill='#5e695d',width=max(1,round(s)))
   ls.append(layer)
  return paper.convert('RGB'),paper.convert('RGB'),ls
 if id in ('deadpan-punch','delayed-reveal','smash-cut-irony','registered-overlay'):
  # Fictional, editorial illustration: an empty arena despite a sold-out claim.
  d.rectangle(box(0,102,640,291),fill='#566c65')
  for j in range(5):
   y=115+j*30
   d.polygon([P(0,y),P(640,y),P(640,y+22),P(0,y+22)],fill=('#8fa599' if j%2 else '#acb8a5'))
   for x in range(12,640,31):
    d.rounded_rectangle(box(x,y+2,x+23,y+19),radius=max(1,round(s*3)),fill='#bbc4b0',outline='#677c6f',width=max(1,round(s)))
  d.rectangle(box(0,291,640,360),fill='#91ac99')
  d.line((P(0,319),P(640,319)),fill='#f0e8d3',width=max(1,round(s*2)))
  d.rectangle(box(253,125,387,191),fill='#e9dec1',outline='#31483e',width=max(1,round(s*2)))
  d.text(P(268,139),'SOLD OUT',font=font(19),fill='#31483e')
  d.text(P(270,165),'FICTIONAL DEMO',font=font(9),fill='#596c5f')
  # Wide shot: ticket kiosk placard, seats visibly empty.
  arena=paper.convert('RGB')
  if id=='registered-overlay':
   # Independent, aligned drawing of an arena's later layout.
   after=paper.copy();ad=ImageDraw.Draw(after)
   ad.rectangle(box(0,192,640,291),fill='#b7a48a')
   for x in (86,242,397):
    ad.rectangle(box(x,198,x+135,279),fill='#d9c9ae',outline='#5f6d60',width=max(1,round(s*2)))
    ad.rectangle(box(x+36,226,x+100,279),fill='#859586')
   return arena,after.convert('RGB'),[paper]
  if id=='smash-cut-irony':
   sign=Image.new('RGBA',(w,h),'#d8c8a4');sd=ImageDraw.Draw(sign)
   sd.rectangle(box(116,104,524,256),fill='#e9dec1',outline='#34493f',width=max(2,round(s*4)))
   sd.text(P(176,132),'SOLD OUT',font=font(51),fill='#34493f')
   sd.text(P(240,202),'FICTIONAL DEMO',font=font(16),fill='#596c5f')
   return sign.convert('RGB'),arena,[paper]
  return arena,arena,[paper]
 # Original illustration of a player alone on a court. Actual independent foreground.
 d.rectangle(box(0,166,640,360),fill='#78958b')
 d.polygon([P(0,360),P(166,182),P(485,182),P(640,360)],fill='#91a89a')
 for a,b in [((166,182),(485,182)),((0,359),(640,359)),((85,272),(557,272)),((320,182),(320,360))]:d.line((P(*a),P(*b)),fill='#e9e6d4',width=max(1,round(s*2)))
 d.rectangle(box(55,121,585,166),fill='#c3b79f')
 for x in range(55,585,36):d.line((P(x,121),P(x,166)),fill='#a79e89',width=1)
 d.line((P(0,180),P(640,180)),fill='#374940',width=max(1,round(s*3)))
 layer=Image.new('RGBA',(w,h));ld=ImageDraw.Draw(layer);dx=60*phase if id in ('freeze-detail','awkward-hold') else 0
 def q(x,y,x2,y2):return box(x+dx,y,x2+dx,y2)
 ld.ellipse(q(298,117,342,162),fill='#c08b67',outline='#39423c',width=max(1,round(s*2)))
 ld.polygon([P(298+dx,155),P(344+dx,155),P(360+dx,220),P(280+dx,220)],fill='#bd744d',outline='#36463d')
 ld.line((P(302+dx,219),P(289+dx,277)),fill='#37463c',width=max(3,round(s*13)))
 ld.line((P(338+dx,219),P(351+dx,277)),fill='#37463c',width=max(3,round(s*13)))
 ld.line((P(292+dx,166),P(264+dx,197)),fill='#c08b67',width=max(2,round(s*10)))
 ld.line((P(348+dx,166),P(373+dx,205)),fill='#c08b67',width=max(2,round(s*10)))
 ld.ellipse(q(367,197,407,246),outline='#4a5345',width=max(2,round(s*4)))
 ld.line((P(385+dx,244),P(369+dx,260)),fill='#4a5345',width=max(2,round(s*4)))
 a=paper.copy();a.alpha_composite(layer)
 b=paper.copy();bd=ImageDraw.Draw(b)
 bd.rectangle(box(235,85,405,159),fill='#475e50');bd.text(P(257,99),'PROMISE',font=font(24),fill='#f3e9cb');bd.text(P(258,132),'ILLUSTRATION',font=font(11),fill='#f3e9cb')
 if id=='smash-cut-irony':return b.convert('RGB'),a.convert('RGB'),[paper,layer]
 if id=='registered-overlay':
  # Same geometry, altered court structure: illustrative then/now, not footage.
  b=paper.copy();bd=ImageDraw.Draw(b);bd.rectangle(box(180,139,458,224),fill='#bda98a',outline='#5c6b5d',width=max(2,round(s*2)));bd.rectangle(box(280,171,365,224),fill='#8a9b88')
 return a.convert('RGB'),b.convert('RGB'),[paper,layer]
