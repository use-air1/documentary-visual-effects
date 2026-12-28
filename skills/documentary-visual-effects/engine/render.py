#!/usr/bin/env python3
import argparse,json,math,os,subprocess,sys,tempfile,pathlib
from PIL import Image,ImageDraw,ImageFont
from effects import *
from demo import demo
import practical as pr
from practical_demo import fixture
ROOT=pathlib.Path(__file__).parent
CAT=json.loads((ROOT/'catalog.json').read_text())
IDS={a['id']:a for a in CAT}
def frames(path,size,fps,duration,fit=False):
 if not path:return None
 try:
  im=Image.open(path).convert('RGB')
  if fit:return [ImageOps.pad(im,size,method=Image.Resampling.LANCZOS,color='#26302b')]
  return [cover(im,size)]
 except Exception:pass
 w,h=size
 vf=f'fps={fps},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1' if fit else f'fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1'
 cmd=['ffmpeg','-v','error','-threads','1','-filter_threads','1','-i',str(path),'-t',str(duration),'-vf',vf,'-threads','1','-f','rawvideo','-pix_fmt','rgb24','-']
 raw=subprocess.check_output(cmd)
 n=len(raw)//(w*h*3)
 if not n:raise ValueError('No input frames')
 return [Image.frombytes('RGB',size,raw[i*w*h*3:(i+1)*w*h*3]) for i in range(n)]
def sample(fs,p,requested_frames=None):
 # Source time is based on the requested output timeline, not on file length.
 # A short input plays at normal speed and holds its final frame; it isn't
 # silently stretched to fill the requested duration.
 span=(requested_frames if requested_frames is not None else len(fs))-1
 return fs[max(0,min(len(fs)-1,round(p*span)))]
def time_map(name,t):
 if name=='freeze-detail':return t if t<.28 else .28 if t<.84 else t-.56
 if name=='awkward-hold':return min(t,.48) if t<.83 else t-.35
 if name=='freeze-hold':
  return min(t,.36) if t<.70 else t-.34
 if name=='slow-motion':return t*.42
 if name=='speed-up':return min(1,t*1.8)
 if name=='speed-ramp':return (t*t*(3-2*t))
 if name=='reverse-replay':return 1-t
 return t
