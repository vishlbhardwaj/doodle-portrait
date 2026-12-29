"""Portrait photo -> animated crayon doodle.
  doodle.py measure PHOTO -o WORK [--name "Asha"] [--face N]   photo -> WORK/portrait.json, measured.png
  doodle.py start PHOTO -o WORK --eyes X,Y X,Y --chin X,Y      same, by hand, when the face finder cannot be installed
  doodle.py look WORK/portrait.json                            -> WORK/look.png: photo beside drawing, half and half, outline over photo
  doodle.py story WORK/portrait.json                           -> WORK/story.png: 12 moments of the loop
  doodle.py hair WORK/portrait.json KIND                      -> swap in a ready-made hairstyle (no KIND lists them)
  doodle.py skin WORK/portrait.json #B97A52                    -> change the skin and every colour that follows from it
  doodle.py render WORK/portrait.json [more.json ...] -o OUT.mp4 [--gif] [--size 1440] [--loops 4] [--engine auto|python|blender] [--blend]
"""
import argparse, glob, json, math, os, shutil, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import numpy as np, cv2
import draw, raster
def read(p,check=True):
    if not os.path.exists(p): raise SystemExit(f'No such file: {p}')
    try: J=json.load(open(p))
    except ValueError as e: raise SystemExit(f'{p} is not valid JSON: {e}')
    return draw.validate(J,p) if check else J
def picture(Js,t,f,size): B,units=draw.sheet(Js,t,f); return raster.paint(B,{},size,units,draw.SCALE,dy=6)
def one(a): Js,f,size,path=a; cv2.imwrite(path,picture(Js,f/draw.N,f,size)[...,::-1]); return path
def close(J,t,size=924):
    """drawing at the scale and place of aligned.png, for comparing"""
    J=dict(J,name=''); hs,ft,lf=draw.HS,draw.FOOT,draw.LIFT; u=264; B,_=draw.sheet([J],t,0,False); B=[([((x+2-102)/hs+102,(y+lf-ft)/hs+ft) for x,y in b[0]],b[1],[r/hs for r in b[2]],*b[3:]) for b in B]
    B=[([(x-102+100,y-83.5-5.5+100-.0+5.5) for x,y in b[0]],*b[1:]) for b in B]; return raster.paint(B,{},size,u,1.)
