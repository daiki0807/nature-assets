import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Euler, noise

OUT_DIR = "/home/antigravity/nature-assets"
MODEL_DIR = os.path.join(OUT_DIR, "models")
TEX_DIR = os.path.join(OUT_DIR, "blender", "textures")
BLEND_PATH = os.path.join(OUT_DIR, "blender", "nature_assets_pack.blend")
RENDER_PATH = os.path.join(OUT_DIR, "blender", "nature_cycles_showcase.png")
CLOSEUP_PATH = os.path.join(OUT_DIR, "blender", "nature_cycles_closeup.png")

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_solid_pbr_material(name, base_color, roughness=0.75, metallic=0.0, use_vcol=True, bump_scale=28.0, bump_strength=0.35):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (500, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (200, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if use_vcol:
        vcol = nodes.new("ShaderNodeVertexColor")
        vcol.layer_name = "Color"
        vcol.location = (-220, 120)
        links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)

    if bump_strength > 0.0:
        tex_coord = nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-500, -180)
        n_node = nodes.new("ShaderNodeTexNoise")
        n_node.location = (-280, -180)
        n_node.inputs["Scale"].default_value = bump_scale
        n_node.inputs["Detail"].default_value = 9.0
        n_node.inputs["Roughness"].default_value = 0.68
        bump = nodes.new("ShaderNodeBump")
        bump.location = (-40, -180)
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.025
        links.new(tex_coord.outputs["Object"], n_node.inputs["Vector"])
        links.new(n_node.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_botanical_alpha_material(name, albedo_file, normal_file, roughness=0.52, subsurface=0.25, tint_with_vcol=True):
    """
    Creates a glTF-2.0-compatible PBR botanical sprig material with:
    - 512x512 RGBA alpha-cutout Image Texture (veined leaves / 5-petal sakura / cedar fronds)
    - Optional subtle Vertex Color shading tint (sunlit top vs shaded interior)
    - 512x512 Tangent-Space Normal Map for crisp leaf vein relief
    - Subsurface scattering for translucent sunlit leaves & petals in Cycles
    """
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.blend_method = "CLIP"
    mat.alpha_threshold = 0.42
    mat.use_backface_culling = False

    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (560, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (220, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    if subsurface > 0.0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.03
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Albedo + Alpha PNG texture
    tex_albedo = nodes.new("ShaderNodeTexImage")
    tex_albedo.location = (-380, 180)
    img_a = bpy.data.images.load(os.path.join(TEX_DIR, albedo_file), check_existing=True)
    img_a.colorspace_settings.name = "sRGB"
    img_a.pack()
    tex_albedo.image = img_a

    if tint_with_vcol:
        vcol = nodes.new("ShaderNodeVertexColor")
        vcol.layer_name = "Color"
        vcol.location = (-380, -20)
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.location = (-60, 140)
        links.new(tex_albedo.outputs["Color"], mix.inputs["A"])
        links.new(vcol.outputs["Color"], mix.inputs["B"])
        links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        links.new(tex_albedo.outputs["Color"], bsdf.inputs["Base Color"])

    links.new(tex_albedo.outputs["Alpha"], bsdf.inputs["Alpha"])

    # Tangent-space Normal Map PNG texture
    tex_norm = nodes.new("ShaderNodeTexImage")
    tex_norm.location = (-380, -260)
    img_n = bpy.data.images.load(os.path.join(TEX_DIR, normal_file), check_existing=True)
    img_n.colorspace_settings.name = "Non-Color"
    img_n.pack()
    tex_norm.image = img_n

    nmap = nodes.new("ShaderNodeNormalMap")
    nmap.location = (-60, -260)
    nmap.inputs["Strength"].default_value = 1.15
    links.new(tex_norm.outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_textured_wood_material(name, albedo_file, normal_file, roughness=0.88, normal_strength=1.25):
    """Creates a glTF-2.0-native UV-mapped wood bark / bamboo culm PBR material (never turns white in Three.js/Unity)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (200, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_a = nodes.new("ShaderNodeTexImage")
    tex_a.location = (-260, 180)
    img_a = bpy.data.images.load(os.path.join(TEX_DIR, albedo_file), check_existing=True)
    img_a.colorspace_settings.name = "sRGB"
    img_a.pack()
    tex_a.image = img_a
    links.new(tex_a.outputs["Color"], bsdf.inputs["Base Color"])

    tex_n = nodes.new("ShaderNodeTexImage")
    tex_n.location = (-360, -180)
    img_n = bpy.data.images.load(os.path.join(TEX_DIR, normal_file), check_existing=True)
    img_n.colorspace_settings.name = "Non-Color"
    img_n.pack()
    tex_n.image = img_n

    nm = nodes.new("ShaderNodeNormalMap")
    nm.location = (-60, -180)
    nm.inputs["Strength"].default_value = normal_strength
    links.new(tex_n.outputs["Color"], nm.inputs["Color"])
    links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def create_materials():
    return {
        "bark_broadleaf": make_textured_wood_material("Mat_Bark_Broadleaf", "bark_broadleaf_albedo.png", "bark_broadleaf_normal.png", roughness=0.90, normal_strength=1.35),
        "bark_cedar": make_textured_wood_material("Mat_Bark_Cedar", "bark_cedar_albedo.png", "bark_cedar_normal.png", roughness=0.90, normal_strength=1.40),
        "bark_sakura": make_textured_wood_material("Mat_Bark_Sakura", "bark_sakura_albedo.png", "bark_sakura_normal.png", roughness=0.82, normal_strength=1.25),
        "bamboo_culm": make_textured_wood_material("Mat_Bamboo_Culm", "bamboo_culm_albedo.png", "bamboo_culm_normal.png", roughness=0.34, normal_strength=0.95),
        "granite_moss": make_solid_pbr_material("Mat_Granite_Moss", (0.36, 0.38, 0.39), roughness=0.88, bump_scale=22.0, bump_strength=0.65),
        # High-detail alpha-cutout botanical sprig materials!
        "foliage_broadleaf": make_botanical_alpha_material("Mat_Foliage_Broadleaf", "broadleaf_sprig_albedo.png", "broadleaf_sprig_normal.png", roughness=0.48, subsurface=0.28, tint_with_vcol=True),
        "foliage_cedar": make_botanical_alpha_material("Mat_Foliage_Cedar", "cedar_frond_albedo.png", "cedar_frond_normal.png", roughness=0.62, subsurface=0.20, tint_with_vcol=True),
        "foliage_sakura": make_botanical_alpha_material("Mat_Foliage_Sakura", "sakura_sprig_albedo.png", "sakura_sprig_normal.png", roughness=0.46, subsurface=0.38, tint_with_vcol=True),
        "foliage_bamboo": make_botanical_alpha_material("Mat_Foliage_Bamboo", "bamboo_fan_albedo.png", "bamboo_fan_normal.png", roughness=0.42, subsurface=0.30, tint_with_vcol=True),
        "hydrangea_bloom": make_botanical_alpha_material("Mat_Hydrangea_Bloom", "hydrangea_floret_albedo.png", "hydrangea_floret_normal.png", roughness=0.50, subsurface=0.32, tint_with_vcol=True),
    }


def add_tapered_tube(bm, color_layer, pts, r0, r1, segs=8, base_col=(0.2, 0.15, 0.1), noise_amp=0.08, flare=False):
    uv_layer = bm.loops.layers.uv.verify()
    rings = []
    n_pts = len(pts)
    cum_len = 0.0
    for i, p in enumerate(pts):
        if i > 0:
            cum_len += (pts[i] - pts[i - 1]).length
        t = i / max(1, n_pts - 1)
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == n_pts - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()

        up = Vector((0, 0, 1)) if abs(tangent.z) < 0.92 else Vector((1, 0, 0))
        binorm = tangent.cross(up).normalized()
        norm = binorm.cross(tangent).normalized()

        r = r0 * (1.0 - t) + r1 * t
        if flare and t < 0.22:
            r *= 1.0 + ((1.0 - t / 0.22) ** 2) * 0.48

        ring = []
        for s in range(segs):
            a = (s / segs) * math.tau
            dir_v = norm * math.cos(a) + binorm * math.sin(a)
            n_val = noise.noise(p * 2.2 + dir_v * 1.5)
            local_r = r * (1.0 + n_val * noise_amp)
            v = bm.verts.new(p + dir_v * local_r)
            ring.append(v)
        rings.append((ring, cum_len * 0.55))

    for i in range(len(rings) - 1):
        r_a, v_a = rings[i]
        r_b, v_b = rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            u0 = s / segs
            u1 = (s + 1) / segs
            f = bm.faces.new((r_a[s], r_a[sn], r_b[sn], r_b[s]))
            f.smooth = True
            uvs = ((u0, v_a), (u1, v_a), (u1, v_b), (u0, v_b))
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
                vp = loop.vert.co
                nv = noise.noise(vp * 3.8) * 0.18
                ao = min(1.0, 0.72 + vp.z * 0.14)
                c = (
                    max(0.02, min(1.0, (base_col[0] + nv * 0.25) * ao)),
                    max(0.02, min(1.0, (base_col[1] + nv * 0.22) * ao)),
                    max(0.02, min(1.0, (base_col[2] + nv * 0.18) * ao)),
                    1.0,
                )
                loop[color_layer] = c

    if len(rings) > 0:
        tip_ring, v_tip = rings[-1]
        if len(tip_ring) >= 3:
            f = bm.faces.new(tip_ring)
            f.smooth = True
            for loop in f.loops:
                loop[uv_layer].uv = (0.5, v_tip)
                loop[color_layer] = (*base_col, 1.0)


def add_curved_sprig_card(bm, uv_layer, color_layer, origin, rot_mat, length, width, col_rgba=(1, 1, 1, 1), arch=0.16):
    """
    Appends a gently curved 2x2 UV-mapped botanical sprig card (9 verts, 4 quads)
    so the 512x512 alpha-cutout leaf/flower sprig bends organically in 3D.
    """
    grid = []
    for iy in range(3):
        v_uv = iy / 2.0  # 0 (stem base) -> 1 (sprig tip)
        row = []
        for ix in range(3):
            u_uv = ix / 2.0  # 0 (left) -> 1 (right)
            lx = (u_uv - 0.5) * width
            ly = v_uv * length
            # Gentle cup across width + natural downward droop toward tip
            lz = (math.sin(v_uv * math.pi) * arch * length) - (abs(u_uv - 0.5) * 0.18 * width)
            vert = bm.verts.new(origin + rot_mat @ Vector((lx, ly, lz)))
            row.append((vert, (u_uv, v_uv)))
        grid.append(row)

    for iy in range(2):
        for ix in range(2):
            v00, uv00 = grid[iy][ix]
            v10, uv10 = grid[iy][ix + 1]
            v11, uv11 = grid[iy + 1][ix + 1]
            v01, uv01 = grid[iy + 1][ix]
            try:
                f = bm.faces.new((v00, v10, v11, v01))
                f.smooth = True
                uvs = (uv00, uv10, uv11, uv01)
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv
                    loop[color_layer] = col_rgba
            except ValueError:
                pass


def finish_mesh_obj(name, bm, mat, parent_col):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    parent_col.objects.link(obj)
    return obj


# ==============================================================================
# 1. BROADLEAF TREE (クスノキ・広葉樹 — 7-leaf veined sprigs!)
# ==============================================================================
def build_broadleaf_tree(mats, col):
    rng = random.Random(101)
    bm_wood = bmesh.new()
    cl_wood = bm_wood.loops.layers.color.new("Color")

    trunk_pts = [
        Vector((0, 0, 0)),
        Vector((0.08, -0.05, 1.1)),
        Vector((-0.06, 0.07, 2.3)),
        Vector((0.04, 0.02, 3.6)),
        Vector((0.0, 0.0, 4.7)),
    ]
    add_tapered_tube(bm_wood, cl_wood, trunk_pts, 0.42, 0.16, segs=12, base_col=(0.24, 0.18, 0.12), noise_amp=0.12, flare=True)

    for i in range(6):
        a = (i / 6) * math.tau + rng.uniform(-0.15, 0.15)
        r_pts = [
            Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, 0.65)),
            Vector((math.cos(a) * 0.58, math.sin(a) * 0.58, 0.22)),
            Vector((math.cos(a) * 1.05, math.sin(a) * 1.05, -0.02)),
        ]
        add_tapered_tube(bm_wood, cl_wood, r_pts, 0.17, 0.03, segs=7, base_col=(0.20, 0.16, 0.10), noise_amp=0.14)

    leaf_anchors = []
    for i in range(7):
        a = (i / 7) * math.tau + rng.uniform(-0.22, 0.22)
        start = Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, rng.uniform(2.8, 4.3)))
        reach = rng.uniform(2.0, 2.8)
        rise = rng.uniform(1.8, 2.9)
        mid = start + Vector((math.cos(a) * reach * 0.5, math.sin(a) * reach * 0.5, rise * 0.55 + 0.2))
        end = start + Vector((math.cos(a) * reach, math.sin(a) * reach, rise))
        add_tapered_tube(bm_wood, cl_wood, [start, mid, end], 0.17, 0.055, segs=8, base_col=(0.23, 0.17, 0.12), noise_amp=0.10)
        leaf_anchors.append((end, 1.15))

        for _ in range(4):
            b_start = start.lerp(end, rng.uniform(0.45, 0.95))
            b_ang = a + rng.uniform(-1.05, 1.05)
            b_len = rng.uniform(0.95, 1.55)
            b_end = b_start + Vector((math.cos(b_ang) * b_len, math.sin(b_ang) * b_len, rng.uniform(0.45, 1.25)))
            add_tapered_tube(bm_wood, cl_wood, [b_start, b_start.lerp(b_end, 0.5) + Vector((0, 0, 0.15)), b_end], 0.065, 0.018, segs=6, base_col=(0.22, 0.16, 0.11), noise_amp=0.08)
            leaf_anchors.append((b_end, 0.88))

    leaf_anchors.append((Vector((0, 0, 6.7)), 1.35))
    leaf_anchors.append((Vector((0.5, -0.4, 7.2)), 1.0))
    trunk_obj = finish_mesh_obj("Broadleaf_Wood", bm_wood, mats["bark_broadleaf"], col)

    bm_leaf = bmesh.new()
    uv_leaf = bm_leaf.loops.layers.uv.new("UVMap")
    cl_leaf = bm_leaf.loops.layers.color.new("Color")

    for center, rad in leaf_anchors:
        count = int(rad * 28)  # each sprig holds 7 detailed veined leaves -> ~7,000+ leaves!
        for _ in range(count):
            u = rng.uniform(0, math.tau)
            v = rng.uniform(-1, 1)
            rr = rad * (rng.random() ** 0.45)
            s = math.sqrt(max(0.0, 1.0 - v * v))
            pos = center + Vector((math.cos(u) * s * rr, math.sin(u) * s * rr, v * rr * 0.72))
            rot = Euler((rng.uniform(-1.05, 1.05), rng.uniform(-1.05, 1.05), rng.uniform(0, math.tau))).to_matrix()

            sun = max(0.0, min(1.0, (pos.z - 4.0) / 3.8))
            shade = 0.62 + sun * 0.42 + rng.uniform(-0.08, 0.08)
            col_rgba = (min(1.0, shade * 0.95), min(1.0, shade * 1.05), min(1.0, shade * 0.88), 1.0)
            sz = rng.uniform(0.75, 1.15)
            add_curved_sprig_card(bm_leaf, uv_leaf, cl_leaf, pos, rot, sz, sz * 0.92, col_rgba, arch=0.18)

    leaf_obj = finish_mesh_obj("Broadleaf_Foliage", bm_leaf, mats["foliage_broadleaf"], col)
    return [trunk_obj, leaf_obj]


# ==============================================================================
# 2. JAPANESE CEDAR / SUGI (日本の杉 — feathery needle fronds!)
# ==============================================================================
def build_cedar_tree(mats, col):
    rng = random.Random(202)
    bm_wood = bmesh.new()
    cl_wood = bm_wood.loops.layers.color.new("Color")

    trunk_pts = [
        Vector((0, 0, 0)),
        Vector((0.03, -0.02, 2.8)),
        Vector((-0.02, 0.03, 6.2)),
        Vector((0.01, -0.01, 9.2)),
        Vector((0.0, 0.0, 10.6)),
    ]
    add_tapered_tube(bm_wood, cl_wood, trunk_pts, 0.34, 0.045, segs=12, base_col=(0.27, 0.14, 0.09), noise_amp=0.11, flare=True)

    bm_leaf = bmesh.new()
    uv_leaf = bm_leaf.loops.layers.uv.new("UVMap")
    cl_leaf = bm_leaf.loops.layers.color.new("Color")

    whorls = 14
    for w in range(whorls):
        t = w / (whorls - 1)
        z = 2.3 + t * 8.1
        max_r = (1.0 - t) ** 0.85 * 2.15 + 0.25
        n_branches = max(4, int(9 - t * 4))
        for b in range(n_branches):
            a = (b / n_branches) * math.tau + w * 0.72 + rng.uniform(-0.18, 0.18)
            blen = max_r * rng.uniform(0.82, 1.12)
            p0 = Vector((0, 0, z))
            p1 = Vector((math.cos(a) * blen * 0.55, math.sin(a) * blen * 0.55, z - blen * 0.14))
            p2 = Vector((math.cos(a) * blen, math.sin(a) * blen, z - blen * 0.22 + 0.08))
            add_tapered_tube(bm_wood, cl_wood, [p0, p1, p2], 0.045 * (1.0 - t * 0.5), 0.01, segs=5, base_col=(0.24, 0.13, 0.08), noise_amp=0.05)

            spray_steps = max(3, int(blen * 2.6))
            for s in range(spray_steps):
                st = 0.20 + (s / max(1, spray_steps - 1)) * 0.80
                sp = p0.lerp(p2, st) + Vector((0, 0, -0.05 * math.sin(st * math.pi)))
                for side in (-1, 1):
                    ang_s = a + side * rng.uniform(0.35, 0.85)
                    pitch = rng.uniform(-0.32, 0.18)
                    rot = Euler((pitch, rng.uniform(-0.22, 0.22), ang_s - math.pi / 2)).to_matrix()
                    shade = 0.65 + t * 0.35 + rng.uniform(-0.08, 0.08)
                    col_rgba = (min(1.0, shade * 0.92), min(1.0, shade * 1.04), min(1.0, shade * 0.90), 1.0)
                    sz = rng.uniform(0.85, 1.25) * (1.0 - t * 0.38)
                    add_curved_sprig_card(bm_leaf, uv_leaf, cl_leaf, sp, rot, sz, sz * 0.82, col_rgba, arch=0.22)

    for k in range(10):
        a = (k / 10) * math.tau
        rot = Euler((rng.uniform(0.2, 0.55), 0, a)).to_matrix()
        add_curved_sprig_card(bm_leaf, uv_leaf, cl_leaf, Vector((0, 0, 10.35 + rng.uniform(-0.2, 0.4))), rot, 0.72, 0.58, (0.95, 1.0, 0.92, 1.0), arch=0.14)

    wood_obj = finish_mesh_obj("Cedar_Wood", bm_wood, mats["bark_cedar"], col)
    leaf_obj = finish_mesh_obj("Cedar_Needles", bm_leaf, mats["foliage_cedar"], col)
    return [wood_obj, leaf_obj]


# ==============================================================================
# 3. SAKURA CHERRY BLOSSOM TREE (満開の桜 — 5-petal notched cherry blossom sprigs!)
# ==============================================================================
def build_sakura_tree(mats, col):
    rng = random.Random(303)
    bm_wood = bmesh.new()
    cl_wood = bm_wood.loops.layers.color.new("Color")

    trunk_pts = [
        Vector((0, 0, 0)),
        Vector((0.15, 0.06, 0.9)),
        Vector((0.24, 0.04, 1.85)),
        Vector((0.12, -0.05, 2.75)),
    ]
    add_tapered_tube(bm_wood, cl_wood, trunk_pts, 0.38, 0.20, segs=12, base_col=(0.18, 0.12, 0.11), noise_amp=0.10, flare=True)

    blossom_anchors = []
    for i in range(6):
        a = (i / 6) * math.tau + rng.uniform(-0.25, 0.25)
        start = Vector((0.14, 0.0, rng.uniform(2.1, 2.7)))
        reach = rng.uniform(2.1, 3.0)
        rise = rng.uniform(1.4, 2.5)
        mid = start + Vector((math.cos(a) * reach * 0.52, math.sin(a) * reach * 0.52, rise * 0.65))
        end = start + Vector((math.cos(a) * reach, math.sin(a) * reach, rise))
        add_tapered_tube(bm_wood, cl_wood, [start, mid, end], 0.16, 0.045, segs=8, base_col=(0.17, 0.11, 0.10), noise_amp=0.09)
        blossom_anchors.append((end, 1.15))

        for _ in range(4):
            b_start = start.lerp(end, rng.uniform(0.4, 0.95))
            b_ang = a + rng.uniform(-1.1, 1.1)
            b_len = rng.uniform(0.85, 1.45)
            b_end = b_start + Vector((math.cos(b_ang) * b_len, math.sin(b_ang) * b_len, rng.uniform(0.3, 1.1)))
            add_tapered_tube(bm_wood, cl_wood, [b_start, b_start.lerp(b_end, 0.5) + Vector((0, 0, 0.12)), b_end], 0.055, 0.015, segs=6, base_col=(0.16, 0.10, 0.10), noise_amp=0.06)
            blossom_anchors.append((b_end, 0.85))

    blossom_anchors.append((Vector((0.0, 0.0, 5.2)), 1.35))
    wood_obj = finish_mesh_obj("Sakura_Wood", bm_wood, mats["bark_sakura"], col)

    bm_petals = bmesh.new()
    uv_petals = bm_petals.loops.layers.uv.new("UVMap")
    cl_petals = bm_petals.loops.layers.color.new("Color")

    for center, rad in blossom_anchors:
        count = int(rad * 32)  # each sprig has 6 full 5-petal sakura blossoms -> ~6,500+ flowers!
        for _ in range(count):
            u = rng.uniform(0, math.tau)
            v = rng.uniform(-1, 1)
            rr = rad * (rng.random() ** 0.45)
            s = math.sqrt(max(0.0, 1.0 - v * v))
            pos = center + Vector((math.cos(u) * s * rr, math.sin(u) * s * rr, v * rr * 0.62))
            rot = Euler((rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(0, math.tau))).to_matrix()

            sun = max(0.0, min(1.0, (pos.z - 3.0) / 3.2))
            col_rgba = (
                min(1.0, 0.90 + sun * 0.10),
                min(1.0, 0.78 + sun * 0.20 + rng.uniform(-0.04, 0.04)),
                min(1.0, 0.84 + sun * 0.16 + rng.uniform(-0.04, 0.04)),
                1.0,
            )
            sz = rng.uniform(0.62, 0.95)
            add_curved_sprig_card(bm_petals, uv_petals, cl_petals, pos, rot, sz, sz, col_rgba, arch=0.16)

    # Fallen sakura blossom sprigs scattered gently on the ground
    for _ in range(28):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.5, 2.7)
        pos = Vector((math.cos(a) * d, math.sin(a) * d, 0.02))
        rot = Euler((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rng.uniform(0, math.tau))).to_matrix()
        add_curved_sprig_card(bm_petals, uv_petals, cl_petals, pos, rot, 0.26, 0.26, (1.0, 0.92, 0.96, 1.0), arch=0.04)

    petal_obj = finish_mesh_obj("Sakura_Blossoms", bm_petals, mats["foliage_sakura"], col)
    return [wood_obj, petal_obj]


# ==============================================================================
# 4. BAMBOO GROVE (竹林クラスター — 7-blade slender bamboo fans!)
# ==============================================================================
def build_bamboo_grove(mats, col):
    rng = random.Random(404)
    bm_culm = bmesh.new()
    cl_culm = bm_culm.loops.layers.color.new("Color")
    bm_leaf = bmesh.new()
    uv_leaf = bm_leaf.loops.layers.uv.new("UVMap")
    cl_leaf = bm_leaf.loops.layers.color.new("Color")

    stalks = [
        (0.0, 0.0, 7.5, 0.068, 0.35, 0.15),
        (0.52, 0.28, 6.8, 0.058, 0.48, 0.26),
        (-0.48, 0.36, 7.2, 0.062, -0.40, 0.24),
        (0.22, -0.52, 6.3, 0.054, 0.20, -0.42),
        (-0.56, -0.42, 7.0, 0.060, -0.36, -0.32),
        (0.80, -0.22, 5.6, 0.048, 0.52, -0.18),
        (-0.18, 0.76, 5.9, 0.050, -0.16, 0.48),
        (0.42, 0.78, 6.4, 0.052, 0.32, 0.44),
    ]

    for sx, sy, h, rad, lx, ly in stalks:
        segs_z = 12
        pts = [Vector((sx + lx * (i / segs_z) ** 2, sy + ly * (i / segs_z) ** 2, h * (i / segs_z))) for i in range(segs_z + 1)]
        add_tapered_tube(bm_culm, cl_culm, pts, rad, rad * 0.4, segs=10, base_col=(0.20, 0.38, 0.12), noise_amp=0.03)

        for i in range(1, segs_z):
            t = i / segs_z
            p = pts[i]
            r_n = rad * (1.0 - t * 0.6)
            add_tapered_tube(bm_culm, cl_culm, [p - Vector((0, 0, 0.015)), p + Vector((0, 0, 0.015))], r_n * 1.15, r_n * 1.15, segs=10, base_col=(0.38, 0.46, 0.22), noise_amp=0.01)

            if t >= 0.45:
                for _ in range(3):
                    a = rng.uniform(0, math.tau)
                    twig_end = p + Vector((math.cos(a) * rng.uniform(0.32, 0.62), math.sin(a) * rng.uniform(0.32, 0.62), rng.uniform(0.14, 0.36)))
                    add_tapered_tube(bm_culm, cl_culm, [p, twig_end], 0.008, 0.003, segs=4, base_col=(0.22, 0.38, 0.12), noise_amp=0.0)
                    rot = Euler((rng.uniform(-0.45, 0.25), rng.uniform(-0.25, 0.25), a - math.pi / 2)).to_matrix()
                    shade = 0.78 + rng.uniform(-0.10, 0.18)
                    sz = rng.uniform(0.72, 1.05)
                    add_curved_sprig_card(bm_leaf, uv_leaf, cl_leaf, p.lerp(twig_end, 0.65), rot, sz, sz * 0.9, (shade, min(1.0, shade * 1.05), shade * 0.9, 1.0), arch=0.26)

    culm_obj = finish_mesh_obj("Bamboo_Culms", bm_culm, mats["bamboo_culm"], col)
    leaf_obj = finish_mesh_obj("Bamboo_Leaves", bm_leaf, mats["foliage_bamboo"], col)
    return [culm_obj, leaf_obj]


# ==============================================================================
# 5. MOSSY GRANITE BOULDERS (苔むした巨石群 — smooth per-vertex moss blending!)
# ==============================================================================
def build_mossy_boulder(mats, col):
    rng = random.Random(505)
    bm_rock = bmesh.new()
    cl_rock = bm_rock.loops.layers.color.new("Color")

    rocks = [
        (Vector((-0.25, -0.1, 0.72)), 1.18, Vector((1.22, 1.05, 0.85)), 11.2),
        (Vector((0.98, 0.35, 0.48)), 0.80, Vector((1.15, 0.95, 0.76)), 23.7),
        (Vector((-1.08, 0.56, 0.36)), 0.64, Vector((1.18, 1.05, 0.72)), 37.4),
        (Vector((0.25, 0.88, 0.30)), 0.50, Vector((1.20, 0.90, 0.66)), 49.1),
    ]

    for center, rad, sc, seed in rocks:
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=4, radius=rad)
        for v in tmp.verts:
            d = v.co.normalized()
            n1 = noise.noise(d * 1.9 + Vector((seed, seed * 0.7, seed * 1.3)))
            n2 = abs(noise.noise(d * 4.5 + Vector((seed * 2.1, 0, seed)))) * -0.45
            n3 = noise.noise(d * 9.0 + Vector((0, seed, seed * 0.4))) * 0.12
            disp = 1.0 + n1 * 0.26 + n2 * 0.18 + n3
            v.co = Vector((v.co.x * disp * sc.x, v.co.y * disp * sc.y, v.co.z * disp * sc.z)) + center
            if v.co.z < 0.0:
                v.co.z *= 0.25

        tmp.normal_update()
        # Compute smooth per-vertex color (using vertex normal, NOT flat face normal!)
        vert_cols = {}
        vert_map = {}
        for v in tmp.verts:
            nv = bm_rock.verts.new(v.co)
            vert_map[v.index] = nv
            up_dot = v.normal.z
            mn = noise.noise(v.co * 2.6 + Vector((3.1, 1.7, 0.5)))
            moss_mask = max(0.0, min(1.0, (up_dot - 0.34 + mn * 0.32) * 2.2))
            grain = noise.noise(v.co * 14.0) * 0.07
            gr = (0.33 + grain, 0.34 + grain, 0.35 + grain)
            ms = (0.11 + grain * 0.5, 0.27 + grain * 0.7, 0.07 + grain * 0.4)
            vert_cols[v.index] = (
                gr[0] * (1.0 - moss_mask) + ms[0] * moss_mask,
                gr[1] * (1.0 - moss_mask) + ms[1] * moss_mask,
                gr[2] * (1.0 - moss_mask) + ms[2] * moss_mask,
                1.0,
            )

        for f in tmp.faces:
            nf = bm_rock.faces.new([vert_map[v.index] for v in f.verts])
            nf.smooth = True
            for loop, orig_v in zip(nf.loops, f.verts):
                loop[cl_rock] = vert_cols[orig_v.index]
        tmp.free()

    rock_obj = finish_mesh_obj("Boulder_GraniteMoss", bm_rock, mats["granite_moss"], col)

    # Detailed botanical fern sprigs growing from crevices
    bm_fern = bmesh.new()
    uv_fern = bm_fern.loops.layers.uv.new("UVMap")
    cl_fern = bm_fern.loops.layers.color.new("Color")
    tufts = [Vector((0.45, 0.58, 0.03)), Vector((-0.82, -0.48, 0.03)), Vector((0.86, -0.42, 0.03)), Vector((-0.45, 0.95, 0.03))]
    for tpos in tufts:
        for f_idx in range(4):
            a = (f_idx / 4) * math.tau + rng.uniform(-0.2, 0.2)
            rot = Euler((rng.uniform(0.45, 0.95), 0, a)).to_matrix()
            add_curved_sprig_card(bm_fern, uv_fern, cl_fern, tpos, rot, rng.uniform(0.55, 0.85), rng.uniform(0.42, 0.62), (0.85, 0.96, 0.82, 1.0), arch=0.28)

    fern_obj = finish_mesh_obj("Boulder_Ferns", bm_fern, mats["foliage_broadleaf"], col)
    return [rock_obj, fern_obj]


# ==============================================================================
# 6. HYDRANGEA SHRUB & WILD GRASS (紫陽花と草むら — detailed 4-petal floret bouquets!)
# ==============================================================================
def build_hydrangea_bush(mats, col):
    rng = random.Random(606)
    bm_wood = bmesh.new()
    cl_wood = bm_wood.loops.layers.color.new("Color")
    bm_leaf = bmesh.new()
    uv_leaf = bm_leaf.loops.layers.uv.new("UVMap")
    cl_leaf = bm_leaf.loops.layers.color.new("Color")
    bm_bloom = bmesh.new()
    uv_bloom = bm_bloom.loops.layers.uv.new("UVMap")
    cl_bloom = bm_bloom.loops.layers.color.new("Color")

    bloom_centers = []
    for i in range(12):
        a = (i / 12) * math.tau + rng.uniform(-0.2, 0.2)
        reach = rng.uniform(0.35, 0.88)
        h = rng.uniform(0.65, 1.18)
        p0 = Vector((0, 0, 0.02))
        p1 = Vector((math.cos(a) * reach * 0.45, math.sin(a) * reach * 0.45, h * 0.55))
        p2 = Vector((math.cos(a) * reach, math.sin(a) * reach, h))
        add_tapered_tube(bm_wood, cl_wood, [p0, p1, p2], 0.026, 0.010, segs=6, base_col=(0.24, 0.18, 0.12), noise_amp=0.05)

        if i < 9:
            bloom_centers.append((p2 + Vector((0, 0, 0.06)), i % 2 == 0))

        # Lush dark-green veined leaf sprigs
        for _ in range(9):
            lp = p0.lerp(p2, rng.uniform(0.22, 0.90)) + Vector((rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18), rng.uniform(-0.10, 0.10)))
            rot = Euler((rng.uniform(-0.65, 0.75), rng.uniform(-0.65, 0.65), rng.uniform(0, math.tau))).to_matrix()
            shade = 0.72 + rng.uniform(-0.10, 0.16)
            add_curved_sprig_card(bm_leaf, uv_leaf, cl_leaf, lp, rot, rng.uniform(0.45, 0.68), rng.uniform(0.40, 0.60), (shade * 0.88, shade, shade * 0.85, 1.0), arch=0.20)

    # 9 Dense spherical hydrangea flower heads made of multi-floret 4-petal botanical cards
    for bcenter, is_violet in bloom_centers:
        brad = rng.uniform(0.16, 0.22)
        for _ in range(14):
            u = rng.uniform(0, math.tau)
            v = rng.uniform(-0.5, 1.0)
            s = math.sqrt(max(0.0, 1.0 - v * v))
            pos = bcenter + Vector((math.cos(u) * s * brad, math.sin(u) * s * brad, v * brad * 0.85))
            rot = Euler((rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(0, math.tau))).to_matrix()
            if is_violet:
                col_rgba = (0.64 + rng.uniform(-0.08, 0.12), 0.50 + rng.uniform(-0.06, 0.10), 0.96, 1.0)
            else:
                col_rgba = (0.36 + rng.uniform(-0.06, 0.10), 0.62 + rng.uniform(-0.06, 0.12), 0.98, 1.0)
            add_curved_sprig_card(bm_bloom, uv_bloom, cl_bloom, pos, rot, rng.uniform(0.24, 0.34), rng.uniform(0.24, 0.34), col_rgba, arch=0.14)

    wood_obj = finish_mesh_obj("Hydrangea_Stems", bm_wood, mats["bark_broadleaf"], col)
    leaf_obj = finish_mesh_obj("Hydrangea_Leaves", bm_leaf, mats["foliage_broadleaf"], col)
    bloom_obj = finish_mesh_obj("Hydrangea_Blooms", bm_bloom, mats["hydrangea_bloom"], col)
    return [wood_obj, leaf_obj, bloom_obj]


def export_objects_glb(objs, filepath):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
    )


def setup_cycles_showcase(all_groups):
    offsets = {
        "cedar": Vector((-7.2, 1.6, 0)),
        "broadleaf": Vector((-2.6, 0.4, 0)),
        "sakura": Vector((2.8, 0.2, 0)),
        "bamboo": Vector((7.0, 1.2, 0)),
        "boulder": Vector((-1.4, -3.2, 0)),
        "hydrangea": Vector((2.2, -3.4, 0)),
    }
    for key, objs in all_groups.items():
        off = offsets[key]
        for o in objs:
            o.location += off

    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=45.0, fill_type="NGON", location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Showcase_Ground"
    gmat = make_solid_pbr_material("Mat_Showcase_Ground", (0.16, 0.22, 0.11), roughness=0.95, use_vcol=False, bump_scale=4.5, bump_strength=0.45)
    ground.data.materials.append(gmat)

    world = bpy.data.worlds.new("NatureWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    w_out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.65
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_elevation = math.radians(24.0)
    sky.sun_rotation = math.radians(132.0)
    sky.air_density = 1.3
    sky.dust_density = 1.4
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], w_out.inputs["Surface"])

    # Camera 1: Wide 6-asset showcase
    cam_data = bpy.data.cameras.new("ShowcaseCam")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("ShowcaseCam", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector((0.4, -17.5, 5.2))
    cam_obj.rotation_euler = (Vector((0.0, 0.5, 3.2)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj

    # Camera 2: Close-up on Sakura blossoms, Broadleaf veined leaves, Hydrangea florets & Mossy Boulder
    cam2_data = bpy.data.cameras.new("CloseupCam")
    cam2_data.lens = 58.0
    cam2_obj = bpy.data.objects.new("CloseupCam", cam2_data)
    bpy.context.scene.collection.objects.link(cam2_obj)
    cam2_obj.location = Vector((0.9, -8.8, 3.2))
    cam2_obj.rotation_euler = (Vector((1.3, -1.0, 2.5)) - cam2_obj.location).to_track_quat("-Z", "Y").to_euler()

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 18  # Prevent dark alpha overlap in dense foliage!
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    scene.view_settings.exposure = 0.0

    return cam_obj, cam2_obj


def main():
    clear_scene()
    mats = create_materials()
    root_col = bpy.context.scene.collection

    builders = [
        ("broadleaf", "nature_broadleaf_tree.glb", build_broadleaf_tree),
        ("cedar", "nature_cedar_tree.glb", build_cedar_tree),
        ("sakura", "nature_sakura_tree.glb", build_sakura_tree),
        ("bamboo", "nature_bamboo_grove.glb", build_bamboo_grove),
        ("boulder", "nature_mossy_boulder.glb", build_mossy_boulder),
        ("hydrangea", "nature_hydrangea_bush.glb", build_hydrangea_bush),
    ]

    all_groups = {}
    for key, glb_name, fn in builders:
        objs = fn(mats, root_col)
        all_groups[key] = objs
        glb_path = os.path.join(MODEL_DIR, glb_name)
        export_objects_glb(objs, glb_path)
        print(f"[EXPORTED] {glb_name} ({os.path.getsize(glb_path) / 1024.0:.1f} KB)")

    cam_wide, cam_close = setup_cycles_showcase(all_groups)

    all_asset_objs = [o for objs in all_groups.values() for o in objs]
    pack_glb = os.path.join(MODEL_DIR, "nature_forest_pack_6.glb")
    export_objects_glb(all_asset_objs, pack_glb)
    print(f"[EXPORTED] nature_forest_pack_6.glb ({os.path.getsize(pack_glb) / 1024.0:.1f} KB)")

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"[SAVED] {BLEND_PATH}")

    if not os.environ.get("SKIP_CYCLES"):
        # Render wide showcase
        bpy.context.scene.camera = cam_wide
        bpy.context.scene.render.filepath = RENDER_PATH
        bpy.ops.render.render(write_still=True)
        print(f"[RENDERED] {RENDER_PATH}")

        # Render close-up of petals & veined leaves
        bpy.context.scene.camera = cam_close
        bpy.context.scene.render.filepath = CLOSEUP_PATH
        bpy.ops.render.render(write_still=True)
        print(f"[RENDERED] {CLOSEUP_PATH}")


if __name__ == "__main__":
    main()
