"""Deterministic rendering primitives; normalized coordinates and RGB working space."""
from PIL import Image, ImageOps, ImageFilter, ImageEnhance, ImageDraw
import numpy as np, math
B=Image.Resampling.BICUBIC
def clamp(a):return np.clip(a,0,1)
def ease(t,e):
 if e=='linear':return t
 if e=='smoother':return t*t*t*(t*(6*t-15)+10)
 if e=='in':return t*t*t
 if e=='out':return 1-(1-t)**3
 return t*t*(3-2*t)
def cover(im,size):
 return ImageOps.fit(im,size,method=Image.Resampling.LANCZOS)
def arr(im):return np.asarray(im,dtype=np.float32)/255
def rgb(a):return Image.fromarray(np.uint8(clamp(a)*255+.5),'RGB')
def blend(a,b,t):return Image.blend(a.convert('RGB'),b.convert('RGB'),float(clamp(t)))
def masked(a,b,m):
 m=np.broadcast_to(clamp(m),(a.height,a.width))
 return Image.composite(b.convert('RGB'),a.convert('RGB'),Image.fromarray(np.uint8(m*255+.5),'L'))
def softstep(v,w=.035):return clamp(v/max(w,.00001)+.5)
def zoom(im,s,dx=0,dy=0,angle=0,anchor=(.5,.5)):
 w,h=im.size; s=max(1.0,s); sx=w/s;sy=h/s
 x=anchor[0]*w+dx*w-sx/2;y=anchor[1]*h+dy*h-sy/2
 x=min(max(0,x),w-sx);y=min(max(0,y),h-sy)
 if angle: im=im.rotate(angle,resample=B,expand=False)
 o=im.transform((w,h),Image.Transform.EXTENT,(x,y,x+sx,y+sy),resample=B)
 
 return o
def blur(im,amount):return im.filter(ImageFilter.GaussianBlur(max(0,amount)))
def vgrid(im):
 w,h=im.size
 return np.mgrid[0:h,0:w][::-1]/np.array([w-1,h-1])[:,None,None]
