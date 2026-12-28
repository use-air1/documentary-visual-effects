"""Editorial techniques for real supplied media, not semantic or factual inference."""
from effects import *

def rect(a,anchor,region):
 w,h=a.size
 if region is None: region=(max(0,min(.5,anchor[0]-.25)),max(0,min(.92,anchor[1]-.04)),.5,.08)
 x,y,rw,rh=region
 if x<0 or y<0 or rw<=0 or rh<=0 or x+rw>1.000001 or y+rh>1.000001:
  raise ValueError('region must fit normalized image coordinates (x y width height)')
 return tuple(round(v) for v in (x*w,y*h,(x+rw)*w,(y+rh)*h))

def localized(a,anchor,k,p,dim=.2):
 x,y=vgrid(a)
 r=np.hypot((x-anchor[0])*1.1,y-anchor[1])
 m=softstep(r-.24,.36)*k*p
 gray=arr(ImageOps.grayscale(a).convert('RGB'))
 z=arr(a)
 return rgb((z*(1-m[:,:,None])+gray*m[:,:,None])*(1-dim*m[:,:,None]))

def layer_comp(layers,w,h,transforms):
 if len(layers)<2:raise ValueError('Aligned layers required, opaque background first')
 out=Image.new('RGBA',(w,h),(28,32,28,255))
 for i,layer in enumerate(layers):
  scale,dx,dy,opacity=transforms(i,len(layers))
  q=layer.convert('RGBA').resize((max(1,round(w*scale)),max(1,round(h*scale))),B)
  if opacity<1:q.putalpha(q.getchannel('A').point(lambda x:round(x*opacity)))
  out.alpha_composite(q,(round((w-q.width)/2+dx*w),round((h-q.height)/2+dy*h)))
 return out.convert('RGB')

def editorial_frame(id,a,b,t,k,easing,layers,anchor,n,region,inset=None):
 w,h=a.size;p=ease(t,easing)
 if id=='deadpan-punch':
  q=ease(float(clamp((t-.28)/.09)),'out')
  return zoom(a,1+.14*k*q,anchor=anchor)
 if id=='delayed-reveal':
  q=ease(float(clamp((t-.34)/.47)),'smoother')
  return zoom(a,1+.40*k*(1-q),anchor=anchor)
 if id=='isolation-push':
  return localized(zoom(a,1+.13*k*p,anchor=anchor),(.5,.5),k,p,.35)
 if id=='selective-color':return localized(a,anchor,k,p,0)
 if id=='freeze-detail':
  q=ease(float(clamp((t-.28)/.15)),'smooth')*ease(float(clamp((.92-t)/.16)),'smooth')
  return localized(a,anchor,k,q,.4)
 if id=='awkward-hold':return a.copy()
 if id=='negative-space-expand':
  return layer_comp(layers,w,h,lambda i,c:(1 if i==0 else 1-.32*k*p,0,0,1))
 if id=='background-fallaway':
  return layer_comp(layers,w,h,lambda i,c:((1+.24*k*(1-p)) if i==0 else 1+.045*k*p,0,0,1))
 if id=='stepped-paper':
  hold=int(t*8)/8
  def tf(i,c):
   if i==0:return (1.06,0,0,1)
   return (1,.035*k*math.sin(hold*math.pi)*i/(c-1),-.016*k*math.sin(hold*math.pi*2)*i/(c-1),1)
  return zoom(layer_comp(layers,w,h,tf),1+.045*p,anchor=anchor)
 if id=='evidence-card-stack':
  def tf(i,c):
   if i==0:return (1,0,0,1)
   q=ease(float(clamp((t-(i-1)/(c-1)*.67)/.28)),'out')
   return (1,-.055*k*(1-q),.035*k*(1-q),q)
  return layer_comp(layers,w,h,tf)
 if id=='registered-overlay':
  # Stable comparison overlay, deliberately not an endpoint transition.
  return blend(a,b,.55*k*ease(float(clamp((t-.12)/.45)),'smooth'))
 if id=='evidence-loupe':
  q=ease(float(clamp((t-.18)/.28)),'out')
  if q<=0:return a.copy()
  bw,bh=round(w*.39),round(h*.39); sx=max(2,round(bw/(1.7+1.3*k)));sy=max(2,round(bh/(1.7+1.3*k)))
  cx=min(w-sx,max(0,round(anchor[0]*w-sx/2))); cy=min(h-sy,max(0,round(anchor[1]*h-sy/2)))
  crop=a.crop((cx,cy,cx+sx,cy+sy)).resize((bw,bh),B)
  o=a.copy();d=ImageDraw.Draw(o);px=round(w*(inset[0] if inset is not None else (.55 if anchor[0]<.5 else .06)));py=round(h*(inset[1] if inset is not None else .12))
  border=max(1,round(w*.003)); line='#efd780'
  d.rectangle((cx,cy,cx+sx,cy+sy),outline=line,width=border)
  d.line((cx+sx//2,cy+sy//2,px+bw//2,py+bh//2),fill=line,width=border)
  d.rectangle((px-border,py-border,px+bw+border,py+bh+border),fill=line)
  o.paste(crop,(px,py));return blend(a,o,q)
 if id in ('ink-highlight','redaction-peel'):
  x0,y0,x1,y1=rect(a,anchor,region)
  q=ease(float(clamp((t-.13)/.55)),'smooth')
  if id=='redaction-peel':
   o=a.copy();d=ImageDraw.Draw(o)
   left=round(x0+(x1-x0)*q)
   if left<x1:d.rectangle((left,y0,x1,y1),fill='#242e29')
   return o
  if q==0:return a.copy()
  mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask)
  end=round(x0+(x1-x0)*q)
  pts=[(x,y0+round(math.sin(x*.19)*max(1,(y1-y0)*.08))) for x in range(x0,end+1)]
  pts+= [(x,y1+round(math.sin(x*.13+1)*max(1,(y1-y0)*.07))) for x in range(end,x0-1,-1)]
  d.polygon(pts,fill=round(255*.36*k));mask=mask.filter(ImageFilter.GaussianBlur(max(.45,w*.0009)))
  # multiply pigment preserves the printed source's dark details
  z=arr(a);m=np.asarray(mask,dtype=np.float32)/255
  return rgb(z*(1-m[:,:,None]*(1-np.array([1,.78,.26]))))
 raise KeyError(id)
