"""Escenas 3D originales para Blender (se ejecuta DENTRO de Blender: blender -b -P blender_scenes.py -- spec.json).

Escenas: voxel_build, orbit_object, exploded_view, planet_system. Geometría y colores originales;
no usa texturas, modelos ni assets de terceros.
"""
import json
import math
import os
import sys

import bmesh
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SPEC = json.load(open(argv[0], encoding="utf-8"))
OUT = SPEC["out_dir"]
FRAMES = int(SPEC.get("frames", 48))
SCENE_KIND = SPEC.get("scene", "orbit_object")


def hex_rgba(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    except Exception:
        pass
    sc = bpy.context.scene
    sc.render.resolution_x = int(SPEC.get("width", 540))
    sc.render.resolution_y = int(SPEC.get("height", 960))
    sc.render.resolution_percentage = 100
    sc.render.fps = int(SPEC.get("fps", 24))
    sc.frame_start, sc.frame_end = 1, max(1, FRAMES)
    engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    wanted = {"eevee": ["BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"], "workbench": ["BLENDER_WORKBENCH"], "cycles": ["CYCLES"]}[SPEC.get("engine", "workbench")]
    sc.render.engine = next((e for e in wanted if e in engines), "BLENDER_WORKBENCH")
    if sc.render.engine == "BLENDER_WORKBENCH":
        sc.display.shading.light = "STUDIO"
        sc.display.shading.color_type = "MATERIAL"
        sc.display.shading.show_shadows = True
        sc.display.shading.show_cavity = True
    elif "EEVEE" in sc.render.engine:
        try:
            sc.eevee.taa_render_samples = int(SPEC.get("samples", 16))
        except Exception:
            pass
    elif sc.render.engine == "CYCLES":
        sc.cycles.samples = int(SPEC.get("samples", 16))
    world = bpy.data.worlds.new("SCME_World")
    sc.world = world
    bg = hex_rgba(SPEC.get("background", "#1B2233"))
    world.color = bg[:3]
    try:
        world.use_nodes = True
    except Exception:
        pass
    if world.node_tree and "Background" in world.node_tree.nodes:
        world.node_tree.nodes["Background"].inputs[0].default_value = bg
        world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    img = sc.render.image_settings
    if hasattr(img, "media_type"):
        try:
            img.media_type = "IMAGE"
        except Exception:
            pass
    img.file_format = "PNG"
    return sc


MATS = {}


def mat(name, color, emission=0.0, roughness=0.6):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = hex_rgba(color)
    try:
        m.use_nodes = True
    except Exception:
        pass
    if m.node_tree:
        p = m.node_tree.nodes.get("Principled BSDF")
        if p:
            p.inputs["Base Color"].default_value = hex_rgba(color)
            p.inputs["Roughness"].default_value = roughness
            if emission:
                for key in ("Emission Color", "Emission"):
                    if key in p.inputs:
                        p.inputs[key].default_value = hex_rgba(color)
                        break
                if "Emission Strength" in p.inputs:
                    p.inputs["Emission Strength"].default_value = emission
    MATS[name] = m
    return m


def cube_mesh(name, material):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    return me


def add_obj(name, mesh, loc, coll):
    ob = bpy.data.objects.new(name, mesh)
    ob.location = loc
    coll.objects.link(ob)
    return ob


def primitive(kind, name, material, **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(**kw)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(material)
    if kind in ("uv_sphere", "cylinder", "torus"):
        bpy.ops.object.shade_smooth()
    return ob


def lights(sc, sun_energy=3.0):
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = sun_energy
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    sc.collection.objects.link(sun)
    fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "AREA"))
    fill.data.energy = 400
    fill.data.size = 8
    fill.location = (-6, -6, 6)
    sc.collection.objects.link(fill)


