"""Film frames are independently addressable on CPU and Metal."""
import os,sys,time,json,argparse,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from clockwork import HERE,RANGES,shot,setup,valid,TMP
from stage import *
spec=importlib.util.spec_from_file_location('locked',HERE/'locked.py')
locked=importlib.util.module_from_spec(spec);spec.loader.exec_module(locked)

def build(which,width,spp,gpu=False,inspect_only=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=scene()
    # The CPU preflight stages the final Cycles setup without probing
    # physical devices. The live path still requires an actual Metal GPU.
    locked.config(s,width,spp,gpu and not inspect_only)
    if inspect_only and gpu:s.cycles.device='GPU'
    if not gpu:s.render.threads_mode='FIXED';s.render.threads=4
    s.cycles.time_limit=6.0 if gpu else 0.
    s.cycles.transparent_max_bounces=12
    if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
    if which=='heel':
        from cast import heel
        return heel(camera())
    if which=='walk':
        from hook import hook
        return hook('walk')
    if which in ('gate','nest','ridge'):
        from morning import morning
        return morning(which)
    if which in ('crossing','arrive','map'):
        from passage import passage
        return passage(which)
    from ascent import ascent
    return ascent(which)
def bounds():
    c=scene().camera
    M=np.array(c.matrix_world.inverted());D0=1920*c.data.lens/c.data.sensor_width
    boxes=[];face=[]
    for root in ('Traveller','Dreamer','Thread','Feather','Stranger','Witness','Witness.001','Witness.002','Witness.003','Witness.004','Heel','Catch','Owl'):
        ob=D.objects.get(root)
        if ob is None:continue
        for o in [ob,*ob.children_recursive]:
            if o.hide_render or o.type not in {'MESH','CURVE','CURVES'}:continue
            T=M@np.array(o.matrix_world)
            if o.name.startswith('Thread'):
                p=np.array([pt.co[:3] for pt in o.data.splines[0].points])
                sets=[p[i:i+10] for i in range(0,len(p),9)]
            elif o.type=='MESH' and root in ('Traveller','Dreamer','Stranger'):
                p=vertices(o.data)
                sets=[p]
                if root=='Stranger' or o.name.startswith(('Twill','Sleeve','Revers','Wool','Belt','Winter','Fitted','Rain · ')):
                    sets=[p[i:i+144] for i in range(0,len(p),144)]
            elif o.type=='CURVE' and len(o.data.splines)==1 and len(o.data.splines[0].points)>0:
                sets=[np.array([p.co[:3] for p in o.data.splines[0].points])]
            else:sets=[np.array(o.bound_box)]
            for p in sets:
                if not len(p):continue
                if D.objects.get('Shelf apron') and root=='Traveller':
                    # Wall-to-wall counter. Points below the top and
                    # behind the front board are invisible from the room.
                    world=np.array(o.matrix_world)
                    pos=p@world[:3,:3].T+world[:3,3]
                    p=p[(pos[:,2]>1.012)|(pos[:,1]>.755)]
                    if not len(p):continue
                q=p@T[:3,:3].T+T[:3,3];q=q[q[:,2]<-.005]
                if not len(q):continue
                v=q[:,:2]/-q[:,2:]*[D0,-D0]+[960-1920*c.data.shift_x,540+1920*c.data.shift_y]
                lo=v.min(0);hi=v.max(0)
                if (lo>[1920,1080]).any() or (hi<0).any():continue
                if root=='Dreamer' and 'Rain · head' in o.name:
                    face.append([*lo.tolist(),*hi.tolist()])
                boxes.append([root,*np.floor(lo-4).astype(int).tolist(),*np.ceil(hi+4).astype(int).tolist()])
    return boxes,face
def main():
    p=argparse.ArgumentParser();p.add_argument('--clip',required=True,choices=RANGES)
    p.add_argument('--frames',nargs='+',type=int);p.add_argument('--dir',type=Path,required=True)
    p.add_argument('--spp',type=int,default=5);p.add_argument('--width',type=int,default=480)
    p.add_argument('--metal',action='store_true');p.add_argument('--deadline',type=float,default=0)
    p.add_argument('--check-only',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    last=None;folder=a.dir/a.clip;folder.mkdir(parents=True,exist_ok=True)
    for f in a.frames or RANGES[a.clip]:
        if not 4866<=f<=5240:raise ValueError(f'Outside approved retake {f}')
        assert shot(f)==a.clip
        out=folder/f'{f:04d}.png';meta=out.with_suffix('.json')
        if not a.check_only and valid(out,a.width) and meta.is_file():continue
        if a.deadline and time.time()>a.deadline-10:raise TimeoutError('Budget')
        t=time.monotonic()
        if setup(f)!=last:
            pose=None;last=setup(f);pose=build(last,a.width,a.spp,a.metal,a.check_only)
        data=pose(f) or {}
        bpy.context.view_layer.update()
        boxes,face=([],[]) if a.metal and not a.check_only else bounds()
        data.update(frame=f,boxes=boxes,face=face,lens=scene().camera.data.lens)
        partial=meta.with_suffix('.pending.json')
        partial.write_text(json.dumps(data,separators=(',',':'),allow_nan=False));partial.replace(meta)
        if a.check_only:
            s=scene()
            if a.metal and not (s.render.engine=='CYCLES' and s.cycles.device=='GPU' and
                s.cycles.samples==20 and s.cycles.time_limit==6 and s.cycles.use_denoising and
                s.cycles.denoiser=='OPENIMAGEDENOISE' and s.cycles.transparent_max_bounces==12 and
                (s.render.resolution_x,s.render.resolution_y)==(1920,1080)):
                raise RuntimeError('Unexpected production settings')
            continue
        tmp=out.with_suffix('.pending.png')
        scene().render.filepath=str(tmp.resolve())
        bpy.ops.render.render(write_still=True)
        if not valid(tmp,a.width):raise ValueError(str(tmp))
        tmp.replace(out)
        print('PLATE',a.clip,f,'%.2fs'%(time.monotonic()-t),flush=True)
if __name__=='__main__':main()
