import json,subprocess,sys,time,urllib.request,socket,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent; D=P/'video_private';D.mkdir(exist_ok=False)
r={'browser_rendered':False,'benchmark_readback':False,'learning_readback':False,'server_stopped':False,'video_verified':False}
proc=None
try:
 with socket.socket() as s:
  s.settimeout(.5)
  if s.connect_ex(('127.0.0.1',18783))==0:raise RuntimeError('Port occupied')
 with (D/'server.log').open('wb') as log:
  proc=subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port','18783'],cwd=P,stdout=log,stderr=log)
  for _ in range(30):
   if proc.poll() is not None:raise RuntimeError('Server exited')
   try:
    with urllib.request.urlopen('http://127.0.0.1:18783/health',timeout=2) as x:
     if json.load(x)['status']=='ready':break
   except Exception:time.sleep(.4)
  else:raise RuntimeError('Server not ready')
  with sync_playwright() as w:
   browser=w.chromium.launch(channel='msedge',headless=True)
   try:
    ctx=browser.new_context(viewport={'width':1280,'height':800},record_video_dir=str(D),record_video_size={'width':1280,'height':800})
    page=ctx.new_page()
    video=page.video
    # A new isolated browser, reading actual persisted run data. No replay or edits to results.
    page.goto('http://127.0.0.1:18783/',wait_until='networkidle',timeout=15000)
    page.wait_for_function("document.querySelector('#metrics').textContent.includes('35/36') && document.querySelector('#learning_status').textContent.includes('VERIFIED')")
    assert page.locator('#rows tr').count()==36
    assert '5' in page.locator('#learning_cards').inner_text()
    r.update(browser_rendered=True,benchmark_readback=True,learning_readback=True,rows=36)
    page.evaluate("""() => {const x=document.createElement('div');x.id='demo-caption';x.style='position:fixed;left:24px;right:24px;bottom:14px;background:#101820ee;border:1px solid #6de6b7;padding:12px;border-radius:8px;color:#fff;z-index:9999;font:18px system-ui;';document.body.append(x)}""")
    scenes=[
      ("window.scrollTo(0,0)","Recorded walkthrough of an executed laboratory run. 35 of 36 synthetic tickets correct; no false accepts.",5),
      ("window.scrollTo(0,230)","Separate Meko retrieval, baseline, solver and auditor sessions. Actual input tokens and wall times are shown.",5),
      ("document.querySelector('#learning_section').scrollIntoView({block:'start'})","A new synthetic outcome was written by the auditor and retrieved by the diagnostic identity. Six versus five local simulator steps; Cloud latency excluded from that step count.",6),
      ("document.querySelector('#trace_section').scrollIntoView({block:'start'})","Decision trace: proposal, audit, final recommendation and verified source. No real ISP actions.",5)]
    for j,(scroll,caption,seconds) in enumerate(scenes):
     page.evaluate(scroll);page.evaluate("(v)=>document.querySelector('#demo-caption').textContent=v",caption)
     page.wait_for_timeout(300);page.screenshot(path=str(D/f'scene{j}.png'))
     page.wait_for_timeout(seconds*1000)
    ctx.close();src=Path(video.path())
   finally:browser.close()
  out=P/'DEMO_V23.mp4'
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(src),'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True,timeout=60)
  info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size','-of','json',str(out)],text=True))
  seconds=float(info['format']['duration']);assert 0<seconds<300
  r.update(video_verified=True,video_seconds=seconds,video_bytes=out.stat().st_size,video_scope='Actual browser recording of persisted verified results; not a fresh live run.')
except Exception as e:r['error']=type(e).__name__+': '+str(e)[:400]
finally:
 if proc:
  proc.terminate()
  try:proc.wait(timeout=8)
  except subprocess.TimeoutExpired:proc.kill();proc.wait()
  r['server_stopped']=proc.poll() is not None
 (P/'browser_demo_receipt.json').write_text(json.dumps(r,indent=2),encoding='utf8')
 print(json.dumps(r),flush=True)
