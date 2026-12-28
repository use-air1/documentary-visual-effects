from render import *
from practical import *
from PIL import Image
import tempfile,pathlib,subprocess
def test():
 with tempfile.TemporaryDirectory() as t:
  p=pathlib.Path(t);w,h=320,180
  a,b,ls,an,re,opt=fixture('tracked-marker',w,h)
  a.save(p/'a.png');b.save(p/'b.png')
  opt['mask'].save(p/'mask.png')
  (p/'path.json').write_text(json.dumps([[.2,.4],[.5,.5],[.8,.6]]))
  (p/'track.json').write_text(json.dumps([[0,.26,.5],[.5,.5,.46],[1,.77,.58]]))
  # Test real CLI path, no demo fallback.
  def cli(id,*args,ok=True):
   cmd=[sys.executable,str(ROOT/'render.py'),'render',id,'--width','320','--height','180','--fps','12','--duration','1','--from',str(p/'a.png'),'--output',str(p/(id+'.mp4')),*args]
   q=subprocess.run(cmd,capture_output=True,text=True)
   assert (q.returncode==0)==ok,(id,q.stderr)
   if ok:assert (p/(id+'.mp4')).stat().st_size>1000
  cli('route-trace','--path-json',str(p/'path.json'));cli('route-trace',ok=False)
  cli('tracked-marker','--track-json',str(p/'track.json'));cli('tracked-marker',ok=False)
  cli('mask-outline','--mask',str(p/'mask.png'));cli('mask-outline',ok=False)
  cli('tracked-privacy-blur','--track-json',str(p/'track.json'),'--region','0','0','.2','.4')
  cli('privacy-pixelate','--region','.2','.3','.4','.3')
  cli('side-by-side-fit','--to',str(p/'b.png'));cli('side-by-side-fit',ok=False)
  cli('horizon-level','--angle','-4');cli('horizon-level','--angle','30',ok=False)
  assert pos_at([[0,.1,.3],[1,.9,.7]],.5)==(.5,.5)
  assert partial([(0,0),(2,0),(2,2)],.5)[-1]==(2,0)
  print('PASS custom inputs, missing input guards, interpolation')
if __name__=='__main__':test()
