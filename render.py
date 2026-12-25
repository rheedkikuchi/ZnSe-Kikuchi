"""Reproduce S1 (3 h, full rotation) and S2 (1 h, tracked scan) from frozen coordinates.
Usage: python render.py               # both movies
       python render.py --check       # input and angular correspondence checks only
SPDX-License-Identifier: MIT
"""
import csv, sys, math
from pathlib import Path
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont
from matplotlib import get_data_path
import imageio_ffmpeg as ff

ROOT=Path(__file__).resolve().parent
FPS=15
FILES={3:'S1-ZnSe-360.mp4',1:'S2-ZnSe-tracks.mp4'}
YELLOW='#ffcf50'
CYAN='#38f6f9'
BG='#0b1f2c'
PALE='#bbd1dd'
def load():
    data={}
    for h,n,span in ((1,1083,358.7903),(3,1087,360.0921)):
        with np.load(ROOT/f'frames_{h}h.npz',allow_pickle=False) as f:
            a=f['angle']
            t=np.unwrap(a,period=360.)-a[0]
            x=np.clip(f['intensity'],0.,1.)
            assert x.shape==(n,56,96) and np.isfinite(x).all() and len(a)==n
            assert (np.diff(f['source_frame'])==4).all() and (np.diff(t)>0).all()
            assert abs(t[-1]-span)<1e-6
            data[h]=dict(angle=a,angle_from_start=t,x=x,lines=[[] for _ in a])
    distance=np.abs((data[3]['angle'][None,:]-data[1]['angle'][:,None]+180)%360-180)
    target=distance.argmin(1)
    assert (distance.min(1)<=.21).all() and len(set(target))==1083
    data[1]['source']=np.arange(1083)
    data[3]['source']=np.full(1087,-1,dtype=int)
    data[3]['source'][target]=np.arange(1083)
    assert list(np.where(data[3]['source']<0)[0])==[0,3,4,5]
    with (ROOT/'tracks.csv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        i,j=int(r['frame_1h']),int(r['frame_3h'])
        assert target[i]==j
        for h,k in ((1,i),(3,j)):
            data[h]['lines'][k].append((r['track'],r['pool'],int(r['anchor']),
                                       [float(r[s]) for s in ('x0','y0','x1','y1')]))
    for pool,expected in [('initial',(25,728,152)),('added',(35,1019,249))]:
        g=[r for r in rows if r['pool']==pool]
        assert (len(set(r['track'] for r in g)),len(g),sum(int(r['anchor']) for r in g))==expected
    for d in data.values():
        counts=np.array(list(map(len,d['lines'])))
        assert (len(rows),counts.sum(),(counts>0).sum(),counts.max())==(1747,1747,878,6)
    return data

def residual(v):
    z=.25*v+.75*cv2.morphologyEx(v,cv2.MORPH_OPEN,np.ones((1,5),'uint8'))
    return z-cv2.GaussianBlur(z,(0,0),4.0)

def grayscale(v,low,high):
    return np.rint(255*np.clip((v-low)/(high-low),0.,1.)).astype('uint8')

def segment(draw,p,q,color,dashed):
    a,b=np.array(p),np.array(q)
    length=np.linalg.norm(b-a)
    u=(b-a)/max(length,.001)
    for t in (np.arange(0,length,20) if dashed else [0]):
        e=min(t+12,length) if dashed else length
        xy=[tuple(a+u*t),tuple(a+u*e)]
        draw.line(xy,fill='#0c1e30',width=5)
        draw.line(xy,fill=color,width=3)

def panels(d,i):
    v=d['x'][i]
    raw=grayscale(v,.05887074,1.)
    res=grayscale(residual(v),-.047,.062)
    a,b=[Image.fromarray(q).resize((480,280),Image.Resampling.BILINEAR).convert('RGB') for q in (raw,res)]
    c=b.copy()
    painter=ImageDraw.Draw(c)
    for _,pool,_,xy in d['lines'][i]:
        p=np.array(xy)*5+2
        first=pool=='initial'
        segment(painter,p[:2],p[2:],YELLOW if first else CYAN,first)
    return a,b,c

def font(size,bold=False):
    name='DejaVuSans'+('-Bold' if bold else '')+'.ttf'
    return ImageFont.truetype(str(Path(get_data_path())/'fonts/ttf'/name),size)
big=font(27,True)
regular=font(21)
small=font(17)
label=font(18,True)
def template(d,h):
    canvas=Image.new('RGB',(1536,592),BG)
    t=ImageDraw.Draw(canvas)
    s='S1    /    ZnSe    •    3 h     |     Full turn' if h==3 else 'S2    /    ZnSe    •    1 h     |     Source scan'
    t.text((32,21),s,font=big,fill='white')
    t.text((32,82),'A    Input',font=label,fill=PALE)
    t.text((528,82),'B    Background removed',font=label,fill=PALE)
    t.text((1024,82),'C    '+('1 h coordinates at matched azimuth' if h==3 else 'Retained segments only'),font=label,fill=PALE)
    segment(t,(32,428),(94,428),YELLOW,True)
    segment(t,(292,428),(352,428),CYAN,False)
    t.text((108,416),'Initial set',font=regular,fill=YELLOW)
    t.text((366,416),'Additional set',font=regular,fill=CYAN)
    for k,n in enumerate(map(len,d['lines'])):
        left=32+int(1472*k/len(d['lines']))
        right=32+int(1472*(k+1)/len(d['lines']))-1
        t.rectangle((left,509-6*n,right,510),fill='#4d97a7' if n else '#5e717a')
    t.text((32,522),'Retained segments per frame   /   0 to 6     •     Some visible Kikuchi lines are not tracked.',fill=PALE,font=small)
    t.text((1504,522),'P110521A     /     96 × 56 px     /     15 fps',anchor='ra',fill=PALE,font=small)
    t.text((32,554),'Images: B. Turowski & P. Wojnar     •     doi:10.5281/zenodo.25519803     •     CC BY 4.0     /     Rescaled, filtered and annotated.',font=small,fill='#9bb7c6')
    return canvas

def render(d,h,i,base):
    canvas=base.copy()
    t=ImageDraw.Draw(canvas)
    for left,panel in zip([32,528,1024],panels(d,i)):
        canvas.paste(panel,(left,114))
    n=len(d['lines'][i])
    j=d['source'][i]
    msg=f"Frame {i:04d}      |      Azimuth {d['angle'][i]:6.2f}°      |      From start {d['angle_from_start'][i]:6.2f}°"
    t.text((1504,26),msg,font=regular,fill='white',anchor='ra')
    note=('1 h frame '+str(j)+'     /     ' if h==3 else '')+(str(n)+' retained' if n else 'No retained segment')
    if j<0: note='No paired 1 h frame'
    t.text((1504,416),note,font=regular,fill='white',anchor='ra')
    px=32+round(1471*i/(len(d['angle'])-1))
    t.line((px,464,px,515),fill='white',width=3)
    return canvas

def save(d,h):
    canvas=template(d,h)
    out=ff.write_frames(str(ROOT/FILES[h]),canvas.size,fps=FPS,codec='libx264',quality=None,
        output_params=['-crf','19','-preset','fast','-threads','5','-g','15','-movflags','+faststart'])
    out.send(None)
    try:
        for i in range(len(d['angle'])):
            out.send(render(d,h,i,canvas).tobytes())
    finally:
        out.close()
    print(FILES[h],(ROOT/FILES[h]).stat().st_size)

if __name__=='__main__':
    data=load()
    for h in (3,1):
        d=data[h]
        print(h,len(d['angle']),d['angle_from_start'][-1])
        if '--check' not in sys.argv: save(d,h)
