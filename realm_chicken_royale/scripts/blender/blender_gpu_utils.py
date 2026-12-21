import math
import os
import tempfile
import bpy


def get_temp_dir(subdir="rcr_blender_tmp"):
    """Return a clean R4-safe temp directory inside %TEMP% for intermediate .blend and preview PNGs."""
    d = os.path.join(tempfile.gettempdir(), subdir)
    os.makedirs(d, exist_ok=True)
    return d


def srgb_to_lin(col):
    return tuple((v / 12.92) if v <= 0.04045 else (((v + 0.055) / 1.055) ** 2.4) for v in col)


def make_ghibli_mat(
    name,
    base_srgb,
    roughness=0.62,
    metallic=0.0,
    spec=0.25,
    coat=0.0,
    emission_srgb=None,
    emission_strength=0.0,
    double_sided=False,
    reuse=False,
):
    """
    Create a Studio Ghibli painterly Principled BSDF material:
      - Warm matte-to-satin surface response (avoid harsh mirror chrome metallic > 0.68)
      - Soft specular IOR level so cloth/wood/plaster feel hand-painted
    """
    if reuse and name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    if double_sided:
        mat.use_backface_culling = False
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return mat
    r, g, b = srgb_to_lin(base_srgb)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = max(0.06, min(0.95, roughness))
    bsdf.inputs["Metallic"].default_value = max(0.0, min(0.75, metallic))
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.16
    if emission_srgb is not None and emission_strength > 0.0:
        er, eg, eb = srgb_to_lin(emission_srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_packed_image_mat(
    name,
    width,
    height,
    pixel_fn,
    roughness=0.64,
    metallic=0.0,
    spec=0.24,
    double_sided=False,
):
    """Generate a packed PNG texture in %TEMP% and bind it to a Principled BSDF material."""
    img = bpy.data.images.new(name + "_Img", width=width, height=height, alpha=False)
    pixels = [0.0] * (width * height * 4)
    for py in range(height):
        v = py / float(max(1, height - 1))
        for px in range(width):
            u = px / float(max(1, width - 1))
            r, g, b = pixel_fn(u, v)
            idx = (py * width + px) * 4
            pixels[idx] = r
            pixels[idx + 1] = g
            pixels[idx + 2] = b
            pixels[idx + 3] = 1.0
    img.pixels.foreach_set(pixels)
    tmp_path = os.path.join(get_temp_dir(), f"{name}_packed.png")
    img.filepath_raw = tmp_path
    img.file_format = "PNG"
    img.save()
    img.pack()

    mat = bpy.data.materials.new(name=name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    if double_sided:
        mat.use_backface_culling = False
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is not None:
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def enable_optix_gpu(scene=None, samples=64, use_denoising=True):
    """Enable NVIDIA RTX OptiX GPU (with CUDA -> CPU fallback) for Cycles in Blender 5.3."""
    if scene is None:
        scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    if hasattr(scene.cycles, "use_adaptive_sampling"):
        scene.cycles.use_adaptive_sampling = True
    if hasattr(scene.cycles, "use_denoising"):
        scene.cycles.use_denoising = use_denoising

    device_used = "CPU"
    try:
        cprefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA"):
            try:
                cprefs.compute_device_type = backend
                cprefs.get_devices()
                gpu_devs = [d for d in cprefs.devices if d.type == backend]
                if gpu_devs:
                    for d in cprefs.devices:
                        d.use = (d.type == backend)
                    scene.cycles.device = "GPU"
                    if use_denoising and hasattr(scene.cycles, "denoiser"):
                        scene.cycles.denoiser = "OPTIX" if backend == "OPTIX" else "OPENIMAGEDENOISE"
                    device_used = f"{backend} ({gpu_devs[0].name})"
                    break
            except Exception:
                continue
        if device_used == "CPU":
            scene.cycles.device = "CPU"
    except Exception:
        scene.cycles.device = "CPU"

    print(f"[GPU_UTILS] Cycles compute device: {device_used} (samples={samples})")
    return device_used


def _get_or_create_gltf_output_group():
    grp_name = "glTF Material Output"
    grp = bpy.data.node_groups.get(grp_name)
    if grp is None:
        grp = bpy.data.node_groups.new(grp_name, "ShaderNodeTree")
        if hasattr(grp, "interface"):
            grp.interface.new_socket(name="Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        else:
            grp.inputs.new("NodeSocketFloat", "Occlusion")
    return grp


def _rgba_mix_sockets(mix_node):
    """Return exact (factor, a, b, result) sockets on Blender 5.3 ShaderNodeMix(RGBA)."""
    fac = next(s for s in mix_node.inputs if s.name == "Factor")
    in_a = next(s for s in mix_node.inputs if s.name == "A" and s.type == "RGBA")
    in_b = next(s for s in mix_node.inputs if s.name == "B" and s.type == "RGBA")
    out_r = next(s for s in mix_node.outputs if s.name == "Result" and s.type == "RGBA")
    return fac, in_a, in_b, out_r


def bake_ao_and_wire_gltf(
    mesh_objs,
    img_name="BakedAO",
    size=1024,
    samples=16,
    ao_node_samples=16,
    distance=0.35,
    multiply_into_albedo=False,
    ao_strength=0.45,
    shadow_tint=(0.14, 0.16, 0.28),
    skip_mat_keywords=("skin", "eye", "lash", "brow", "lip", "gem", "orb", "rune", "venom", "energy", "mana", "molten", "crystal", "arrow", "flag"),
):
    """
    Bake raytraced Ambient Occlusion on NVIDIA OptiX GPU into a packed atlas using a dedicated
    'UV_AO' channel (never overwriting existing face/flag UVs), then wire into glTF Occlusion
    and optionally multiply painterly crevice shading into non-emissive Base Color.
    """
    valid_objs = [o for o in mesh_objs if o is not None and o.type == "MESH" and len(o.data.polygons) > 0]
    if not valid_objs:
        return None

    scene = bpy.context.scene
    enable_optix_gpu(scene, samples=samples, use_denoising=False)
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True
    scene.render.bake.use_selected_to_active = False

    # Preserve original active UV & active_render UV on every mesh, create dedicated UV_AO
    orig_uv_info = {}
    for o in valid_objs:
        uvs = o.data.uv_layers
        orig_active = uvs.active.name if uvs.active else None
        orig_render = None
        for u in uvs:
            if u.active_render:
                orig_render = u.name
                break
        if orig_active is None:
            base_uv = uvs.new(name="UVMap")
            orig_active = base_uv.name
            orig_render = base_uv.name
        orig_uv_info[o] = (orig_active, orig_render or orig_active)

        uv_ao = uvs.get("UV_AO") or uvs.new(name="UV_AO")
        uvs.active = uv_ao
        uv_ao.active_render = True

    # Smart-UV-project all objects together into a clean non-overlapping atlas in UV_AO
    bpy.ops.object.select_all(action="DESELECT")
    for o in valid_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = valid_objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.025)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Create target AO image
    img = bpy.data.images.new(img_name, width=size, height=size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"

    # Build temporary OptiX AO-to-Emit bake material
    m_bake = bpy.data.materials.new(name="__TempOptiXAOBake__")
    if hasattr(m_bake, "use_nodes") and not m_bake.use_nodes:
        m_bake.use_nodes = True
    nt = m_bake.node_tree
    nt.nodes.clear()

    n_ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    n_ao.samples = ao_node_samples
    n_ao.only_local = False
    n_ao.inputs["Distance"].default_value = distance

    n_map = nt.nodes.new("ShaderNodeMapRange")
    n_map.clamp = True
    n_map.inputs["From Min"].default_value = 0.08
    n_map.inputs["From Max"].default_value = 0.96
    n_map.inputs["To Min"].default_value = 0.05
    n_map.inputs["To Max"].default_value = 1.0

    n_emit = nt.nodes.new("ShaderNodeEmission")
    n_emit.inputs["Strength"].default_value = 1.0
    n_out = nt.nodes.new("ShaderNodeOutputMaterial")

    n_tex = nt.nodes.new("ShaderNodeTexImage")
    n_tex.image = img
    nt.nodes.active = n_tex

    nt.links.new(n_ao.outputs["AO"], n_map.inputs["Value"])
    nt.links.new(n_map.outputs["Result"], n_emit.inputs["Color"])
    nt.links.new(n_emit.outputs["Emission"], n_out.inputs["Surface"])

    # Swap materials slot-by-slot WITHOUT calling materials.clear() (which would reset polygon.material_index to 0!)
    saved_mats = {}
    had_empty_mats = set()
    for o in valid_objs:
        saved_mats[o] = list(o.data.materials)
        if len(o.data.materials) == 0:
            had_empty_mats.add(o)
            o.data.materials.append(m_bake)
        else:
            for idx in range(len(o.data.materials)):
                o.data.materials[idx] = m_bake

    # Bake on OptiX GPU
    bpy.ops.object.select_all(action="DESELECT")
    for o in valid_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = valid_objs[0]
    bpy.ops.object.bake(type="EMIT", margin=4, use_clear=True)

    # Restore exact original materials slot-by-slot & original primary render UV
    unique_mats = []
    for o in valid_objs:
        if o in had_empty_mats:
            o.data.materials.pop(index=0)
        else:
            for idx, m in enumerate(saved_mats[o]):
                o.data.materials[idx] = m
                if m is not None and m not in unique_mats:
                    unique_mats.append(m)
        orig_act, orig_ren = orig_uv_info[o]
        if orig_act in o.data.uv_layers:
            o.data.uv_layers.active = o.data.uv_layers[orig_act]
        if orig_ren in o.data.uv_layers:
            o.data.uv_layers[orig_ren].active_render = True

    bpy.data.materials.remove(m_bake)

    # Pack baked PNG cleanly so glTF 2.0 always embeds it
    tmp_path = os.path.join(tempfile.gettempdir(), f"{img_name}_optix_ao.png")
    img.filepath_raw = tmp_path
    img.file_format = "PNG"
    img.save()
    img.pack()

    # Wire into glTF Material Output (Occlusion) + optional painterly albedo cavity multiply
    gltf_grp = _get_or_create_gltf_output_group()
    wired_count = 0
    for m in unique_mats:
        m_low = m.name.lower()
        if any(k in m_low for k in skip_mat_keywords):
            continue
        if not m.use_nodes or m.node_tree is None:
            continue
        mnt = m.node_tree
        bsdf = mnt.nodes.get("Principled BSDF")
        if bsdf is None:
            continue
        em_str_in = bsdf.inputs.get("Emission Strength")
        if em_str_in is not None and em_str_in.default_value > 0.2:
            continue

        uv_node = mnt.nodes.new("ShaderNodeUVMap")
        uv_node.uv_map = "UV_AO"
        uv_node.location = (-680, -260)

        ao_tex = mnt.nodes.new("ShaderNodeTexImage")
        ao_tex.image = img
        ao_tex.location = (-440, -260)
        mnt.links.new(uv_node.outputs["UV"], ao_tex.inputs["Vector"])

        # 1. Standard glTF 2.0 Occlusion slot (survives Godot SkinApplier recoloring!)
        g_node = mnt.nodes.new("ShaderNodeGroup")
        g_node.node_tree = gltf_grp
        g_node.location = (220, -220)
        mnt.links.new(ao_tex.outputs["Color"], g_node.inputs["Occlusion"])

        # 2. Optional painterly tinted cavity multiply directly into Base Color (weapons, forge, props)
        if multiply_into_albedo and ao_strength > 0.0:
            tint_mix = mnt.nodes.new("ShaderNodeMix")
            tint_mix.data_type = "RGBA"
            tint_mix.blend_type = "MIX"
            tint_mix.clamp_factor = True
            t_fac, t_a, t_b, t_out = _rgba_mix_sockets(tint_mix)
            t_a.default_value = (*shadow_tint, 1.0)
            t_b.default_value = (1.0, 1.0, 1.0, 1.0)
            tint_mix.location = (-180, -240)
            mnt.links.new(ao_tex.outputs["Color"], t_fac)

            mul = mnt.nodes.new("ShaderNodeMix")
            mul.data_type = "RGBA"
            mul.blend_type = "MULTIPLY"
            mul.clamp_factor = True
            m_fac, m_a, m_b, m_out = _rgba_mix_sockets(mul)
            m_fac.default_value = ao_strength
            mul.location = (-40, 140)

            bc_in = bsdf.inputs["Base Color"]
            if bc_in.is_linked:
                src_sock = bc_in.links[0].from_socket
                mnt.links.remove(bc_in.links[0])
                mnt.links.new(src_sock, m_a)
            else:
                m_a.default_value = tuple(bc_in.default_value)
            mnt.links.new(t_out, m_b)
            mnt.links.new(m_out, bc_in)

        wired_count += 1

    print(f"[GPU_UTILS] OptiX Baked AO '{img_name}' ({size}x{size}, {len(valid_objs)} meshes, {wired_count} mats wired)")
    return img
