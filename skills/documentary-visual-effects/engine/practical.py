"""Evidence-directed visual operations; all coordinates are on the output canvas."""
from effects import *
PRACTICAL=set('point-callout leader-callout evidence-link route-trace route-progress polygon-highlight region-bracket measurement-span tracked-crop tracked-marker tracked-privacy-blur privacy-pixelate silhouette-reveal mask-focus mask-outline layered-depth-reveal archival-matte contact-sheet side-by-side-fit difference-inspection comparison-flicker temporal-echo action-trail horizon-level document-scroll'.split())
PATH=set('leader-callout evidence-link route-trace route-progress polygon-highlight measurement-span action-trail'.split())
TRACK=set('tracked-crop tracked-marker tracked-privacy-blur'.split())
MASK=set('silhouette-reveal mask-focus mask-outline'.split())
REGION=set('region-bracket privacy-pixelate document-scroll'.split())
PAIR=set('side-by-side-fit difference-inspection comparison-flicker'.split())
LAYER=set('layered-depth-reveal contact-sheet'.split())
COLOR='#e9bb64'
DARK='#263c36'
def coords(pt,w,h):return (round(pt[0]*(w-1)),round(pt[1]*(h-1)))
def pos_at(track,t):
 for a,b in zip(track,track[1:]):
  if t<=b[0]:
   q=(t-a[0])/(b[0]-a[0]);return tuple(a[i]+(b[i]-a[i])*q for i in (1,2))
 return tuple(track[-1][1:])
def partial(path,p):
 lengths=[math.dist(a,b) for a,b in zip(path,path[1:])]
 remain=sum(lengths)*p;out=[path[0]]
 for a,b,L in zip(path,path[1:],lengths):
  if remain>=L:out.append(b);remain-=L
  elif L:out.append(tuple(x+(y-x)*remain/L for x,y in zip(a,b)));break
 return out
def mark(d,pt,r,sw,fill=None):
 x,y=pt;d.ellipse((x-r,y-r,x+r,y+r),outline=COLOR,width=sw,fill=fill)
def regionpx(r,w,h):
 x,y,rw,rh=r;return round(x*w),round(y*h),round((x+rw)*w),round((y+rh)*h)
