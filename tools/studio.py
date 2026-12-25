# SPDX-License-Identifier: GPL-3.0-or-later
"""Materials, light and lettering shared by the documentation pictures."""

import sys
from math import radians
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]
import support  # noqa: E402

if not support.load_harfbuzz():
    sys.exit("HarfBuzz is needed for the pictures")
import rtl_text_3d as addon  # noqa: E402

FONTS = "C:/Windows/Fonts/"


def start(samples):
    """An empty scene for Cycles. Returns the scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not hasattr(bpy.types.TextCurve, "rtl_text"):
        addon.register()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    preferences = bpy.context.preferences.addons["cycles"].preferences
    for device in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            preferences.compute_device_type = device
        except TypeError:
            continue
        preferences.get_devices()
        if any(d.type == device for d in preferences.devices):
            for d in preferences.devices:
                d.use = d.type == device
            scene.cycles.device = "GPU"
            break
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    # Without dates and times in the files, the same command gives the same files.
    for name in dir(scene.render):
        if name.startswith("use_stamp_"):
            setattr(scene.render, name, False)
    return scene


def material(name, color, roughness, metallic=0.0, grain=0.0, scale=6.0, bump=0.0, uneven=0.2, shine=0.5):
    """A surface with uneven colour, roughness and relief, as real ones have."""
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    nodes, links = result.node_tree.nodes, result.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Specular IOR Level"].default_value = shine

    def noise(noise_scale, detail):
        node = nodes.new("ShaderNodeTexNoise")
        node.inputs["Scale"].default_value = noise_scale
        node.inputs["Detail"].default_value = detail
        links.new(position.outputs["Object"], node.inputs["Vector"])
        return node.outputs["Fac"]

    def remap(value, low, high):
        node = nodes.new("ShaderNodeMapRange")
        node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = 0.3, 0.7
        node.inputs["To Min"].default_value, node.inputs["To Max"].default_value = low, high
        links.new(value, node.inputs["Value"])
        return node.outputs["Result"]

    position = nodes.new("ShaderNodeTexCoord")
    clouds = noise(scale * 0.25, 8)
    tint = nodes.new("ShaderNodeHueSaturation")
    tint.inputs["Color"].default_value = (*color, 1)
    links.new(remap(clouds, 1 - grain, 1 + grain), tint.inputs["Value"])
    links.new(tint.outputs["Color"], shader.inputs["Base Color"])
    links.new(remap(noise(scale, 6), roughness * (1 - uneven), roughness * (1 + uneven)), shader.inputs["Roughness"])

    if bump:
        height = noise(scale * 12, 10)
        relief = nodes.new("ShaderNodeBump")
        relief.inputs["Strength"].default_value = bump
        relief.inputs["Distance"].default_value = 0.02
        links.new(height, relief.inputs["Height"])
        links.new(relief.outputs["Normal"], shader.inputs["Normal"])
    return result


def _place(name, mesh, location, surface, bevel=0.0):
    """Add an object without operators, which get slow in scenes with many objects."""
    if surface and not mesh.materials:
        mesh.materials.append(surface)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if bevel:
        edge = obj.modifiers.new("Edge", "BEVEL")
        edge.width, edge.segments, edge.limit_method = bevel, 2, "ANGLE"
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _mesh(name, build, smooth):
    mesh = bpy.data.meshes.new(name)
    shape = bmesh.new()
    build(shape)
    shape.to_mesh(mesh)
    shape.free()
    if smooth:
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=radians(35))
    return mesh


def box(size, location, surface, bevel=0.012):
    mesh = _mesh("Box", lambda shape: bmesh.ops.create_cube(shape, size=1, matrix=Matrix.Diagonal((*size, 1))), False)
    return _place("Box", mesh, location, surface, bevel)


def glow(name, color, strength):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    shader = next(n for n in result.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = strength
    return result


def glass(name, color, roughness=0.0, ior=1.45):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    nodes, links = result.node_tree.nodes, result.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["IOR"].default_value = ior
    shader.inputs["Transmission Weight"].default_value = 1
    return result


def discard(obj):
    mesh = obj.data
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)


def cylinder(radius, height, location, surface, bevel=0.0, vertices=48):
    mesh = _mesh("Cylinder", lambda shape: bmesh.ops.create_cone(
        shape, cap_ends=True, segments=vertices, radius1=radius, radius2=radius,
        depth=height), True)
    return _place("Cylinder", mesh, location, surface, bevel)


def ball(radius, location, surface):
    name = "Ball " + surface.name
    mesh = bpy.data.meshes.get(name) or _mesh(
        name, lambda shape: bmesh.ops.create_uvsphere(shape, u_segments=20, v_segments=12, radius=1), True)
    obj = _place("Ball", mesh, location, surface)
    obj.scale = (radius,) * 3
    return obj


def area(location, target, size, strength, color=(1, 1, 1), size_y=None):
    light = bpy.data.objects.new("Area", bpy.data.lights.new("Area", "AREA"))
    light.data.energy, light.data.size, light.data.color = strength, size, color
    if size_y:
        light.data.shape, light.data.size_y = "RECTANGLE", size_y
    light.location = location
    light.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(light)
    return light


def _merge_letters(obj):
    """Joined letters overlap. Without this, the seams show. Takes seconds per word."""
    far = bpy.data.objects.new("Far", bpy.data.meshes.new("Far"))
    far.data.from_pydata([(99, 99, 99), (99.1, 99, 99), (99, 99.1, 99), (99, 99, 99.1)], [],
                         [(0, 2, 1), (0, 1, 3), (1, 2, 3), (0, 3, 2)])
    bpy.context.scene.collection.objects.link(far)
    union = obj.modifiers.new("Union", "BOOLEAN")
    union.operation, union.solver, union.use_self, union.object = "DIFFERENCE", "EXACT", True, far
    bpy.ops.object.modifier_apply(modifier="Union")
    bpy.data.objects.remove(far)


def lettering(text, font, surface, fixed=True, height=1.0, depth=0.12, edge=0.008):
    """Solid letters as one mesh, centred on the origin and facing -Y."""
    curve = bpy.data.curves.new("Text", "FONT")
    curve.font = bpy.data.fonts.load(FONTS + font, check_existing=True)
    if fixed:
        curve.rtl_text.source = text
        missing = addon.fontcheck.missing(addon._font_data(curve.rtl_text.font), text.replace(" ", ""))
        assert not missing, (font, ascii(missing))
        assert addon._is_generated(curve.font), "HarfBuzz was not used"
    else:
        curve.body = text
    curve.resolution_u = 8
    curve.extrude = depth / 2
    obj = bpy.data.objects.new("Text", curve)
    scene = bpy.context.scene
    scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.active_object

    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.00005)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    _merge_letters(obj)

    points = [v.co for v in obj.data.vertices]
    low = Vector(min(p[i] for p in points) for i in range(3))
    high = Vector(max(p[i] for p in points) for i in range(3))
    size = height / (high.y - low.y)
    for vertex in obj.data.vertices:
        x, y, z = vertex.co - (low + high) / 2
        vertex.co = (x * size, -z, y * size)
    width = (high.x - low.x) * size

    if edge:
        bevel = obj.modifiers.new("Edge", "BEVEL")
        bevel.width, bevel.segments = edge, 2
        bevel.limit_method, bevel.angle_limit = "ANGLE", radians(50)
        bevel.harden_normals = False
    obj.data.materials.clear()
    obj.data.materials.append(surface)
    return obj, width


def sun(direction, strength, size, color):
    light = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    light.data.energy, light.data.angle, light.data.color = strength, radians(size), color
    light.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(light)
    return light


def sky(color, strength):
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (*color, 1)
    background.inputs["Strength"].default_value = strength
    bpy.context.scene.world = world


def camera(location, target, lens):
    obj = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    obj.location = location
    obj.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    obj.data.lens = lens
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.scene.camera = obj
    return obj


def render(path, width, height):
    """Write a JPEG picture."""
    settings = bpy.context.scene.render
    settings.resolution_x, settings.resolution_y = width, height
    settings.filepath = str(path)
    settings.image_settings.file_format = "JPEG"
    settings.image_settings.color_mode = "RGB"
    settings.image_settings.quality = 90
    bpy.ops.render.render(write_still=True)
    path.write_bytes(without_comments(path.read_bytes()))


def without_comments(jpeg):
    """Cycles writes how long it took as a comment, which differs every time."""
    result, at = jpeg[:2], 2
    while jpeg[at + 1] != 0xDA:  # Up to the start of the picture data.
        end = at + 2 + int.from_bytes(jpeg[at + 2:at + 4], "big")
        if jpeg[at + 1] != 0xFE:
            result += jpeg[at:end]
        at = end
    return result + jpeg[at:]