def run(id,out,src=None,dst=None,layer_paths=(),size=(1280,720),fps=24,duration=3,intensity=None,easing='smooth',seed=11,anchor=(.5,.5),label=False,region=None,options=None,observer=None):
 options=dict(options or {}); practical=id in pr.PRACTICAL
 e=IDS[id];I=e['intensity'] if intensity is None else intensity;w,h=size
 if not isinstance(fps,int) or not 12<=fps<=60:raise ValueError('fps must be an integer 12..60')
 if not math.isfinite(duration) or not .1<=duration<=15:raise ValueError('duration must be finite and between 0.1 and 15 seconds; use short segments')
 if any(not isinstance(v,int) for v in size) or min(size)<64 or max(size)>3840 or w%2 or h%2:raise ValueError('dimensions must be even integers between 64 and 3840')
 n=max(2,round(fps*duration))
 if not math.isfinite(I) or not 0<=I<=1:raise ValueError('intensity must be finite and 0..1')
 # Validate before opening the encoder. Never overwrite a source file.
 out_path=pathlib.Path(out).resolve()
 if out_path.suffix.lower()!='.mp4':raise ValueError('Output must have .mp4 extension')
 inputs=[x for x in [src,dst,*layer_paths,options.get('mask')] if isinstance(x,(str,os.PathLike))]
 for item in inputs:
  if pathlib.Path(item).resolve()==out_path or (out_path.exists() and pathlib.Path(item).exists() and os.path.samefile(out_path,item)):
   raise ValueError('Output must not overwrite a source, layer, or mask')
 def image_only(path):
  if not path:return True
  try:
   with Image.open(path) as im: return getattr(im,'n_frames',1)==1
  except Exception:return False
 estimate=w*h*3*(round(fps*duration*(1.8 if id=='speed-up' else 1))*(not image_only(src))+round(fps*duration)*(not image_only(dst)))
 if estimate>1_400_000_000:raise ValueError('Video frame buffer would exceed 1.4 GB; render shorter handles or lower dimensions/fps')
 if id in (PAIR_EFFECTS|pr.PAIR) and bool(src)!=bool(dst):raise ValueError('Paired effect needs --from AND --to')
 if dst and id not in (PAIR_EFFECTS|pr.PAIR):raise ValueError('--to only applies to paired effects')
 layer_mode=id.startswith('parallax-') or id=='rack-focus' or id in LAYER_EFFECTS or id in pr.LAYER
 if layer_mode and (src or layer_paths) and len(layer_paths)<2:raise ValueError('Supply aligned PNG layers with --layer')
 if src and layer_mode:raise ValueError('Use --layer rather than --from for layered effects')
 if not layer_mode and layer_paths:raise ValueError('--layer applies only to layered effects')
 permitted=set()
 if id in pr.PATH:permitted.add('path')
 if id in pr.TRACK:permitted.add('track')
 if id in pr.MASK:permitted.add('mask')
 if id=='horizon-level':permitted.add('angle')
 if id=='evidence-loupe':permitted.add('inset')
 if set(options)-permitted:raise ValueError('Unused path, track, mask, angle, or inset parameter for selected effect')
 if 'inset' in options and (len(options['inset'])!=2 or not all(math.isfinite(v) and .01<=v<=.60 for v in options['inset'])):raise ValueError('Inset top-left must fit normalized canvas; both coordinates .01..0.60')
 if region and id not in ({'ink-highlight','redaction-peel','tracked-privacy-blur'}|pr.REGION):raise ValueError('--region not supported for selected effect')
 if region and (len(region)!=4 or not all(math.isfinite(v) for v in region) or min(region)<0 or min(region[2:])<=0 or region[0]+region[2]>1.000001 or region[1]+region[3]>1.000001):raise ValueError('region must fit normalized image coordinates')
 if region and (round(region[2]*w)<2 or round(region[3]*h)<2):raise ValueError('Region must cover at least two pixels per dimension')
 if len(anchor)!=2 or not all(math.isfinite(v) and 0<=v<=1 for v in anchor):raise ValueError('anchor must be finite and within 0..1')
 a0,l0=demo(w,h,0);b0,l1=demo(w,h,1)
 custom=bool(src or dst or layer_paths or options)
 if practical:
  a0,b0,l0,fixture_anchor,fixture_region,fixture_opts=fixture(id,w,h)
  if not custom:anchor,region,options=fixture_anchor,fixture_region,fixture_opts
  else:
   if id in pr.PATH and not options.get('path'):raise ValueError('Supply --path-json with normalized path coordinates')
   if id in pr.TRACK and not options.get('track'):raise ValueError('Supply --track-json with time,x,y samples')
   if id in pr.MASK and not options.get('mask'):raise ValueError('Supply --mask with an aligned grayscale PNG')
   if id in pr.REGION|{'tracked-privacy-blur'} and not region:raise ValueError('Supply --region X Y W H')
   if id=='horizon-level' and 'angle' not in options:raise ValueError('Supply --angle in degrees')
   if id in pr.LAYER:
    if src or len(layer_paths)<2:raise ValueError('Supply 2+ --layer image paths, no --from')
   elif not src:raise ValueError('Supply --from for the selected effect')
   if id in pr.MASK:
    mask=Image.open(options['mask']).convert('L')
    if mask.size!=size:raise ValueError('Mask must exactly match rendered canvas dimensions')
    options['mask']=mask
  if id in pr.PATH:
   pts=options['path']
   if len(pts)<(3 if id=='polygon-highlight' else 2) or any(len(v)!=2 or not all(math.isfinite(x) and 0<=x<=1 for x in v) for v in pts):raise ValueError('Path must contain normalized x,y coordinates')
   if id=='measurement-span' and len(pts)!=2:raise ValueError('Measurement span needs exactly two endpoints')
   if sum(math.dist(a,b) for a,b in zip(pts,pts[1:]))==0:raise ValueError('Path cannot be zero length')
  if id in pr.TRACK:
   tr=options['track']
   if len(tr)<2 or any(len(v)!=3 or not all(math.isfinite(x) and 0<=x<=1 for x in v) for v in tr) or tr[0][0]!=0 or tr[-1][0]!=1 or any(a[0]>=b[0] for a,b in zip(tr,tr[1:])):raise ValueError('Track times must strictly increase from 0 to 1; normalized x,y coordinates')
  if id=='horizon-level' and (not math.isfinite(options['angle']) or abs(options['angle'])>15):raise ValueError('Angle must be finite within -15..15 degrees')

 if id in EDITORIAL or id=='smash-cut-irony':
  from editorial_demo import editorial_demo
  a0,b0,l0=editorial_demo(id,w,h)
 source_span=duration*1.8 if id=="speed-up" else duration
 af=frames(src,size,fps,source_span,id in {'archival-matte','side-by-side-fit'}) if src else None;bf=frames(dst,size,fps,duration,id=='side-by-side-fit') if dst else None
 ls=[Image.open(p).convert('RGBA') for p in layer_paths] if layer_paths else l0
 if id!='contact-sheet':
  if layer_paths and any(abs(l.width/l.height-w/h)>max(.002,1/max(l.height,h)) for l in ls):
   raise ValueError('Aligned layers must have the same aspect ratio as the output canvas; do not stretch source material')
  if layer_paths and len({l.size for l in ls})!=1:raise ValueError('Aligned layers must share source dimensions')
  ls=[l.resize(size,Image.Resampling.LANCZOS) if l.size!=size else l for l in ls]
 if layer_paths and id!='contact-sheet' and ls[0].getchannel('A').getextrema()!=(255,255):raise ValueError('First layer must be opaque')
 if layer_paths and id!='contact-sheet' and not any(l.getchannel('A').getextrema()[0]==0 for l in ls[1:]):raise ValueError('Supply transparent separated foreground layers')
 if practical and not custom and id in {'tracked-crop','tracked-marker','tracked-privacy-blur','action-trail','temporal-echo'}:af=[fixture(id,w,h,j/(n-1))[0] for j in range(n)]
 if not src and (id in TIMES or id=='match-action'):
  if id in ('freeze-detail','awkward-hold'):af=[editorial_demo(id,w,h,j/max(1,n-1))[0] for j in range(n)]
  else:af=[demo(w,h,0,j/max(1,n-1))[0] for j in range(n)]
 if not dst and id=='match-action':bf=[demo(w,h,1,j/max(1,n-1))[0] for j in range(n)]
 out=pathlib.Path(out);out.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp_name=tempfile.mkstemp(prefix='.'+out.stem+'-',suffix='.mp4',dir=out.parent);os.close(fd)
 tmp=pathlib.Path(tmp_name);ff=None
 try:
  ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
  for j in range(n):
   t=j/(n-1); a=sample(af,time_map(id,t) if id in TIMES else t,n) if af else a0;b=sample(bf,t,n) if bf else b0
   if src and id=="speed-up":a=af[min(len(af)-1,round(t*(round(fps*source_span)-1)))]
   if practical:
    history=[sample(af,max(0,t-offset),n) for offset in (.14,.08,.035)] if af and id=='temporal-echo' else []
    o=pr.practical_frame(id,a,b,t,I,easing,ls,anchor,region,options,history)
   else:o=frame(id,a,b,t,I,easing,ls,seed,anchor,n=j,region=region,inset=options.get('inset'))
   if observer is not None:observer(id,j,n,a,b,o)
   if label:
    d=ImageDraw.Draw(o); bar=max(22,h//14);d.rectangle((0,0,w,bar),fill='#182720')
    name=f'{e["id"].replace("-"," ").upper()}  /  {e["category"]}'
    try:
     size=max(10,min(h//22,bar-5))
     f=ImageFont.truetype('DejaVuSans.ttf',size)
     while size>6 and d.textlength(name,font=f)>w-16:
      size-=1;f=ImageFont.truetype('DejaVuSans.ttf',size)
    except:f=ImageFont.load_default()
    d.text((8,3),name,font=f,fill='#efeadb')
   ff.stdin.write(o.convert('RGB').tobytes())
  ff.stdin.close()
  if ff.wait():raise RuntimeError('FFmpeg failed')
  if tmp.stat().st_size<256:raise RuntimeError('Renderer produced an empty output')
  os.replace(tmp,out)
 except BaseException:
  if ff is not None and ff.poll() is None:
   if ff.stdin and not ff.stdin.closed:
    try:ff.stdin.close()
    except OSError:pass
   if ff.poll() is None:ff.kill()
   ff.wait()
  raise
 finally:
  if tmp.exists():tmp.unlink()
 return str(out)
def cli():
 p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
 q=sub.add_parser('list');q.add_argument('--category')
 q=sub.add_parser('info');q.add_argument('id',choices=IDS)
 q=sub.add_parser('render');q.add_argument('id',choices=IDS);q.add_argument('--from',dest='src');q.add_argument('--to',dest='dst');q.add_argument('--layer',action='append',default=[]);q.add_argument('--output',required=True);q.add_argument('--width',type=int,default=1280);q.add_argument('--height',type=int,default=720);q.add_argument('--fps',type=int,default=24);q.add_argument('--duration',type=float,default=3);q.add_argument('--intensity',type=float);q.add_argument('--easing',choices=['smooth','linear','smoother','in','out'],default='smooth');q.add_argument('--seed',type=int,default=11);q.add_argument('--anchor',nargs=2,type=float,default=[.5,.5]);q.add_argument('--label',action='store_true');q.add_argument('--region',nargs=4,type=float,metavar=('X','Y','W','H'))
 q.add_argument('--path-json');q.add_argument('--track-json');q.add_argument('--mask');q.add_argument('--angle',type=float);q.add_argument('--inset',nargs=2,type=float,metavar=('X','Y'))
 a=p.parse_args()
 if a.cmd=='list':print('\n'.join(f'{e["id"]:26} {e["category"]}' for e in CAT if not a.category or e['category']==a.category))
 elif a.cmd=='info':print(json.dumps(IDS[a.id],indent=2))
 else:
  options={}
  if a.path_json:options['path']=json.loads(pathlib.Path(a.path_json).read_text())
  if a.track_json:options['track']=json.loads(pathlib.Path(a.track_json).read_text())
  if a.mask:options['mask']=a.mask
  if a.angle is not None:options['angle']=a.angle
  if a.inset is not None:options['inset']=a.inset
  print(run(a.id,a.output,a.src,a.dst,a.layer,(a.width,a.height),a.fps,a.duration,a.intensity,a.easing,a.seed,a.anchor,a.label,a.region,options))
if __name__=='__main__':cli()
