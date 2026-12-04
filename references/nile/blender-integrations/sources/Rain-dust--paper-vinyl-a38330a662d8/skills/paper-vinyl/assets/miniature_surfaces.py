"""Procedural natural surfaces at the four-unit LP scale. Call from a world module."""
def miniature(material,name,kind,tone):
    # Distances in local rig units. Keep microstructure subordinate to geometry.
    recipes={'snow':(.78,(58,58,58),.0024,.10),'stone':(.73,(21,21,21),.013,.25),
             'bark':(.81,(37,36,5),.016,.30),'timber':(.38,(2,55,33),.005,.18),
             'silk':(.32,(90,26,90),.001,.06),'lake':(.15,(3,18,3),.004,.15)}
    rough,stretch,distance,strength=recipes[kind]
    mat=material(name,tone,rough);nodes=mat.node_tree.nodes;links=mat.node_tree.links
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    coords=nodes.new('ShaderNodeTexCoord');axes=nodes.new('ShaderNodeVectorMath');axes.operation='MULTIPLY'
    axes.inputs[1].default_value=stretch;links.new(coords.outputs['Object'],axes.inputs[0])
    noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=4
    links.new(axes.outputs[0],noise.inputs['Vector'])
    base=tuple(bs.inputs['Base Color'].default_value);ramp=nodes.new('ShaderNodeValToRGB')
    for element,pos,value in zip(ramp.color_ramp.elements,(.17,.82),(.87 if kind=='snow' else .53,1.12)):
        element.position=pos;element.color=tuple(min(1.,c*value) for c in base[:3])+(1.,)
    links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],bs.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=distance;bump.inputs['Strength'].default_value=strength
    links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],bs.inputs['Normal'])
    if kind=='snow':
        bs.inputs['Subsurface Weight'].default_value=.12;bs.inputs['Subsurface Scale'].default_value=.016
    if kind=='lake':
        bs.inputs['IOR'].default_value=1.333;bs.inputs['Coat Weight'].default_value=.38
    if kind=='silk':bs.inputs['Sheen Weight'].default_value=.32
    return mat

