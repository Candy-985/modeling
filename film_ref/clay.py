# Refinish all materials in five tones of architectural porcelain.
def ceramic(label,color,rough=.6,metal=.05):
 m=bpy.data.materials.new(label);m.use_nodes=True
 nt=m.node_tree;n=nt.nodes;link=nt.links.new
 bs=next(x for x in n if x.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=(*color,1)
 bs.inputs['Roughness'].default_value=rough
 bs.inputs['Metallic'].default_value=metal
 if mode=='rise':
  out=next(x for x in n if x.type=='OUTPUT_MATERIAL')
  tr=n.new('ShaderNodeBsdfTransparent')
  geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ')
  link(geo.outputs['Position'],sep.inputs[0])
  z=n.new('ShaderNodeMath');z.operation='GREATER_THAN'
  link(sep.outputs[2],z.inputs[0])
  for f,v in [(0,9.3),(5,12.65),(9,16.74),(13,21.52),(17,24.7),(21,29.1),(24,34)]:
   z.inputs[1].default_value=v;z.inputs[1].keyframe_insert(data_path='default_value',frame=f)
  mix=n.new('ShaderNodeMixShader');link(z.outputs[0],mix.inputs[0]);link(bs.outputs[0],mix.inputs[1]);link(tr.outputs[0],mix.inputs[2]);link(mix.outputs[0],out.inputs[0])
 return m
clay=ceramic('石膏',(.68,.73,.78))
ivory=ceramic('素瓷',(.86,.9,.955))
slate=ceramic('灰瓦',(.25,.32,.4),.42)
dark=ceramic('深色玻璃',(.023,.065,.107),.32,.53)
path=ceramic('铺装',(.38,.43,.53))
water=ceramic('静水',(.075,.13,.185),.35,.18)
def surface(name):
 if any(t in name for t in ['玻璃','高窗','映天','窗洞','镜面','弧幕','新校 · 湖光']):return dark
 if any(t in name for t in ['松石','水面','天光水色','湖面','泳池']):return water
 if any(t in name for t in ['瓦','琉璃','屋顶','庑殿','铅灰','路面','跑道','柏油','草皮','孔雀绿','步道','天蓝','宝蓝','门扉','青釉','草木','地坪']):return slate
 if any(t in name for t in ['树','茂','叶','花','红砖','砖墙','青石','灰','地面','山林','铺','砂岩','铺装','红漆','漆红','赭','木']):return path
 if any(t in name for t in ['白','雪','金','台阶','铜','黄','石灰','石柱','大理石']):return ivory
 return clay
for o in sc.objects:
 if o.type!='MESH':continue
 for slot in o.material_slots:
  if slot.material:
   ma=surface(slot.material.name);slot.link='OBJECT';slot.material=ma
 if mode=='rise' and ('松' in o.name or '木棉' in o.name or '棕' in o.name or '椰' in o.name or '杉' in o.name or '树' in o.name or '柏' in o.name):
  o.hide_render=True
 if o.type=='MESH' and mode=='rise' and o.location.y>30 and o.location.y<62:print(o.name,tuple(round(c) for c in o.location))
sc.view_settings.exposure=-.77
cy.transparent_max_bounces=40
cy.samples=2 if test else 4

