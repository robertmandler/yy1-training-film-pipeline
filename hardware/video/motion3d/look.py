# quick stills of the whole machine: blender -b --factory-startup -P look.py -- OUT
import os; K=os.path.dirname(os.path.abspath(__file__))
for f in ('kit.py','machine.py'): exec(compile(open(os.path.join(K,f),encoding='utf-8').read(),f,'exec'))
make_strip(0,'white',name='w62'); make_strip(-14,'fet',name='q57'); set_touch(os.path.join(K,'screens','g_home.jpg')); r.resolution_percentage=45
cd=bpy.data.cameras.new('c'); cd.clip_start=.01; cd.clip_end=200; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co
for n,lens,e,l,o in (('open',42,(-700,-1250,520),(100,120,130),1),('mid',42,(-700,-1250,520),(100,120,130),.5),('shut',42,(-700,-1250,520),(100,120,130),0),('right',42,(1350,-950,420),(150,150,80),0),('deck',30,(100,-420,470),(100,130,10),1),('rear',60,(1000,250,-30),(422,420,-140),1)):
    lid(None,o); cd.lens=lens; co.location=Vector(e)*S; co.rotation_euler=(Vector(l)-Vector(e)).to_track_quat('-Z','Y').to_euler(); r.filepath=os.path.join(args[0],f'look_{n}.jpg'); bpy.ops.render.render(write_still=True)
