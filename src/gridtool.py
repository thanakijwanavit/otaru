# -*- coding: utf-8 -*-
"""Overlay a labelled percentage grid on a topo crop so marker positions can be
read off accurately by eye, instead of guessed or badly auto-detected."""
from PIL import Image, ImageDraw
import sys

def grid(src, out, box=None, step=5, scale=2.0):
    im = Image.open(src).convert("RGB")
    if box:
        W,H = im.size
        im = im.crop((int(box[0]*W), int(box[1]*H), int(box[2]*W), int(box[3]*H)))
    im = im.resize((int(im.width*scale), int(im.height*scale)), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")
    w,h = im.size
    for p in range(0, 101, step):
        x = int(w*p/100); y = int(h*p/100)
        major = (p % 10 == 0)
        col = (255,0,255,190) if major else (0,255,255,110)
        d.line([(x,0),(x,h)], fill=col, width=2 if major else 1)
        d.line([(0,y),(w,y)], fill=col, width=2 if major else 1)
        if major:
            for yy in (4, h-20):
                d.rectangle([x+2,yy,x+30,yy+15], fill=(0,0,0,210))
                d.text((x+5,yy+2), f"{p}", fill=(255,255,0))
            for xx in (4, w-34):
                d.rectangle([xx,y+2,xx+30,y+17], fill=(0,0,0,210))
                d.text((xx+3,y+4), f"{p}", fill=(0,255,120))
    im.save(out)
    print(f"{out}  size={im.size}  crop={box}")

if __name__ == "__main__":
    a=sys.argv
    box=tuple(float(v) for v in a[3].split(",")) if len(a)>3 else None
    grid(a[1], a[2], box, step=int(a[4]) if len(a)>4 else 5,
         scale=float(a[5]) if len(a)>5 else 2.0)