def camera(sc, target_loc, distance, height, mode, ortho_scale=None):
    target = bpy.data.objects.new("Target", None)
    target.location = target_loc
    sc.collection.objects.link(target)
    pivot = bpy.data.objects.new("Pivot", None)
    pivot.location = target_loc
    sc.collection.objects.link(pivot)
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    sc.collection.objects.link(cam)
    cam.parent = pivot
    cam.location = (0, -distance, height)
    if ortho_scale:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.lens = SPEC.get("lens_mm", 35)
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    sc.camera = cam
    if FRAMES > 1:
        if mode == "orbit":
            pivot.rotation_euler = (0, 0, 0)
            pivot.keyframe_insert("rotation_euler", frame=1)
            pivot.rotation_euler = (0, 0, math.radians(SPEC.get("orbit_degrees", 120)))
            pivot.keyframe_insert("rotation_euler", frame=FRAMES)
        elif mode == "dolly":
            cam.keyframe_insert("location", frame=1)
            cam.location = (0, -distance * 0.55, height * 0.7)
            cam.keyframe_insert("location", frame=FRAMES)
    return cam


def voxel_build(sc):
    pal = SPEC.get("palette") or ["#5DAE4B", "#8B5A2B", "#9AA3AD", "#C49A6C", "#2F7A3A"]
    coll = sc.collection
    meshes = {k: cube_mesh(k, mat(k, c)) for k, c in zip(("grass", "dirt", "stone", "wood", "leaves"), pal)}
    blocks = []
    size = int(SPEC.get("grid", 10))
    for x in range(size):
        for y in range(size):
            h = 1 + int(round(1.2 * (math.sin(x * 0.7) + math.cos(y * 0.6) + 2) / 2))
            for z in range(h):
                kind = "grass" if z == h - 1 else ("dirt" if z >= h - 2 else "stone")
                blocks.append((kind, (x - size / 2, y - size / 2, z)))
    hx, hy, base = 1, 1, 3
    for x in range(3):
        for y in range(3):
            for z in range(2):
                if x in (0, 2) or y in (0, 2):
                    if not (y == 0 and x == 1 and z == 0):
                        blocks.append(("wood", (hx + x - size / 2, hy + y - size / 2, base + z)))
    for x in range(3):
        for y in range(3):
            blocks.append(("stone", (hx + x - size / 2, hy + y - size / 2, base + 2)))
    tx, ty = size - 3, size - 3
    for z in range(3):
        blocks.append(("wood", (tx - size / 2, ty - size / 2, 3 + z)))
    for x in range(-1, 2):
        for y in range(-1, 2):
            for z in range(2):
                blocks.append(("leaves", (tx + x - size / 2, ty + y - size / 2, 6 + z)))
    blocks.sort(key=lambda b: (b[1][2], b[1][0], b[1][1]))
    animate = FRAMES > 1 and SPEC.get("animate_build", True)
    build_end = max(2, int(FRAMES * 0.75))
    for i, (kind, loc) in enumerate(blocks):
        ob = add_obj(f"b{i:03d}", meshes[kind], loc, coll)
        if animate:
            start = 1 + int(i * (build_end - 8) / max(1, len(blocks)))
            ob.location = (loc[0], loc[1], loc[2] + 6)
            ob.scale = (0.01, 0.01, 0.01)
            ob.keyframe_insert("location", frame=start)
            ob.keyframe_insert("scale", frame=start)
            ob.location = loc
            ob.scale = (1, 1, 1)
            ob.keyframe_insert("location", frame=start + 8)
            ob.keyframe_insert("scale", frame=start + 8)
    lights(sc)
    iso = SPEC.get("camera") == "isometric"
    camera(sc, (0, 0, 2), 22, 16, "static" if iso else SPEC.get("camera", "orbit"), ortho_scale=16 if iso else None)
    return {"blocks": len(blocks)}


def orbit_object(sc):
    pal = SPEC.get("palette") or ["#E8E4DC", "#FF9258", "#2B2F36"]
    body = primitive("cylinder", "Body", mat("body", pal[0], roughness=0.3), radius=1, depth=2.2, location=(0, 0, 1.1), vertices=64)
    handle = primitive("torus", "Handle", mat("accent", pal[1], roughness=0.35), major_radius=0.62, minor_radius=0.14, location=(1.05, 0, 1.2), rotation=(math.radians(90), 0, 0))
    floor = primitive("plane", "Floor", mat("floor", pal[2], roughness=0.9), size=30, location=(0, 0, 0))
    lights(sc)
    camera(sc, (0, 0, 1.1), 7, 2.6, SPEC.get("camera", "orbit"))
    return {"parts": 3}