def frame(effect,a,b,t,I=.65,easing='smooth',layers=(),seed=11,anchor=(.5,.5),ref=None,n=0,region=None,inset=None):
 p=ease(t,easing); w,h=a.size; x,y=vgrid(a); pulse=math.sin(math.pi*p); k=I
 if effect in EDITORIAL:
  from editorial import editorial_frame
  return editorial_frame(effect,a,b,t,k,easing,layers,anchor,n,region,inset)
 # Real layers are transparent PNGs, from back to front, in full-frame aligned coordinates.
 if effect.startswith('parallax-') or effect=='rack-focus':
  if len(layers)<2:raise ValueError('Requires aligned transparent foreground and background layers')
  out=Image.new('RGBA',(w,h),(17,22,24,255))
  for j,src in enumerate(layers):
   z=j/max(1,len(layers)-1); q=src.convert('RGBA')
   if effect=='parallax-track': ox=(p-.5)*.10*k*(.22+z);oy=0;scale=1.16
   elif effect=='parallax-rise':ox=0;oy=(p-.5)*.09*k*(.2+z);scale=1.15
   elif effect=='parallax-dolly':ox=(p-.5)*.018*k*z;oy=0;scale=1+(.02+.15*z)*p*k
   elif effect=='parallax-orbit':ox=math.sin((p-.5)*1.0)*.12*k*z;oy=math.sin(p*math.pi)*.012*k*z;scale=1.12
   elif effect=='parallax-pullback':ox=0;oy=0;scale=1+(.025+.16*z)*(1-p)*k
   else:ox=oy=0;scale=1;q=blur(q,(abs(z-(1-p)))*w*.014*k)
   # affine offset with transparent edges for foreground, bottom image covers.
   rw,rh=round(w*scale),round(h*scale)
   q=q.resize((rw,rh),B);out.alpha_composite(q,(round((w-rw)/2+ox*w),round((h-rh)/2+oy*h)))
  return out.convert('RGB')
 if effect=='slow-push':return zoom(a,1+.13*k*p,anchor=anchor)
 if effect=='slow-pull':return zoom(a,1+.13*k*(1-p),anchor=anchor)
 if effect=='detail-punch':return zoom(a,1+.30*k*p,anchor=anchor)
 if effect=='context-reveal':return zoom(a,1+.34*k*(1-p),anchor=anchor)
 if effect=='pan-left':return zoom(a,1+.22*k,(p-.5)*-.14*k,anchor=anchor)
 if effect=='pan-right':return zoom(a,1+.22*k,(p-.5)*.14*k,anchor=anchor)
 if effect=='tilt-up':return zoom(a,1+.25*k,0,(p-.5)*-.17*k,anchor=anchor)
 if effect=='tilt-down':return zoom(a,1+.25*k,0,(p-.5)*.17*k,anchor=anchor)
 if effect=='diagonal-rostrum':return zoom(a,1+.25*k,(p-.5)*.12*k,(p-.5)*-.10*k,anchor=anchor)
 if effect=='ken-burns':return zoom(a,1+.18*k*p,(p-.5)*.075*k,(p-.5)*-.048*k,anchor=anchor)
 if effect=='breathing-camera':return zoom(a,1+.04*k*(.5+.5*math.sin(2*math.pi*t-.6)),anchor=anchor)
 if effect=='handheld-drift':
  # Band-limited motion, no independent per-frame jitter. Crop protects edges.
  return zoom(a,1+.10*k,k*(.006*math.sin(2*math.pi*1.25*t)+.004*math.sin(2*math.pi*2.1*t+.3)),k*(.004*math.sin(2*math.pi*1.6*t)+.003*math.sin(2*math.pi*.65*t)),.3*k*math.sin(2*math.pi*.8*t))
 if effect=='impact-settle':return zoom(a,1+k*.07*math.exp(-5*t),.015*k*math.sin(18*t)*math.exp(-5*t),.008*k*math.sin(24*t)*math.exp(-6*t))
 if effect=='whip-reframe':return blur(zoom(a,1+.26*k,(p-.5)*.17*k),pulse*w*.009*k)
 # Transition endpoints exactly equal inputs. Match cuts need an intentionally aligned clip pair.
 if effect in TRANSITIONS:
  if t<=0:return a.copy()
  if t>=1:return b.copy()
  if effect in ('hard-cut','smash-cut-irony') or effect.startswith('match-'):return a.copy() if t<.5 else b.copy()
  if effect=='exclusion-dissolve':
   aa,bb=arr(a),arr(b);ex=aa+bb-2*aa*bb
   # Pulse endpoints exact; peak may be reduced with intensity.
   return rgb((1-k*pulse)*((1-p)*aa+p*bb)+k*pulse*ex)
  if effect=='light-leak-cut':
   # A motivated cut, not a generic crossfade. Light peaks briefly at the cut.
   o=arr(a if t<.5 else b); rad=np.exp(-(((x-(t*1.4-.2))/.32)**2+((y-.45)/.8)**2))*math.exp(-((t-.5)/.13)**2)*k*.65
   return rgb(1-(1-o)*(1-rad[:,:,None]*np.array([1,.74,.40])))
 if effect=='warm-grade':
  return rgb(arr(a)*np.array([1+.06*k,1+.015*k,1-.085*k]))
 if effect=='cool-grade':return rgb(arr(a)*np.array([1-.075*k,1+.02*k,1+.065*k]))
 if effect=='monochrome':return ImageEnhance.Color(a).enhance(1-k)
 if effect=='sepia':
  z=arr(a);m=z@np.array([[.393,.349,.272],[.769,.686,.534],[.189,.168,.131]])
  return rgb(z*(1-k)+m*k)
 if effect=='contrast':return ImageEnhance.Contrast(a).enhance(1+.22*k)
 if effect=='soft-highlight':
  z=arr(a);light=np.maximum(z-.55,0);return rgb(z-light*light*.7*k)
 if effect=='shadow-lift':
  z=arr(a);return rgb(z+.09*k*(1-z)**2)
 if effect=='vignette':
  r=((x-.5)**2+(y-.5)**2);return rgb(arr(a)*(1-k*.55*r)[:,:,None])
 if effect=='film-grain':
  rng=np.random.default_rng(seed+n); noise=rng.normal(0,.038*k,(h,w,1));return rgb(arr(a)+noise)
 if effect=='light-leak-overlay':
  z=arr(a);rad=np.exp(-(((x-(p*1.5-.3))/.28)**2+((y-.25)/.80)**2))*pulse*k*.65;return rgb(1-(1-z)*(1-rad[:,:,None]*np.array([1,.72,.37])))
 if effect=='edge-fog':
  z=arr(a);m=np.exp(-((x-.02)/.2)**2)*.15*k;return rgb(z*(1-m[:,:,None])+np.array([.76,.75,.70])*m[:,:,None])
 if effect=='soft-focus':return blend(a,blur(a,w*.006*k),.6*k)
 if effect=='selective-focus':
  m=clamp(np.hypot(x-anchor[0],y-anchor[1])/.6)*k;return masked(a,blur(a,w*.008*k),m)
 if effect=='spotlight':
  r=np.hypot(x-anchor[0],y-anchor[1]);m=1-k*.38*softstep(r-.2,.30);return rgb(arr(a)*m[:,:,None])
 if effect=='halftone-print':
  z=arr(a);l=np.mean(z,axis=2);dist=np.hypot((x*w%7)-3.5,(y*h%7)-3.5);dots=(dist<3.5*(1-l)).astype(float);ink=np.stack([1-dots*.8]*3,axis=2);return rgb(z*(1-k)+ink*k)
 if effect=='detail-sharpen':return blend(a,a.filter(ImageFilter.UnsharpMask(radius=1.5,percent=110,threshold=3)),k)
 if effect=='letterbox':
  o=a.copy();dr=ImageDraw.Draw(o);bh=round(h*.085*k);dr.rectangle((0,0,w,bh),fill='black');dr.rectangle((0,h-bh,w,h),fill='black');return o
 if effect=='split-compare':
  o=masked(a,b,softstep(x-.5,.003));ImageDraw.Draw(o).line((w//2,0,w//2,h),fill='#d5ccbb',width=2);return o
 if effect=='reveal-compare':return masked(a,b,softstep(p-x,.005))
 if effect=='picture-in-picture':
  s=.37;bw,bh=int(w*s),int(h*s);o=a.copy();dr=ImageDraw.Draw(o);px,py=w-bw-15,h-bh-15;dr.rectangle((px-3,py-3,px+bw+3,py+bh+3),fill='#e6dfce');o.paste(b.resize((bw,bh),B),(px,py));return o
 if effect=='crop-detail':return zoom(a,1+.8*k,anchor=anchor)
 if effect in TIMES:return a
 raise KeyError(effect)
TRANSITIONS=set('hard-cut match-geometry match-action match-color exclusion-dissolve light-leak-cut smash-cut-irony'.split())
TIMES=set('freeze-hold slow-motion speed-up speed-ramp reverse-replay freeze-detail awkward-hold'.split())
EDITORIAL=set('deadpan-punch delayed-reveal isolation-push negative-space-expand background-fallaway selective-color freeze-detail awkward-hold evidence-loupe ink-highlight registered-overlay stepped-paper redaction-peel evidence-card-stack'.split())
LAYER_EFFECTS=set('negative-space-expand background-fallaway stepped-paper evidence-card-stack'.split())
PAIR_EFFECTS=TRANSITIONS|set('registered-overlay split-compare reveal-compare picture-in-picture'.split())