def look(p):
    J=read(p); W=os.path.dirname(os.path.abspath(p)); al=cv2.imread(f'{W}/aligned.png')
    if al is None: raise SystemExit(f'look needs aligned.png beside {p}; measure writes it. Keep variants in the same folder.')
    D=close(J,0); al=al[...,::-1]; h=al.shape[0]; s=924/al.shape[1]; al=cv2.resize(al,(924,round(h*s)),interpolation=cv2.INTER_AREA); h=al.shape[0]; o=(D.shape[0]-h)//2; D=D[o:o+h]
    half=al.copy(); half[:,462:]=D[:,462:]; g=cv2.cvtColor(D,cv2.COLOR_RGB2GRAY); e=cv2.dilate(cv2.Canny(cv2.GaussianBlur(g,(0,0),1.6),40,110),np.ones((2,2)))>0; over=(al*.55+110).astype(np.uint8); over[e]=(220,0,60)
    fin=cv2.resize(picture([J],0,0,1440)[240:1200,240:1200],(924,h),interpolation=cv2.INTER_AREA); I0=cv2.imread(J.get('photo','')) if J.get('photo') else None; whole=np.full((h,924,3),255,np.uint8)
    if I0 is not None: r=min(h/I0.shape[0],924/I0.shape[1]); q=cv2.resize(I0[...,::-1],None,fx=r,fy=r,interpolation=cv2.INTER_AREA)[:h,:924]; whole[:q.shape[0],(924-q.shape[1])//2:(924-q.shape[1])//2+q.shape[1]]=q
    I=np.vstack([np.hstack([al,D,fin]),np.hstack([half,over,whole])]); cv2.imwrite(f'{W}/look.png',cv2.resize(I,(2000,round(2000*I.shape[0]/I.shape[1])),interpolation=cv2.INTER_AREA)[...,::-1]); print('LOOK',f'{W}/look.png')
def hair(p,kind):
    """put a ready-made hairstyle on this head, keeping its colours"""
    H=json.load(open(f'{HERE}/../assets/hair.json'))
    if kind not in H: raise SystemExit('Hair templates: '+' '.join(H))
    import measure
    J=read(p); J['face']=measure.dome(J['face'],50)   # a full forehead under the new hairline
    J['hair']=H[kind]['hair']; J['ears']['show']=H[kind]['ears']; json.dump(J,open(p,'w'),indent=1); print('HAIR',kind); look(p)
def skin(p,colour):
    """set the skin and move the colours that depend on it"""
    import measure
    J=read(p,False); old=measure.lab(measure.unhex(J['colors']['skin']))[0]; new=measure.lab(measure.unhex(colour))[0]; J['colors'].update(measure.around(measure.unhex(colour)))
    for q in ('lip','mouth'): c=measure.lab(measure.unhex(J['colors'][q])); c[0]=max(18,c[0]+(new-old)*.7); J['colors'][q]=measure.hexof(measure.unlab(c))
    json.dump(J,open(p,'w'),indent=1); look(p)
def story(p):
    J=read(p); W=os.path.dirname(os.path.abspath(p))
    with ProcessPoolExecutor(min(6,os.cpu_count() or 2)) as X: F=list(X.map(picture,*zip(*[([J],i/12,i*4,900) for i in range(12)])))
    F=[f[150:750,150:750] for f in F]; I=np.vstack([np.hstack(F[r:r+4]) for r in (0,4,8)]); I=cv2.resize(I,(1600,1200),interpolation=cv2.INTER_AREA)
    for i in range(12): cv2.putText(I,f'{i/3:.1f}s',(12+400*(i%4),30+400*(i//4)),0,.7,(150,150,150),2)
    cv2.imwrite(f'{W}/story.png',I[...,::-1]); print('STORY',f'{W}/story.png')
def start(a):
    """no face finder: place the photo on the box from three points and begin from an average face"""
    from PIL import Image, ImageOps
    img=np.array(ImageOps.exif_transpose(Image.open(a.photo)).convert('RGB')); e1,e2,ch=[np.array([float(v) for v in q.split(',')]) for q in (*a.eyes,a.chin)]
    if e1[0]>e2[0]: e1,e2=e2,e1
    m=(e1+e2)/2; u=(e2-e1)/np.linalg.norm(e2-e1); v=np.array([-u[1],u[0]]); k=78/float((ch-m)@v); X0,Y0,PX=-30,-45,5; R=np.array([u,v])*k; o=np.array([102,107])-R@m-[X0,Y0]; al=cv2.warpAffine(img,np.float32(np.c_[R,o]*PX),(1320,1285),flags=cv2.INTER_AREA,borderValue=(255,255,255)); g=float(np.linalg.norm(e2-e1)*k/2)
    os.makedirs(a.out,exist_ok=True); cv2.imwrite(f'{a.out}/aligned.png',al[...,::-1]); J=read(f'{HERE}/../assets/average.json'); J.update(name=a.name,photo=os.path.abspath(a.photo)); J['eyes']['l']['x'],J['eyes']['r']['x']=round(102-g,1),round(102+g,1)
    json.dump(J,open(f'{a.out}/portrait.json','w'),indent=1); w=al.copy()
    for z in range(-20,240,20):
        p,q=(z-X0)*PX,(z-Y0)*PX; cv2.line(w,(p,0),(p,1285),(255,255,255),1); cv2.line(w,(0,q),(1320,q),(255,255,255),1); cv2.putText(w,str(z),(p+3,14),0,.5,(255,60,60),1); cv2.putText(w,str(z),(3,q-3),0,.5,(255,60,60),1)
    cv2.imwrite(f'{a.out}/measured.png',w[...,::-1]); look(f'{a.out}/portrait.json'); print('Average face written. Read numbers off measured.png and set face, brows, nose, mouth, hair and colours yourself.')
def blender():
    for b in (os.environ.get('BLENDER'),shutil.which('blender'),'/Applications/Blender.app/Contents/MacOS/Blender',*sorted(glob.glob('C:/Program Files/Blender Foundation/*/blender.exe'))[::-1]):
        if b and os.path.exists(b):
            v=subprocess.run([b,'--version'],capture_output=True,text=True).stdout.split(); v=v[1] if len(v)>1 else '0'
            if int(v.split('.')[0])>=5: return b
def render(a):
    Js=[read(p) for p in a.portraits]; size=a.size or (1440 if len(Js)==1 else 2160); out=os.path.abspath(a.out); base=os.path.splitext(out)[0]; os.makedirs(os.path.dirname(out),exist_ok=True); fr=base+'-frames'; shutil.rmtree(fr,ignore_errors=True); os.makedirs(fr); t0=time.time()
    eng=a.engine; b=blender() if eng!='python' or a.blend else None
    if eng=='blender' and not b: raise SystemExit('Blender 5 or newer not found. Use --engine python.')
    eng='blender' if eng=='blender' else 'python'; n=min(6,max(1,(os.cpu_count() or 2)-2)); call=lambda w:[b,'-b','--factory-startup','--python-exit-code','1','--python',f'{HERE}/blender_render.py','--',fr,str(size),w,*map(os.path.abspath,a.portraits)]
    if eng=='blender':
        n=min(n,4); P=[subprocess.Popen(call(f'frames:{i}/{n}'),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for i in range(n)]
        for p in P:
            o=p.communicate()[0]
            if p.returncode: raise SystemExit(o[-1500:])
    else:
        with ProcessPoolExecutor(n) as X: list(X.map(one,[(Js,f,size,f'{fr}/{f:02d}.png') for f in range(draw.N)]))
    if a.blend:
        if b: subprocess.run(call('blend:'+base+'.blend'),check=True,capture_output=True); print('BLEND',base+'.blend')
        else: print('BLEND skipped: Blender 5 or newer not found')
    if 1<len(Js)<4 and len(Js)!=3 and not a.square:   # one row: a wide picture fits slides better
        for f in glob.glob(fr+'/*.png'): I=cv2.imread(f); h=size*9//16//2*2; y=(size-h)//2; cv2.imwrite(f,I[y:y+h])
    ok=check(fr); export(fr,out,a); shutil.copy(f'{fr}/00.png',base+'.png'); shutil.rmtree(fr); print('STILL',base+'.png'); print('DONE',out,f'{size}px',eng,f'{time.time()-t0:.0f}s','checks passed' if ok else 'CHECKS FAILED, see above')
def export(fr,out,a):
    ff=shutil.which('ffmpeg')
    if not ff:
        try: import imageio_ffmpeg; ff=imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError: pass
    if ff: subprocess.run([ff,'-y','-loglevel','error','-stream_loop',str(a.loops-1),'-framerate','12','-i',f'{fr}/%02d.png','-vf','fps=24','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
    else:
        F=[cv2.imread(f'{fr}/{f:02d}.png') for f in range(draw.N)]; v=cv2.VideoWriter(out,cv2.VideoWriter_fourcc(*'mp4v'),24,F[0].shape[1::-1]); [v.write(x) for _ in range(a.loops) for x in F for _ in (0,1)]; v.release(); print('ffmpeg not found: wrote a plainer mp4. pip install imageio-ffmpeg for a better one')
    if a.gif or not ff:
        from PIL import Image
        G=[Image.open(f'{fr}/{f:02d}.png').convert('RGB') for f in range(draw.N)]; w_=720 if G[0].width==G[0].height else 960; G=[g.resize((w_,round(w_*g.height/g.width)),Image.LANCZOS) for g in G]; pal=G[0].quantize(128); G=[g.quantize(palette=pal,dither=0) for g in G]; g=os.path.splitext(out)[0]+'.gif'; G[0].save(g,save_all=True,append_images=G[1:],duration=[80,80,90]*16,loop=0); print('GIF',g)
def check(fr):
    F=np.stack([cv2.resize(cv2.imread(f'{fr}/{f:02d}.png',0),(540,540),interpolation=cv2.INTER_AREA) for f in range(draw.N)]).astype(np.float32); D=np.array([np.abs(F[(i+1)%len(F)]-F[i]).mean() for i in range(len(F))]); ok=True
    def say(good,what): nonlocal ok; ok&=bool(good); print('OK   ' if good else 'FAIL ',what)
    say(D[-1]<=D[:-1].max()*1.1,f'loop closes: last to first drawing changes {D[-1]:.2f}, biggest ordinary change {D[:-1].max():.2f}')
    say(D.mean()>.05,f'it moves: average change {D.mean():.2f}'); e=min(F[:,:6].min(),F[:,-6:].min(),F[:,:,:6].min(),F[:,:,-6:].min()); say(e>240,f'nothing touches the edge of the picture: darkest edge pixel {e:.0f}')
    m=np.abs(np.diff(F,axis=0)).mean((1,2)); say(m.max()<6,f'no jump cuts: biggest change between drawings {m.max():.2f}'); return ok
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); s=p.add_subparsers(dest='cmd',required=True)
    q=s.add_parser('measure'); q.add_argument('photo'); q.add_argument('-o','--out',required=True); q.add_argument('--name',default=''); q.add_argument('--face',type=int)
    q=s.add_parser('start'); q.add_argument('photo'); q.add_argument('-o','--out',required=True); q.add_argument('--name',default=''); q.add_argument('--eyes',nargs=2,required=True); q.add_argument('--chin',required=True)
    for c in ('look','story'): s.add_parser(c).add_argument('portrait')
    q=s.add_parser('render'); q.add_argument('portraits',nargs='+'); q.add_argument('-o','--out',required=True); q.add_argument('--gif',action='store_true'); q.add_argument('--square',action='store_true'); q.add_argument('--blend',action='store_true'); q.add_argument('--size',type=int); q.add_argument('--loops',type=int,default=4); q.add_argument('--engine',default='auto',choices=['auto','python','blender'])
    q=s.add_parser('hair'); q.add_argument('portrait'); q.add_argument('kind',nargs='?',default='')
    q=s.add_parser('skin'); q.add_argument('portrait'); q.add_argument('colour')
    a=p.parse_args()
    if hasattr(a,'photo') and not os.path.exists(a.photo): raise SystemExit(f'No such photo: {a.photo}')
    if a.cmd=='measure':
        import measure; J=measure.measure(a.photo,a.out,a.face,a.name); look(f'{a.out}/portrait.json'); print(json.dumps({k:J[k] for k in ('measured','warnings','beard','glasses','clothes','story','smile')},indent=1)); print('hair:',{k:v for k,v in J['hair'].items() if k in('kind','length')})
    elif a.cmd=='render': render(a)
    elif a.cmd=='skin': skin(a.portrait,a.colour)
    elif a.cmd=='start': start(a)
    elif a.cmd=='hair': hair(a.portrait,a.kind)
    else: globals()[a.cmd](a.portrait)
if __name__=='__main__': main()
