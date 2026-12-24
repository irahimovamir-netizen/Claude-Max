import bpy, math, mathutils
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name,V,F,mat=None,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); 
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',[c for u in uv for c in u])
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    return ob
def flat(name,c,r=.7,m=0,tex=None):
    M=bpy.data.materials.new(name); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if tex:
        t=M.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); M.node_tree.links.new(t.outputs[0],b.inputs[0])
    return M
def shot(path,target,dist,az=30,el=15,res=(700,900),fov=30,samples=24,sun=3.0):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
    sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='AgX'
    if not sc.world:
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
        l=bpy.data.lights.new('s','SUN'); l.energy=sun; l.angle=.05; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=(math.radians(50),0,math.radians(40))
    c=bpy.data.cameras.new('c'); c.angle=math.radians(fov); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o)
    a,e=math.radians(az),math.radians(el); d=mathutils.Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    o.location=mathutils.Vector(target)+d*dist; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)
