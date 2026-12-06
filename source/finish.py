#!/usr/bin/env python3
"""After the carousels encode: refresh stills, verify the loops, make previews."""
import json, os, subprocess, glob, sys
HERE=os.path.dirname(os.path.abspath(__file__))
V=os.path.join(HERE,"video"); G=os.path.join(HERE,"cargraded")
F=os.path.join(HERE,"final"); S=os.path.join(HERE,"site3")
os.makedirs(S,exist_ok=True)
THEMES=("naruto","sasuke","itachi","kakashi")

print("1. still fallbacks taken from each carousel's first frame")
for t in THEMES:
    src=os.path.join(G,f"{t}-01.png")
    tmp=os.path.join(F,f"{t}-tmp.png")
    subprocess.run(["cp",src,tmp],check=True)
    subprocess.run(["sips","-z","1080","1920",tmp],capture_output=True)
    subprocess.run(["sips","-s","format","jpeg","-s","formatOptions","93",tmp,
                    "--out",os.path.join(F,f"{t}-1080.jpg")],capture_output=True)
    subprocess.run(["sips","-z","540","960",tmp],capture_output=True)
    subprocess.run(["sips","-s","format","jpeg","-s","formatOptions","86",tmp,
                    "--out",os.path.join(F,f"{t}-preview.jpg")],capture_output=True)
    os.remove(tmp)
    w=subprocess.run(["sips","-g","pixelWidth","-g","pixelHeight",
                      os.path.join(F,f"{t}-1080.jpg")],capture_output=True,text=True).stdout
    dims=[l.split(":")[1].strip() for l in w.splitlines() if "pixel" in l]
    print(f"   {t:8} still {'x'.join(dims)} "
          f"{os.path.getsize(os.path.join(F,f'{t}-1080.jpg')):,}B")

print("2. probe each encoded carousel")
ok=True
for t in THEMES:
    p=os.path.join(V,f"{t}-carousel-4k.mp4")
    r=subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height","-show_entries","format=duration,size",
        "-of","json",p],capture_output=True,text=True)
    if r.returncode:
        print(f"   {t}: UNREADABLE"); ok=False; continue
    j=json.loads(r.stdout); st=j["streams"][0]; fm=j["format"]
    dur=float(fm["duration"]); size=int(fm["size"])
    good=(st["width"],st["height"])==(3840,2160) and size<=12582912 and 1<=dur<=60
    print(f"   {t:8} {st['width']}x{st['height']} {dur:5.1f}s {size:>10,}B "
          f"({100*size/12582912:4.1f}% of 12 MiB) {'OK' if good else 'PROBLEM'}")
    ok = ok and good

print("3. loop seam: first frame vs last frame")
for t in THEMES:
    p=os.path.join(V,f"{t}-carousel-4k.mp4")
    a=os.path.join(V,f"{t}-f.png"); b=os.path.join(V,f"{t}-l.png")
    subprocess.run(["ffmpeg","-v","error","-y","-i",p,"-vf","select=eq(n\\,0)",
                    "-vframes","1","-s","320x180",a],capture_output=True)
    subprocess.run(["ffmpeg","-v","error","-y","-sseof","-0.04","-i",p,
                    "-vframes","1","-s","320x180",b],capture_output=True)
    r=subprocess.run(["ffmpeg","-v","error","-i",a,"-i",b,"-filter_complex",
                      "psnr","-f","null","-"],capture_output=True,text=True)
    line=[l for l in r.stderr.splitlines() if "PSNR" in l.upper()]
    print(f"   {t:8} {(line[0][:90] if line else 'no psnr output')}")
    for f in (a,b): os.path.exists(f) and os.remove(f)

print("4. preview clips for the page")
for t in THEMES:
    src=os.path.join(V,f"{t}-carousel-4k.mp4")
    out=os.path.join(S,f"{t}.mp4")
    subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-vf","scale=960:540",
        "-c:v","libx264","-preset","veryfast","-crf","31","-pix_fmt","yuv420p",
        "-movflags","+faststart","-an",out],capture_output=True)
    print(f"   {t:8} preview {os.path.getsize(out):,}B")
print("\nREADY" if ok else "\nFIX NEEDED")
