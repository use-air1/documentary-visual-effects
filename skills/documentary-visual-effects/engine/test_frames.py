"""Every preset on actual generated moving video / supplied layers at two aspect ratios.
This is a reproducible mechanical QA fixture, not evidence or aesthetic guarantee.
Run: python test_frames.py --report path.json --workers 3
"""
import argparse, tempfile, pathlib, subprocess, json, math, os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from render import run, IDS, CAT, sample, time_map
from effects import TRANSITIONS, LAYER_EFFECTS, PAIR_EFFECTS
import practical as pr

FPS=24; DURATION=2; N=48; ASPECTS=((320,180),(180,320))
EXPECTED_JUMPS=set(TRANSITIONS)|{'comparison-flicker','deadpan-punch'}
LAYER_IDS=LAYER_EFFECTS|pr.LAYER|{'rack-focus'}|{x for x in IDS if x.startswith('parallax-')}
def source(w,h,t,kind=0):
 # Real encoded moving fixture. Fully opaque positive-valued edges so crop gaps are observable.
 canvas=Image.new('RGB',(w,h),(113,139,125) if kind==0 else (163,134,101))
 d=ImageDraw.Draw(canvas)
 for x in range(9,w,24):d.line((x,0,x,h),fill=(138,158,141) if kind==0 else (184,155,113),width=1)
 for y in range(9,h,24):d.line((0,y,w,y),fill=(129,150,135) if kind==0 else (175,148,111),width=1)
 # Feature follows an explicitly known trajectory.
 x=(.245+.51*t)*w;y=(.52+.10*math.sin(math.pi*t))*h
 rw=max(6,round(w*.072));rh=max(6,round(h*.086))
 d.rounded_rectangle((round(x-rw),round(y-rh),round(x+rw),round(y+rh)),radius=4,fill=(209,180,123) if kind==0 else (70,115,135),outline=(50,75,60),width=2)
 d.ellipse((round(w*.64),round(h*.13),round(w*.78),round(h*.25)),fill=(92,116,97) if kind==0 else (196,176,134))
 d.rectangle((0,0,w-1,h-1),outline=(191,172,135),width=2)
 return canvas
def video(path,w,h,source_fps,kind,seconds=3):
 total=round(source_fps*seconds)
 cmd=['ffmpeg','-v','error','-y','-threads','1','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(source_fps),'-i','-','-an','-c:v','libx264','-threads','1','-preset','ultrafast','-crf','15','-pix_fmt','yuv420p',str(path)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for j in range(total):proc.stdin.write(source(w,h,min(j/(source_fps*DURATION-1),1),kind).tobytes())
 proc.stdin.close();assert proc.wait()==0
def fixtures(root,w,h):
 case=root/f'{w}x{h}';case.mkdir()
 av=case/'a-15fps.mp4';bv=case/'b-30fps.mp4';video(av,w,h,15,0);video(bv,w,h,30,1)
 bg=source(w,h,.0).convert('RGBA');bg.save(case/'back.png')
 # transparent foreground and intermediary, independently authored and canvas-aligned.
 for i in (1,2):
  layer=Image.new('RGBA',(w,h));d=ImageDraw.Draw(layer)
  d.ellipse((round(w*(.25+.13*i)),round(h*.28),round(w*(.43+.13*i)),round(h*.56)),fill=(80+i*20,105+i*18,80,255))
  layer.save(case/f'layer-{i}.png')
 m=Image.new('L',(w,h));d=ImageDraw.Draw(m);d.ellipse((round(w*.19),round(h*.35),round(w*.80),round(h*.72)),fill=255)
 m=m.filter(ImageFilter.GaussianBlur(1));m.save(case/'mask.png')
 return case
def run_case(task):
 id,w,h,directory=task;case=pathlib.Path(directory);opts={};kw={}
 if id in LAYER_IDS:kw['layer_paths']=[case/'back.png',case/'layer-1.png',case/'layer-2.png']
 else:kw['src']=case/'a-15fps.mp4'
 if id in (PAIR_EFFECTS|pr.PAIR):kw['dst']=case/'b-30fps.mp4'
 if id in pr.PATH:
  if id=='measurement-span':opts['path']=[[.23,.34],[.78,.67]]
  elif id=='polygon-highlight':opts['path']=[[.19,.29],[.75,.29],[.79,.67],[.21,.73]]
  else:opts['path']=[[.245,.52],[.5,.62],[.755,.52]]
 if id in pr.TRACK:opts['track']=[[0,.245,.52],[.5,.5,.62],[1,.755,.52]]
 if id in pr.MASK:opts['mask']=str(case/'mask.png')
 if id in pr.REGION|{'ink-highlight','redaction-peel','tracked-privacy-blur'}:kw['region']=(.19,.30,.61,.30)
 if id=='horizon-level':opts['angle']=-8
 kw['options']=opts
 last=None;observed=0;jumps=[];edge_faults=[];endpoint_ok=True
 def observer(id,j,n,a,b,o):
  nonlocal last,observed,endpoint_ok
  x=np.array(o.convert('RGB'),dtype=np.int16)
  assert x.shape==(h,w,3),(id,j,x.shape)
  assert np.isfinite(x).all()
  # black letterbox bars intentionally allowed; other pure black pixels at corners
  # on positive-edge fixtures indicate an uncovered rotation/crop or compositing gap.
  if id!='letterbox':
   edge=np.concatenate((x[0],x[-1],x[:,0],x[:,-1]))
   if np.any(np.max(edge,axis=1)<4):edge_faults.append(j)
  if last is not None:jumps.append(float(np.mean(abs(x-last))))
  if id in TRANSITIONS and (j==0 or j==n-1):
   endpoint_ok &= np.array_equal(x,np.asarray(a if j==0 else b))
  last=x;observed+=1
 out=case/(id+'.mp4')
 try:
  run(id,out,size=(w,h),fps=FPS,duration=DURATION,observer=observer,**kw)
  assert observed==N,(id,observed)
  assert endpoint_ok,(id,'nonmatching transition endpoint')
  assert not edge_faults,(id,'unexpected black edges',edge_faults[:10])
  maxjump=max(jumps,default=0)
  assert id in EXPECTED_JUMPS or maxjump<64,(id,'unexpected extreme frame delta',maxjump)
  raw=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(out),'-an','-threads','1','-f','rawvideo','-pix_fmt','rgb24','-'])
  assert len(raw)==N*w*h*3,(id,'decode count mismatch',len(raw))
  # Decode succeeded for every frame; probe fps/raster.
  meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,r_frame_rate','-of','json',str(out)]))['streams'][0]
  assert (meta['width'],meta['height'],meta['r_frame_rate'],int(meta['nb_frames']))==(w,h,'24/1',N)
  return {'id':id,'size':[w,h],'fps':FPS,'frames':N,'raw_endpoints':endpoint_ok if id in TRANSITIONS else None,'max_adjacent_mean_abs_rgb':round(maxjump,3),'unexpected_black_edge_frames':len(edge_faults),'status':'pass'}
 except Exception as exc:
  return {'id':id,'size':[w,h],'status':'fail','error':str(exc)}
 finally:
  if out.exists():out.unlink()
