def config(sc):
    sc.world=bpy.data.worlds.new('晴 · 天光')
    sc.world.use_nodes=True
    nt=sc.world.node_tree;n=nt.nodes
    bg=next(i for i in n if i.type=='BACKGROUND');bg.inputs[0].default_value=rgb('DAEBFF');bg.inputs[1].default_value=.94
    rays=n.new('ShaderNodeLightPath')
    mix=n.new('ShaderNodeMixShader');sky=n.new('ShaderNodeBackground')
    sky.inputs[0].default_value=rgb('A8DBFF');sky.inputs[1].default_value=1.44
    tex=n.new('ShaderNodeNewGeometry');s=n.new('ShaderNodeSeparateXYZ')
    ramp=n.new('ShaderNodeValToRGB');mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=-1.67
    mul.inputs[1].default_value=-1.95
    ramp.color_ramp.elements[0].color=rgb('C8E8FA');ramp.color_ramp.elements[1].color=rgb('328BCF')
    nt.links.new(tex.outputs['Incoming'],s.inputs[0]);nt.links.new(s.outputs[2],mul.inputs[0])
    nt.links.new(mul.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],sky.inputs[0])
    nt.links.new(rays.outputs[0],mix.inputs[0]);nt.links.new(bg.outputs[0],mix.inputs[1]);nt.links.new(sky.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],next(i for i in n if i.type=='OUTPUT_WORLD').inputs[0])
    try:sc.render.engine='CYCLES'
    except TypeError as e:print(str(e))
    sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
    sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
    sc.cycles.device='GPU'
    sc.render.resolution_x=2400;sc.render.resolution_y=1800;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.15
    sc.render.filepath='//预览/'
def light(c):
    d=bpy.data.lights.new('南风 · 晨光','SUN');d.energy=3.65;d.angle=radians(6.5);d.color=(1,.854,.68)
    o=bpy.data.objects.new('斜阳',d);c.objects.link(o);o.location=(-82,-96,145)
    o.rotation_euler=Vector((.82,1,-1.42)).to_track_quat('-Z','Y').to_euler()
    return o
def cam(c,name,pos,at,scale=0,f=40):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);c.objects.link(o)
    o.location=pos;o.rotation_euler=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    d.clip_end=5000;d.lens=f;d.display_size=1.5
    if scale:d.type='ORTHO';d.ortho_scale=scale
    d.passepartout_alpha=1
    return o
def devices():
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX';p.refresh_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    print('渲染设备',[(d.name,d.use) for d in p.devices],flush=True)
def snap(sc,camera,path,width,height,samples=9):
    sc.camera=camera
    sc.cycles.samples=samples;sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True,scene=sc.name)