def practical_frame(id,a,b,t,k,easing,layers,anchor,region,opt,history):
 w,h=a.size;p=ease(t,easing);sw=max(2,round(w*.003));r=max(5,round(w*.014));o=a.copy();d=ImageDraw.Draw(o)
 path=opt.get('path');track=opt.get('track');mask=opt.get('mask')
 if id=='point-callout':
  pt=coords(anchor,w,h);mark(d,pt,r+round((1-p)*r*k),sw);d.ellipse((pt[0]-sw,pt[1]-sw,pt[0]+sw,pt[1]+sw),fill=COLOR)
 elif id in ('leader-callout','evidence-link','route-trace','route-progress','measurement-span','action-trail'):
  # Constant spatial coordinate inputs, never inferred from source.
  points=[coords(v,w,h) for v in path];q=partial(points,p)
  if id=='action-trail':
   # show only recent portion of supplied trajectory, avoiding fake tracking
   q=partial(points,t);start=partial(points,max(0,t-.32))[-1]
   j=min(range(len(q)),key=lambda j:math.dist(q[j],start));q=[start]+q[j+1:]
  if id=='route-progress':
   d.line(points,fill='#687c71',width=sw);d.line(q,fill=COLOR,width=sw*2);mark(d,q[-1],r//2,sw,fill=COLOR)
  elif id=='measurement-span':
   a1,b1=points[0],points[-1];d.line(q,fill=COLOR,width=sw)
   dx=b1[0]-a1[0];dy=b1[1]-a1[1];L=max(1,math.hypot(dx,dy));nx=-dy/L*r;ny=dx/L*r
   for x,y in (a1,b1):
    d.line((round(x-nx),round(y-ny),round(x+nx),round(y+ny)),fill=COLOR,width=sw)
  elif id=='evidence-link':
   d.line(q,fill=COLOR,width=sw)
   for pt in points:
    if math.dist(q[-1],pt)<r or pt in q:mark(d,pt,r//2,sw,fill=DARK)
  else:
   d.line(q,fill=COLOR,width=sw*2 if id=='route-trace' else sw)
   if id=='leader-callout':mark(d,points[0],r,sw)
   if id=='action-trail':
    for pt in q[::max(1,len(q)//5)]:mark(d,pt,max(2,r//3),sw)
 elif id=='polygon-highlight':
  poly=[coords(v,w,h) for v in path];m=Image.new('L',(w,h));ImageDraw.Draw(m).polygon(poly,fill=255)
  z=arr(a);v=np.asarray(m)/255;alpha=.25*k*p*v
  o=rgb(z*(1-alpha[:,:,None])+np.array([.91,.73,.39])*alpha[:,:,None]);ImageDraw.Draw(o).line(poly+[poly[0]],fill=COLOR,width=sw)
 elif id=='region-bracket':
  x,y,x1,y1=regionpx(region,w,h);g=max(3,round(min(x1-x,y1-y)*.21))
  for X,Y,sx,sy in [(x,y,1,1),(x1,y,-1,1),(x,y1,1,-1),(x1,y1,-1,-1)]:
   d.line([(X+sx*g,Y),(X,Y),(X,Y+sy*g)],fill=COLOR,width=sw*2)
 elif id=='tracked-crop':
  return zoom(a,1+.65*k,anchor=pos_at(track,t))
 elif id=='tracked-marker':
  mark(d,coords(pos_at(track,t),w,h),r,sw)
 elif id in ('tracked-privacy-blur','privacy-pixelate'):
  if id=='tracked-privacy-blur':
   x,y=pos_at(track,t);rw,rh=region[2:];region=(max(0,min(1-rw,x-rw/2)),max(0,min(1-rh,y-rh/2)),rw,rh)
  x,y,x1,y1=regionpx(region,w,h);patch=a.crop((x,y,x1,y1))
  if id=='privacy-pixelate':
   block=max(12,round(w*.033));patch=patch.resize((max(1,patch.width//block),max(1,patch.height//block)),Image.Resampling.BOX).resize(patch.size,Image.Resampling.NEAREST)
  else:patch=blur(patch,max(12,w*.037))
  o.paste(patch,(x,y))
 elif id=='silhouette-reveal':
  dim=rgb(arr(a)*(.16+.12*np.mean(arr(a),axis=2)[:,:,None]));return Image.composite(blend(dim,a,p),a,mask)
 elif id=='mask-focus':
  low=rgb(arr(blur(a,w*.008*k))*(1-.36*k*p));return Image.composite(a,low,mask)
 elif id=='mask-outline':
  f=max(3,2*sw+1);edge=np.maximum(0,np.asarray(mask.filter(ImageFilter.MaxFilter(f)),dtype=float)-np.asarray(mask.filter(ImageFilter.MinFilter(f)),dtype=float))/255
  return masked(a,Image.new('RGB',(w,h),COLOR),edge*p)
 elif id=='layered-depth-reveal':
  out=layers[0].copy()
  for j,l in enumerate(layers[1:]):
   q=l.copy();alpha=ease(float(clamp((t-j*.15)/.55)),'smooth');q.putalpha(q.getchannel('A').point(lambda v:round(v*alpha)));out.alpha_composite(q)
  return out.convert('RGB')
 elif id=='archival-matte':
  # Preserve source aspect ratio when input is loaded in fit mode; frame itself is a matte.
  inset=round(w*.035);o=Image.new('RGB',(w,h),'#ded7c7');d=ImageDraw.Draw(o);d.rectangle((inset-2,inset-2,w-inset+1,h-inset+1),outline='#9d957f',width=sw)
  o.paste(ImageOps.contain(a,(w-2*inset,h-2*inset)),(inset,inset))
 elif id=='contact-sheet':
  cols=min(3,len(layers));rows=math.ceil(len(layers)/cols);gap=max(4,w//65);cw=(w-(cols+1)*gap)//cols;ch=(h-(rows+1)*gap)//rows
  o=Image.new('RGB',(w,h),'#d8ceba')
  for j,l in enumerate(layers):
   tile=ImageOps.contain(l.convert('RGB'),(cw,ch));xx=gap+(j%cols)*(cw+gap);yy=gap+(j//cols)*(ch+gap);o.paste(tile,(xx+(cw-tile.width)//2,yy+(ch-tile.height)//2))
 elif id=='side-by-side-fit':
  o=Image.new('RGB',(w,h),'#262f2b');gap=max(6,w//70);cw=(w-3*gap)//2
  for j,l in enumerate((a,b)):
   q=ImageOps.contain(l,(cw,h-2*gap));o.paste(q,(gap+j*(cw+gap)+(cw-q.width)//2,(h-q.height)//2))
 elif id=='difference-inspection':
  diff=np.max(np.abs(arr(a)-arr(b)),axis=2);m=clamp((diff-.06)*3)*p*k
  return masked(a,Image.new('RGB',(w,h),'#e4a45a'),m)
 elif id=='comparison-flicker':
  # Slow toggling, no rapid strobe; use only on aligned comparable media.
  return a.copy() if t<.4 or t>=.8 else b.copy()
 elif id=='temporal-echo':
  if history:
   for j,old in enumerate(history):o=blend(o,old,(.09+.025*j)*k)
  return o
 elif id=='horizon-level':
  angle=opt['angle'];rad=math.radians(abs(angle));scale=max(math.cos(rad)+h/w*math.sin(rad),math.cos(rad)+w/h*math.sin(rad))+0.018
  return zoom(a,scale,angle=angle)
 elif id=='document-scroll':
  x,y,rw,rh=region
  # Show entire selected column width, then move that viewport down the region.
  # If the whole region fits, center it without cropping it arbitrarily.
  viewport=max(.02,rw); scale=1/viewport
  first=y+min(rh,viewport)/2;last=y+rh-min(rh,viewport)/2
  return zoom(a,scale,anchor=(x+rw/2,first+(last-first)*p))
 else:raise KeyError(id)
 return o