def boundary_checks(root):
 p=root/'source.png';source(320,180,0).save(p);before=p.read_bytes()
 # Ensure output cannot clobber originals and invalid settings fail cleanly.
 for kw in ({'out':p,'src':p},{'out':root/'bad.mp4','size':(321,180)},{'out':root/'bad.mp4','fps':0},{'out':root/'bad.mp4','duration':float('nan')},{'out':root/'bad.mp4','src':p,'options':{'angle':3}},{'out':root/'bad.mp4','src':p,'layer_paths':[p,p]}):
  try:run('slow-push',**kw)
  except ValueError:pass
  else:raise AssertionError('invalid parameter accepted')
 assert p.read_bytes()==before
 # Abort mid-render: prior output must survive, temporary MP4 must be removed.
 atomic=root/'atomic.mp4';atomic.write_bytes(b'old verified output')
 def fail(*args):raise RuntimeError('intentional observer rejection')
 try:run('slow-push',atomic,src=p,size=(320,180),duration=.5,observer=fail)
 except RuntimeError:pass
 else:raise AssertionError('test did not abort')
 assert atomic.read_bytes()==b'old verified output'
 assert not list(root.glob('.atomic-*.mp4'))
 # Explicit loupe inset render exercises the actual configurable placement.
 run('evidence-loupe',root/'inset.mp4',src=p,size=(320,180),duration=.5,options={'inset':(.05,.50)})
 # Short source no hidden temporal stretching; freeze returns to normal rate.
 assert sample(list(range(5)),.2,11)==2
 assert sample(list(range(5)),.9,11)==4
 for id in ('freeze-hold','freeze-detail','awkward-hold'):
  assert abs(time_map(id,.98)-time_map(id,.94)-.04)<1e-8
 # Check actual video decode when source is less than requested duration.
 short=root/'short.mp4';video(short,320,180,24,0,seconds=.5)
 colors=[]
 def observe(id,j,n,a,b,o):colors.append(np.asarray(a).copy())
 run('contrast',root/'short-hold.mp4',src=short,size=(320,180),fps=24,duration=2,observer=observe)
 assert len(colors)==48 and not np.array_equal(colors[0],colors[5])
 assert all(np.array_equal(colors[16],x) for x in colors[17:])
def main():
 p=argparse.ArgumentParser();p.add_argument('--report',required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
 with tempfile.TemporaryDirectory(prefix='docfx-frameqa-') as t:
  root=pathlib.Path(t);boundary_checks(root)
  cases=[fixtures(root,*size) for size in ASPECTS]
  tasks=[(id,*size,str(case)) for size,case in zip(ASPECTS,cases) for id in IDS]
  results=[]
  with ProcessPoolExecutor(max_workers=a.workers) as pool:
   for result in pool.map(run_case,tasks):
    results.append(result);print(result['status'].upper(),result['id'],result['size'],result.get('error',''),flush=True)
 report={'preset_count':len(IDS),'aspects':[list(x) for x in ASPECTS],'fps':FPS,'frames_per_render':N,'tests':len(results),'pass':sum(x['status']=='pass' for x in results),'fail':sum(x['status']=='fail' for x in results),'decoded_frames':N*sum(x['status']=='pass' for x in results),'boundary_checks':'source overwrite, invalid settings, short-source hold, freeze resume, atomic rejection, configurable inset passed','results':results}
 pathlib.Path(a.report).write_text(json.dumps(report,indent=2))
 print(json.dumps({k:v for k,v in report.items() if k!='results'}),flush=True)
 if report['fail']:raise SystemExit(1)
if __name__=='__main__':main()
