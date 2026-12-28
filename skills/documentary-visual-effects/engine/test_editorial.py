"""Local behavioral tests against synthetic, original fixtures; requires FFmpeg."""
import json, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from render import run, IDS, time_map
from effects import frame, TRANSITIONS, EDITORIAL, LAYER_EFFECTS
from editorial_demo import editorial_demo

def main():
 retired=set('cross-dissolve linear-light-dissolve dip-black dip-white difference-dissolve luma-dissolve soft-wipe vertical-wipe diagonal-wipe iris-reveal occlusion-wipe push-slide cross-zoom defocus-dissolve film-burn paper-edge film-strip'.split())
 assert not retired&IDS.keys()
 assert len(IDS)==92 and len(EDITORIAL|{'smash-cut-irony'})==15
 a=Image.new('RGB',(160,90),(21,91,130));b=Image.new('RGB',(160,90),(201,124,21))
 for id in TRANSITIONS:
  assert np.array_equal(frame(id,a,b,0),a),id
  assert np.array_equal(frame(id,a,b,1),b),id
 expected=np.asarray(a,dtype=float)/255+np.asarray(b,dtype=float)/255-2*(np.asarray(a,dtype=float)/255)*(np.asarray(b,dtype=float)/255)
 assert np.max(np.abs(np.asarray(frame('exclusion-dissolve',a,b,.5,1),dtype=float)/255-expected))<.004
 for id in ('freeze-detail','awkward-hold'):
  assert time_map(id,.5)==time_map(id,.75)
  assert abs(time_map(id,.99)-time_map(id,.95)-.04)<1e-8
 for id in EDITORIAL-{'awkward-hold','freeze-detail'}:
  a0,b0,layers=editorial_demo(id,320,180)
  f0=frame(id,a0,b0,0,.7,layers=layers)
  f1=frame(id,a0,b0,.9,.7,layers=layers)
  assert np.mean(np.abs(np.array(f0,dtype=float)-np.array(f1,dtype=float)))>.02,id
 with tempfile.TemporaryDirectory() as td:
  td=Path(td); a, b, layers=editorial_demo('evidence-card-stack',320,180)
  ap,bp=td/'a.png',td/'b.png';a.save(ap);b.save(bp)
  lp=[]
  for i,l in enumerate(layers):
   f=td/f'layer{i}.png';l.save(f);lp.append(f)
  vid=td/'source.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','testsrc2=size=320x180:rate=24','-t','2','-pix_fmt','yuv420p',str(vid)],check=True)
  for id in ('deadpan-punch','ink-highlight','evidence-loupe','registered-overlay','evidence-card-stack','freeze-detail'):
   kw={}
   if id in LAYER_EFFECTS:kw['layer_paths']=lp
   else:kw['src']=vid if id=='freeze-detail' else ap
   if id=='registered-overlay':kw['dst']=bp
   if id=='ink-highlight':kw['region']=(.2,.35,.5,.1)
   out=td/f'{id}.mp4';run(id,out,**kw,size=(320,180),fps=24,duration=1)
   p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames','-of','json',str(out)]))
   assert int(p['streams'][0]['nb_frames'])==24
   subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
  for id,kw in [('registered-overlay',{'src':ap}),('evidence-card-stack',{'src':ap}),('ink-highlight',{'src':ap,'region':(.8,.2,.5,.1)})]:
   try:run(id,td/'invalid.mp4',size=(320,180),duration=.2,**kw)
   except ValueError:pass
   else:raise AssertionError(id)
 print('PASS 92 IDs, removed IDs rejected, exact transition endpoints, exclusion math, freeze timing, editorial pixel motion, actual local input renders, invalid input guards')

if __name__=='__main__':main()
