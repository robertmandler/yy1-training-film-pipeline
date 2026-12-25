for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in [f for l in o.animation_data.action.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]:
            for k in fc.keyframe_points: k.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR' if o.name in LIN else 'BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action:
        for fc in [f for l in m.node_tree.animation_data.action.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]:
            for k in fc.keyframe_points: k.interpolation='CONSTANT'
cuts=[]
for i,(t0,lens,fs,foc,ks) in enumerate(shots):    # start time, lens, f-stop, focus point, [(time, eye, look at)]
    cd=bpy.data.cameras.new(f'c{i}'); cd.lens=lens; cd.clip_start=.002; cd.clip_end=300; co=bpy.data.objects.new(f'c{i}',cd); sc.collection.objects.link(co); co.rotation_mode='QUATERNION'; q0=None
    if fs: cd.dof.use_dof=True; cd.dof.focus_object=E(f'f{i}',root,foc); cd.dof.aperture_fstop=fs*2.6
    if ks[0][1]=='cam': co.parent=gan; co.location=(CAMX,0,30); co.rotation_quaternion=(1,0,0,0); co.scale=(1/S,)*3; ks=[]
    for t,e,l in ks:
        co.location=Vector(e)*S; q=(Vector(l)-Vector(e)).to_track_quat('-Z','Y')
        if q0 and q0.dot(q)<0: q.negate()
        q0=q; co.rotation_quaternion=q; co.keyframe_insert('location',frame=F(t)); co.keyframe_insert('rotation_quaternion',frame=F(t))
    cuts.append((F(t0),co))
def camat(f): return [c for a,c in cuts if a<=f][-1]
def pxy(c,p): v=world_to_camera_view(sc,c,Vector(p)*S); return [round(v.x*1920,1),round((1-v.y)*1080,1)]
out=os.path.join(D,'frames',STEP); os.makedirs(out,exist_ok=True)
if mode=='track':
    T={}
    for f in range(END):
        sc.frame_set(f); c=camat(f); T[f]={k:pxy(c,v()) for k,v in TRACK.items()}
    json.dump({'end':END,'cuts':[a for a,_ in cuts],'f':T},open(os.path.join(D,STEP+'.track.json'),'w')); print('END',END)
else:
    L=[F(float(a)) for a in args[2:]] if mode=='still' else range(int(args[2]),min(int(args[3]),END))
    for f in L:
        p=os.path.join(os.environ['OUT'],f'{STEP}_{f/FPS:05.1f}.jpg') if mode=='still' else os.path.join(out,f'{f:04d}.jpg')
        if mode!='still' and os.path.exists(p) and os.path.getsize(p)>20000: continue
        if mode=='still': r.resolution_percentage=40
        sc.frame_set(f); sc.camera=camat(f); r.filepath=p; bpy.ops.render.render(write_still=True)