def exploded_view(sc):
    pal = SPEC.get("palette") or ["#3A6EA5", "#C0C7D1", "#FF9258", "#2B2F36", "#F2F2F2"]
    parts = [
        ("Base", "cylinder", dict(radius=1.0, depth=0.3, vertices=48), 0.15, pal[3]),
        ("Cuerpo", "cylinder", dict(radius=0.9, depth=1.2, vertices=48), 0.9, pal[0]),
        ("Anillo", "torus", dict(major_radius=0.92, minor_radius=0.07), 1.55, pal[2]),
        ("Tapa", "cylinder", dict(radius=0.95, depth=0.2, vertices=48), 1.62, pal[1]),
        ("Boton", "cube", dict(size=0.35), 1.85, pal[4]),
    ]
    reverse = bool(SPEC.get("reverse", False))
    objs = []
    for i, (name, kind, kw, z, color) in enumerate(parts):
        ob = primitive(kind, name, mat(name, color, roughness=0.4), location=(0, 0, z), **kw)
        assembled = (0, 0, z)
        exploded = (0, 0, z + i * 0.9)
        a, b = (exploded, assembled) if reverse else (assembled, exploded)
        if FRAMES > 1:
            ob.location = a
            ob.keyframe_insert("location", frame=max(1, int(FRAMES * 0.15)))
            ob.location = b
            ob.keyframe_insert("location", frame=max(2, int(FRAMES * 0.75)))
        else:
            ob.location = exploded
        objs.append(ob)
    lights(sc)
    camera(sc, (0, 0, 2.2), 9, 3.5, SPEC.get("camera", "orbit"))
    return {"parts": len(objs), "reverse": reverse}


def planet_system(sc):
    pal = SPEC.get("palette") or ["#DCE6EE", "#C98B5B", "#FFF4D6"]
    moon = primitive("uv_sphere", "Luna", mat("luna", pal[0], roughness=0.8), radius=1.6, location=(0, 0, 0), segments=64, ring_count=32)
    giant = primitive("uv_sphere", "Gigante", mat("gigante", pal[1], roughness=0.9), radius=5.5, location=(9, 14, 2.5), segments=64, ring_count=32)
    star = primitive("uv_sphere", "Estrella", mat("estrella", pal[2], emission=8.0), radius=0.6, location=(-14, 18, 6))
    if FRAMES > 1:
        moon.rotation_euler = (math.radians(8), 0, 0)
        moon.keyframe_insert("rotation_euler", frame=1)
        moon.rotation_euler = (math.radians(8), 0, math.radians(70))
        moon.keyframe_insert("rotation_euler", frame=FRAMES)
        giant.keyframe_insert("location", frame=1)
        giant.location = (6.5, 14, 2.5)
        giant.keyframe_insert("location", frame=FRAMES)
    lights(sc, sun_energy=4.0)
    camera(sc, (0, 0, 0), 7.5, 1.2, SPEC.get("camera", "dolly"))
    return {"bodies": 3, "label": "Recreación ilustrativa, no a escala"}


def main():
    sc = setup()
    builder = {"voxel_build": voxel_build, "orbit_object": orbit_object, "exploded_view": exploded_view, "planet_system": planet_system}[SCENE_KIND]
    info = builder(sc)
    os.makedirs(OUT, exist_ok=True)
    if FRAMES > 1:
        sc.render.filepath = os.path.join(OUT, "frame_")
        bpy.ops.render.render(animation=True)
    else:
        sc.render.filepath = os.path.join(OUT, "still.png")
        bpy.ops.render.render(write_still=True)
    animated = [o.name for o in bpy.data.objects if o.animation_data and o.animation_data.action and o.type in ("MESH",)]
    cam_animated = any(o.animation_data and o.animation_data.action for o in bpy.data.objects if o.name in ("Pivot", "Camera"))
    result = {"scene": SCENE_KIND, "engine": sc.render.engine, "frames": FRAMES, "width": sc.render.resolution_x,
              "height": sc.render.resolution_y, "fps": sc.render.fps, "objects": len([o for o in bpy.data.objects if o.type == "MESH"]),
              "animated_mesh_objects": len(animated), "camera_animated": cam_animated, "blender": bpy.app.version_string, **info}
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)


main()
