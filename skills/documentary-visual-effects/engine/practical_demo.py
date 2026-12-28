"""Synthetic evidence fixtures, clearly identified as illustrative."""
from PIL import Image,ImageDraw,ImageFont
import math
def fixture(id,w,h,t=0):
 xscale=w/640;yscale=h/360
 P=lambda x,y:(round(x*xscale),round(y*yscale))
 B=lambda x,y,x1,y1:(*P(x,y),*P(x1,y1))
 def font(n):
  try:return ImageFont.truetype('DejaVuSans.ttf',max(9,round(n*xscale)))
  except:return ImageFont.load_default()
 def label(d,word,at=(18,330)):d.text(P(*at),word,font=font(12),fill='#f7edda')
 a=Image.new('RGB',(w,h),'#253b35');d=ImageDraw.Draw(a);b=a.copy()
 track=[[0,.26,.51],[.25,.38,.49],[.5,.52,.46],[.75,.66,.5],[1,.77,.58]]
 opts={'path':[[.25,.5],[.4,.3],[.57,.5],[.76,.67]],'track':track,'angle':-7}
 anchor=(.48,.49);region=(.3,.34,.33,.26);ls=[];m=Image.new('L',(w,h))
 if id in {'route-trace','route-progress','polygon-highlight','measurement-span','point-callout','leader-callout'}:
  # Fictional coastline and locations, not geographic claims.
  d.polygon([P(0,0),P(640,0),P(640,105),P(530,117),P(460,91),P(380,156),P(310,108),P(260,145),P(195,130),P(145,180),P(0,120)],fill='#b6ba98',outline='#e6dec1')
  d.polygon([P(0,250),P(115,241),P(190,284),P(290,251),P(365,286),P(445,240),P(540,255),P(640,230),P(640,360),P(0,360)],fill='#a4ad90',outline='#e6dec1')
  for j in range(1,7):
   d.line((P(j*90,30),P(j*90,330)),fill='#788e7d',width=1)
  for j in range(1,5):d.line((P(0,j*60),P(640,j*60)),fill='#788e7d',width=1)
  opts['path']=[[.15,.53],[.35,.47],[.50,.55],[.70,.46],[.84,.50]]
  if id=='polygon-highlight':opts['path']=[[.62,.05],[.86,.08],[.83,.29],[.69,.35],[.60,.25]]
  if id=='measurement-span':opts['path']=[[.18,.53],[.80,.53]]
  if id=='leader-callout':opts['path']=[[.35,.47],[.42,.39],[.59,.39]]
  anchor=(.35,.47);label(d,'ILLUSTRATIVE MAP • NOT GEOGRAPHIC DATA')
 elif id in {'tracked-crop','tracked-marker','tracked-privacy-blur','privacy-pixelate','action-trail','temporal-echo','silhouette-reveal','mask-focus','mask-outline'}:
  d.rectangle(B(0,74,640,360),fill='#78978a')
  for x,y,x1,y1 in [(65,95,575,310),(120,95,520,310),(65,199,575,199),(320,95,320,310)]:d.line((*P(x,y),*P(x1,y1)),fill='#e4e4ce',width=max(1,round(w/330)))
  from practical import pos_at
  pos=pos_at(track,t) if id in {'tracked-crop','tracked-marker','tracked-privacy-blur','action-trail','temporal-echo'} else (.48,.49)
  cx,cy=pos[0]*640,pos[1]*360
  d.ellipse(B(cx-14,cy-40,cx+14,cy-12),fill='#b77e5b',outline='#334c40',width=2)
  d.rounded_rectangle(B(cx-21,cy-12,cx+21,cy+28),radius=max(4,round(w/100)),fill='#bd754d',outline='#354b41',width=2)
  d.line((*P(cx-8,cy+28),*P(cx-16,cy+52)),fill='#34483e',width=max(5,w//80))
  d.line((*P(cx+8,cy+28),*P(cx+15,cy+52)),fill='#34483e',width=max(5,w//80))
  dm=ImageDraw.Draw(m);dm.ellipse(B(cx-14,cy-40,cx+14,cy-12),fill=255);dm.rounded_rectangle(B(cx-21,cy-12,cx+21,cy+28),radius=4,fill=255)
  dm.line((*P(cx-8,cy+28),*P(cx-16,cy+52)),fill=255,width=max(5,w//80));dm.line((*P(cx+8,cy+28),*P(cx+15,cy+52)),fill=255,width=max(5,w//80))
  opts['path']=[v[1:] for v in track];region=(.41,.35,.14,.30)
  label(d,'ILLUSTRATIVE ACTION • NOT A RECORDED MATCH')
 elif id=='horizon-level':
  d.rectangle(B(0,0,640,180),fill='#9fac9c');d.rectangle(B(0,180,640,360),fill='#486759')
  d.line((*P(0,180),*P(640,180)),fill='#f5e7c8',width=3);d.rectangle(B(260,126,376,178),fill='#d6ba8d');a=a.rotate(7,resample=Image.Resampling.BICUBIC,fillcolor='#486759')
 elif id in {'archival-matte','document-scroll','region-bracket','evidence-link','contact-sheet','layered-depth-reveal'}:
  paper='#e4dcc8';a=Image.new('RGB',(w,h),paper);d=ImageDraw.Draw(a)
  d.rectangle(B(105,45,535,323),fill='#f7eedb',outline='#a39d8b',width=2)
  d.text(P(142,74),'ILLUSTRATIVE RECORD',font=font(22),fill='#304a3c')
  for j in range(6):
   d.text(P(145,122+j*26),['Proposal  •  30 units','Revision  •  18 units','Review  •  pending','No verified finding','Original fixture','Not a historical record'][j],font=font(15),fill='#415446')
  region=(.20,.39,.59,.1) if id=='region-bracket' else (.20,.15,.60,.62)
  if id=='evidence-link':opts['path']=[[.28,.38],[.78,.38],[.78,.48],[.28,.48]]
  ls=[Image.new('RGBA',(w,h),'#dad2be')]
  for j,(cx,cy) in enumerate([(60,80),(218,135),(374,190)]):
   l=Image.new('RGBA',(w,h));ld=ImageDraw.Draw(l);ld.rectangle(B(cx,cy,cx+200,cy+112),fill=['#afbdab','#d9bd8a','#bd917c'][j],outline='#535d4c',width=2)
   ld.text(P(cx+15,cy+14),['PLAN','REVIEW','RESULT'][j],font=font(24),fill='#364b3d')
   for i in range(3):ld.line((*P(cx+17,cy+55+i*14),*P(cx+175-i*17,cy+55+i*14)),fill='#677766',width=2)
   ls.append(l)
  if id=='contact-sheet':
   ls=[a.convert('RGBA')]
   for j in range(1,4):
    q=Image.new('RGBA',(w,h),['#afbdab','#d9bd8a','#bd917c'][j-1]);qd=ImageDraw.Draw(q);qd.text(P(130,100),['PLAN','REVIEW','RESULT'][j-1],font=font(52),fill='#364b3d');ls.append(q)
 else:
  for x in range(70,570,100):d.rectangle(B(x,90,x+75,300),fill='#b5b69a',outline='#ead8b5',width=2)
  d.rectangle(B(220,40,420,90),fill='#d3bc8e');d.text(P(239,53),'ILLUSTRATIVE',font=font(21),fill='#32483e')
  b=a.copy();bd=ImageDraw.Draw(b);bd.rectangle(B(270,130,450,260),fill='#ba8867',outline='#e4ca91',width=2)
 opts['mask']=m
 return a,b,ls,anchor,region,opts
