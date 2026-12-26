"""streaming cover: frame 195 of the opening kiss, square, for this still only: blank paper, no stamp, no confetti on the faces.
Blender -b --factory-startup -P cover_still.py -- evid OUT W H SAMPLES 24   (AT=8.125)"""
import os,sys; F=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,F); __file__=F+'/film.py'
src=open(F+'/film.py').read()
def R(a,b):
    global src; assert src.count(a)==1,(src.count(a),a); src=src.replace(a,b)
R("NOW=i/FPS; f(NOW); clean();","NOW=i/FPS; f(NOW); clean(); COVER();")
exec(compile(src.replace("for i in fr:\n","""X0,Y0,S_=122*1920/538/1920,10*1920/538/1080,290*1920/538
def COVER():
    s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x=X0; s.render.border_max_x=X0+S_/1920; s.render.border_max_y=1-Y0; s.render.border_min_y=1-Y0-S_/1080
    for o in s.objects:
        n=o.name.split('.')[0]
        if o.type=='MESH' and any(m and m.name.split('.')[0].endswith(('_h','_b')) for m in o.data.materials) and not o.modifiers.get('cs'):
            q=o.modifiers.new('cs','SUBSURF'); q.levels=q.render_levels=2; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); print('smoothed',o.name,len(o.data.polygons))
        if n in ('stamp','tick','ruler'): o.hide_render=True
        if n=='form':
            for m in o.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type=='TEX_IMAGE': nd.image=bpy.data.images.load(TX+'blank.png')
        if n=='cf':
            p=W2C(s,c0,o.matrix_world.translation); x=(p.x-X0)*1920/S_; y=(1-p.y-Y0)*1080/S_
            if (.27<x<.73 and .07<y<.47 and not (.50<x<.58 and .24<y<.32)) or (x<.08 and .66<y<.72) or (y<.012 or x<.02 or x>.98) and -.03<x<1.03 and -.03<y<.62: o.hide_render=True; print('hidden',round(x,3),round(y,3))
for i in fr:
""",1),F+'/film.py','exec'))
