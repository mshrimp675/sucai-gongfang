"""Render website screenshots of the app UI with mock data (headless Edge).

    python packaging/make_shots.py [en|zh]
Writes docs/assets/shot-home.webp, shot-files.webp, shot-progress.webp.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
EDGE = next(p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p))

EN = LANG == "en"
JOBS = [
    {"id": "a", "kind": "download", "title": "Golden Hour  Short Film (4K)" if EN else "Golden Hour 短片（4K）", "status": "running", "progress": 62,
     "detail": "downloading video 62%, 18.4 MB/s" if EN else "下载画面 62%，18.4 MB/s", "output": None},
    {"id": "b", "kind": "compress", "title": "final_cut_v3.mp4  (1.8 GB → 15.1 MB)", "status": "done", "progress": 100, "detail": "Done" if EN else "完成", "output": "x"},
    {"id": "c", "kind": "convert", "title": "interview_camA.mxf", "status": "queued", "progress": 0, "detail": "", "output": None},
]
FILES = [
    {"path": "C:\\f\\interview_camA.mxf", "name": "interview_camA.mxf", "kind": "video", "size": 3.2e9, "duration": 754, "width": 3840, "height": 2160},
    {"path": "C:\\f\\broll_market.mov", "name": "broll_market.mov", "kind": "video", "size": 8.1e8, "duration": 96, "width": 1920, "height": 1080},
]
CARD = ({"id": "t", "kind": "pro", "tag": "Support", "title": "Footage Workshop is free for everyone",
         "text": "If it saved you time, a small tip keeps it updated.", "cta": "Leave a tip"} if EN else
        {"id": "t", "kind": "pro", "tag": "支持一下", "title": "素材工坊对所有人免费",
         "text": "帮你省了时间的话，打赏一杯咖啡，让它继续更新。", "cta": "打赏"})

MOCK = """<style>*{animation:none!important;transition:none!important}</style><script>
const MS=%(settings)s, JOBS=%(jobs)s, FILES=%(files)s, CARD=%(card)s, VIEW=location.hash.slice(1)||'home';
window.pywebview={api:{get_settings:async()=>MS,set_setting:async(k,v)=>MS,license_status:async()=>({supporter:false,perks:[],on_sale:true}),
  cards:async()=>[CARD],list_jobs:async()=>VIEW==='home'?[]:JOBS,about:async()=>({version:'1.2.0',yt_dlp:'',updater:{},app_update:{}}),clear_finished:async()=>true}};
addEventListener('load',()=>setTimeout(async()=>{
  window.dispatchEvent(new Event('pywebviewready'));
  await new Promise(r=>setTimeout(r,300));
  if(VIEW==='files'){ files=FILES; fileKind='video'; go('file'); renderFiles(); document.querySelector('#actions [data-v=compress]').click(); }
  if(VIEW==='progress'){ watch=['a','b','c']; showProgress('download'); }
},50));
</script>"""


def main():
    work = os.path.join(tempfile.mkdtemp(), "ui")
    shutil.copytree(os.path.join(ROOT, "ui"), work)
    html = open(os.path.join(ROOT, "ui", "index.html"), encoding="utf-8").read()
    mock = MOCK % {"settings": json.dumps({"lang": LANG, "download_dir": "", "convert_dir": "", "convert_mode": "beside"}),
                   "jobs": json.dumps(JOBS, ensure_ascii=False), "files": json.dumps(FILES), "card": json.dumps(CARD, ensure_ascii=False)}
    html = html.replace("</body>", mock + "</body>")
    page = os.path.join(work, "index.html")
    open(page, "w", encoding="utf-8").write(html)
    out = os.path.join(ROOT, "docs", "assets")
    for view, name in (("home", "shot-home"), ("files", "shot-files"), ("progress", "shot-progress")):
        png = os.path.join(work, view + ".png")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--user-data-dir={os.path.join(work, 'prof')}", "--virtual-time-budget=4000",
                        "--window-size=1280,853", f"--screenshot={png}", "file:///" + page.replace("\\", "/") + "#" + view],
                       check=True, capture_output=True, timeout=60)
        Image.open(png).convert("RGB").save(os.path.join(out, name + ".webp"), "WEBP", quality=86, method=6)
        print("wrote", name)
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
