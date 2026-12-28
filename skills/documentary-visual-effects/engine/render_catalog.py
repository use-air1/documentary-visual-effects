from render import *
from concurrent.futures import ProcessPoolExecutor
import pathlib, subprocess, json
P=pathlib.Path(__file__).resolve().parents[3]/'preview_clips'
P.mkdir(exist_ok=True)
def draw(e):
 out=P/(e['id']+'.mp4'); run(e['id'],out,size=(640,360),fps=24,duration=2.5,label=True); print('PASS',e['id'],flush=True);return out
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=3) as pool: files=list(pool.map(draw,CAT))
 listing=P/'concat.txt';listing.write_text(''.join(f"file '{str(p.resolve())}'\n" for p in files))
 montage=P.parent/'Documentary-Visual-92-Preview-v1.3.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(montage)],check=True)
 results=[]
 for j,(e,f) in enumerate(zip(CAT,files)):
  meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,r_frame_rate:format=duration','-of','json',str(f)]));assert int(meta['streams'][0]['nb_frames'])==60
  results.append({'id':e['id'],'start':j*2.5,'duration':float(meta['format']['duration']),'frames':60,'width':640,'height':360,'fps':24})
 (P.parent/'preview-report.json').write_text(json.dumps(results,indent=2))
 print('PASS',len(results),montage)
