"""Small material recipes for the four contrasting surfaces of a paper instrument.

Coordinates are object-local. Scales suit the blank rig's roughly four-unit record.
Surface color overrides remain under the world module's normal material names.
"""
import bpy


def surface(material_factory, name, kind, tone):
    settings = {
        "paper": (.78, 0), "lacquer": (.29, 0),
        "brushed_metal": (.32, .85), "water": (.17, .06),
    }
    if kind not in settings:
        raise ValueError(f"Unknown surface {kind!r}. Choose from {', '.join(settings)}.")
    mat = material_factory(name, tone, *settings[kind])
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    if kind == "water":
        # Opaque shallow pool at whole-shot scale, with a dark tinted bed and a sky reflection.
        bsdf.inputs["IOR"].default_value = 1.333
        bsdf.inputs["Coat Weight"].default_value = .32
        bsdf.inputs["Coat Roughness"].default_value = .12
        return mat
    if kind == "lacquer":
        bsdf.inputs["Coat Weight"].default_value = .44
        bsdf.inputs["Coat Roughness"].default_value = .21
        return mat
    coord = nodes.new("ShaderNodeTexCoord")
    axis = nodes.new("ShaderNodeVectorMath")
    axis.operation = "MULTIPLY"
    axis.inputs[1].default_value = (23, 88, 58) if kind == "paper" else (9, 145, 85)
    links.new(coord.outputs["Object"], axis.inputs[0])
    grain = nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 1
    grain.inputs["Detail"].default_value = 2
    links.new(axis.outputs[0], grain.inputs["Vector"])
    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value, rough.inputs["To Max"].default_value = (
        (.68, .86) if kind == "paper" else (.24, .40))
    links.new(grain.outputs["Fac"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    if kind == "paper":
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .13
        bump.inputs["Distance"].default_value = .0018
        links.new(grain.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat
