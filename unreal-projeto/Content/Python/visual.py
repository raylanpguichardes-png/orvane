# Orvane: traco a tinta, calor, areia, luz, fonte
from nivel import *
ME = U.MaterialEditingLibrary; MP = U.MaterialProperty
def mat(n, **k):
    p = '/Game/Orvane/Mat/' + n
    if EA.does_asset_exist(p): m = EA.load_asset(p); ME.delete_all_material_expressions(m)
    else: m = AT.create_asset(n, '/Game/Orvane/Mat', U.Material, U.MaterialFactoryNew())
    for a, v in k.items(): m.set_editor_property(a, v)
    return m
def custom(m, code, ent, tipo, x=-300, y=0):
    c = ME.create_material_expression(m, U.MaterialExpressionCustom, x, y); c.set_editor_property('code', code); c.set_editor_property('output_type', getattr(U.CustomMaterialOutputType, 'CMOT_FLOAT%d' % tipo)); L = []
    for n, e, o in ent: i = U.CustomInput(); i.set_editor_property('input_name', n); L.append(i)
    c.set_editor_property('inputs', L)
    for n, e, o in ent: ME.connect_material_expressions(e, o, c, n)
    return c
def ex(m, c, x=-800, y=0, **k):
    e = ME.create_material_expression(m, c, x, y)
    for a, v in k.items(): e.set_editor_property(a, v)
    return e
def tinta():
    m = mat('PP_Tinta', material_domain=U.MaterialDomain.MD_POST_PROCESS, blendable_location=U.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF)
    a = ex(m, U.MaterialExpressionSceneTexture, y=0, scene_texture_id=U.SceneTextureId.PPI_POST_PROCESS_INPUT0); b = ex(m, U.MaterialExpressionSceneTexture, y=300, scene_texture_id=U.SceneTextureId.PPI_SCENE_DEPTH); c = ex(m, U.MaterialExpressionSceneTexture, y=600, scene_texture_id=U.SceneTextureId.PPI_WORLD_NORMAL); t = ex(m, U.MaterialExpressionTime, y=900)
    k = custom(m, '''
float2 uv = GetDefaultSceneTextureUV(Parameters, 14); float2 px = View.BufferSizeAndInvSize.zw;
float d0 = SceneTextureLookup(uv, 1, false).x;
float hz = smoothstep(3500.0, 16000.0, d0) * (1.0 - smoothstep(150000.0, 500000.0, d0));
float2 q = uv / px;
float2 of = hz * float2(sin(q.y * 0.085 + T * 5.2) + 0.6 * sin(q.y * 0.19 - T * 7.1), 0.6 * sin(q.x * 0.05 + q.y * 0.11 + T * 4.0)) * 1.15;
float2 u2 = uv + of * px; if (SceneTextureLookup(u2, 1, false).x < 2500.0) u2 = uv;
float3 cor = SceneTextureLookup(u2, 14, false).rgb;
float g = lerp(1.35, 0.8, saturate(d0 / 6000.0)) * View.BufferSizeAndInvSize.y / 900.0; g = max(g, 0.8);
float2 o[4] = { float2(1,0), float2(-1,0), float2(0,1), float2(0,-1) };
float w0 = 1.0 / max(d0, 1.0), lap = 0.0, ne = 0.0; float3 n0 = SceneTextureLookup(uv, 8, false).xyz;
for (int i = 0; i < 4; i++) { float2 v = uv + o[i] * px * g; float di = SceneTextureLookup(v, 1, false).x; lap += 1.0 / max(di, 1.0) - w0; ne += 1.0 - saturate(dot(n0, SceneTextureLookup(v, 8, false).xyz)); }
float ed = smoothstep(0.035, 0.12, max(lap, -lap) * d0) * step(d0, 400000.0);
float en = smoothstep(0.75, 1.9, ne) * (1.0 - smoothstep(1200.0, 5200.0, d0));
float e = saturate(max(ed, en * 0.62)); e *= lerp(0.92, 0.45, saturate(d0 / 30000.0));
return lerp(cor, cor * float3(0.10, 0.09, 0.15), e);
''', [('A', a, 'Color'), ('B', b, 'Color'), ('C', c, 'Color'), ('T', t, '')], 3)
    ME.connect_material_property(k, '', MP.MP_EMISSIVE_COLOR); ME.recompile_material(m); EA.save_loaded_asset(m); return m
def areia():
    m = mat('M_Areia', tangent_space_normal=False)
    w = ex(m, U.MaterialExpressionWorldPosition); n = ex(m, U.MaterialExpressionVertexNormalWS, y=200); v = ex(m, U.MaterialExpressionCameraVectorWS, y=400); d = ex(m, U.MaterialExpressionPixelDepth, y=600); t = ex(m, U.MaterialExpressionTime, y=800)
    H = '''
struct F { float h(float2 p){ p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
 float r(float2 p){ float2 i = floor(p), f = frac(p); f = f*f*(3-2*f); return lerp(lerp(h(i),h(i+float2(1,0)),f.x), lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x), f.y); }
 float alt(float2 p){ float w = r(p*0.0045)*6.0 + r(p*0.017)*1.6; float a = p.y*0.21 + p.x*0.035 + w*2.1; float s = sin(a); return (s*0.5 + 0.22*sin(a*2.0+1.0)) * (0.45 + 0.9*r(p*0.0021+7.0)); } }; F f;
float2 P = float2(W.x, W.y);
'''
    nn = custom(m, H + 'float k = 1.0 - smoothstep(1200.0, 7000.0, D); float e = 0.9; float a = f.alt(P); float3 g = float3(f.alt(P + float2(e,0)) - a, f.alt(P + float2(0,e)) - a, 0) / e; float gr = (f.r(P*0.9)-0.5)*0.10*(1.0-smoothstep(200.0,1500.0,D)); return normalize(N - g * 0.95 * k + float3(gr, -gr, 0));', [('W', w, ''), ('N', n, ''), ('D', d, '')], 3)
    cc = custom(m, H + 'float a = f.alt(P); float b = f.r(P*0.0011) * 0.6 + f.r(P*0.0047) * 0.4; float3 c = lerp(float3(0.80,0.71,0.585), float3(0.90,0.84,0.74), b); c *= 1.0 + 0.07 * a * (1.0 - smoothstep(1500.0, 8000.0, D)); float sl = saturate(1.0 - N.z); c = lerp(c, float3(0.70,0.62,0.60), smoothstep(0.03, 0.3, sl) * 0.5); c *= 0.95 + 0.1 * f.r(P * 1.7); return c;', [('W', w, ''), ('N', n, ''), ('D', d, '')], 3, y=300)
    em = custom(m, H + '''float2 c = floor(P / 1.6); float s = f.h(c); float tw = 0.5 + 0.5*sin(s*90.0 + dot(V, float3(41.0, 37.0, 53.0)) * 5.0); float g = step(0.9945, s) * pow(tw, 10.0) * (1.0 - smoothstep(500.0, 2600.0, D));
float2 q = float2(P.x*0.0016 - T*0.55, P.y*0.010 + 0.6*sin(P.x*0.002)); float st = smoothstep(0.62, 0.92, f.r(q) * (0.55 + 0.6*f.r(float2(P.x*0.0007 - T*0.12, P.y*0.0012)))); return g * float3(3.2,2.8,2.2) + st * float3(0.10,0.088,0.07) * smoothstep(300.0, 1500.0, D);''', [('W', w, ''), ('V', v, ''), ('D', d, ''), ('T', t, '')], 3, y=600)
    r = ex(m, U.MaterialExpressionConstant, y=1000, r=.93)
    for e, p in ((nn, MP.MP_NORMAL), (cc, MP.MP_BASE_COLOR), (em, MP.MP_EMISSIVE_COLOR), (r, MP.MP_ROUGHNESS)): ME.connect_material_property(e, '', p)
    ME.recompile_material(m); EA.save_loaded_asset(m); return m
def po():
    m = mat('M_Po', blend_mode=U.BlendMode.BLEND_TRANSLUCENT, shading_model=U.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    m.set_editor_property('used_with_niagara_sprites', True); t = ex(m, U.MaterialExpressionTextureSample, texture=T('poeira')); c = ex(m, U.MaterialExpressionParticleColor, y=300); f = ex(m, U.MaterialExpressionDepthFade, y=500, fade_distance_default=22.0)
    a = custom(m, 'return A * B * C;', [('A', t, 'A'), ('B', c, 'A'), ('C', f, '')], 1, y=400); k = custom(m, 'return C.rgb;', [('C', c, '')], 3)
    ME.connect_material_property(k, '', MP.MP_EMISSIVE_COLOR); ME.connect_material_property(a, '', MP.MP_OPACITY); ME.recompile_material(m); EA.save_loaded_asset(m)
def fonte_nova():
    p = '/Game/Orvane/UI/F_Orvane'
    if not EA.does_asset_exist(p):
        fa = U.FontFactory(); AT.create_asset('F_Orvane', '/Game/Orvane/UI', U.Font, fa)
    o = EA.load_asset(p); o.set_editor_property('font_cache_type', U.FontCacheType.RUNTIME)
    r = tool('EditorToolset.ObjectTools', 'x') if False else None
    cf = o.get_editor_property('composite_font') if True else None
    ok = cf.import_text("""(DefaultTypeface=(Fonts=((Name="Default",Font=(FontFaceAsset="/Script/Engine.FontFace'/Game/Orvane/UI/ComicRelief-Bold.ComicRelief-Bold'",Hinting=Default,LoadingPolicy=LazyLoad)))))"""); o.set_editor_property('composite_font', cf); EA.save_loaded_asset(o); log('fonte', ok, cf.export_text()[:300])
def luzes():
    pp = [a for a in ACT.get_all_level_actors() if isinstance(a, U.PostProcessVolume)][0]; s = pp.get_editor_property('settings')
    V4 = U.Vector4
    for k, v in dict(auto_exposure_min_brightness=1.0, auto_exposure_max_brightness=2.2, auto_exposure_bias=.5, bloom_intensity=.7, bloom_threshold=.8, vignette_intensity=.28, color_saturation=V4(1.16, 1.16, 1.16, 1), color_contrast=V4(1.12, 1.12, 1.12, 1), color_gain_shadows=V4(1.04, 1.0, 1.14, 1.0), color_offset_shadows=V4(.006, .004, .014, 0), color_gain_highlights=V4(1.03, 1.0, .95, 1), scene_fringe_intensity=.0, motion_blur_amount=.12, film_grain_intensity=.0).items():
        try: s.set_editor_property('override_' + k, True); s.set_editor_property(k, v)
        except Exception as e: log('pp', k, str(e)[:120])
    wb = U.WeightedBlendables(); wb.set_editor_property('array', [U.WeightedBlendable(weight=1.0, object=EA.load_asset('/Game/Orvane/Mat/PP_Tinta'))]); s.set_editor_property('weighted_blendables', wb); pp.set_editor_property('settings', s)
    for a in ACT.get_all_level_actors():
        if isinstance(a, U.SkyLight): a.light_component.set_editor_property('intensity', 1.55); a.light_component.set_editor_property('lower_hemisphere_is_black', False); a.light_component.set_editor_property('lower_hemisphere_color', U.LinearColor(.62, .54, .50, 1))
        if isinstance(a, U.DirectionalLight):
            c = a.light_component; c.set_editor_property('enable_light_shaft_bloom', True); c.set_editor_property('bloom_scale', .06); c.set_editor_property('light_source_angle', .6)
        if isinstance(a, U.ExponentialHeightFog):
            c = a.component
            for k, v in dict(fog_density=.0045, start_distance=3000.0, fog_max_opacity=.8, fog_inscattering_luminance=U.LinearColor(.55, .60, .78, 1), directional_inscattering_luminance=U.LinearColor(.95, .72, .45, 1)).items():
                try: c.set_editor_property(k, v)
                except Exception as e: log('fog', k, str(e)[:100])
        if isinstance(a, U.StaticMeshActor) and str(a.get_folder_path()) == 'Cenario':
            c = a.static_mesh_component; n = c.static_mesh.get_name() if c.static_mesh else ''
            if n == 'areia': c.set_material(0, EA.load_asset('/Game/Orvane/Mat/M_Areia'))
            else: c.set_collision_profile_name('InvisibleWall' if n in ('pedras', 'cemiterio', 'objetos') else 'NoCollision')
    LES.save_current_level()
def marca():
    m = mat('M_Marca', material_domain=U.MaterialDomain.MD_DEFERRED_DECAL, blend_mode=U.BlendMode.BLEND_TRANSLUCENT); t = ex(m, U.MaterialExpressionTextureCoordinate)
    a = custom(m, """float2 p = (float2(UV.y, 1.0 - UV.x) - 0.5) * 2.0; float w = 0.035*sin(p.y*17.0)+0.02*sin(p.x*31.0); float r = length(p - float2(0,-0.35)); float d = min(abs(r - 0.36 + w*0.6), 9.0); d = min(d, abs(r - 0.10) + step(0.2, r)*9.0);
d = min(d, max(abs(p.x + w), abs(p.y - 0.35) - 0.36)); float2 q = float2(abs(p.x), p.y - 0.78); d = min(d, max(abs(q.x + q.y) * 0.7, abs(q.y + 0.17) - 0.19)); d = min(d, max(abs(p.y - 0.12 - w), abs(p.x) - 0.3));
float g = frac(sin(dot(floor(UV * 90.0), float2(12.9, 78.2))) * 43758.5); return smoothstep(0.075, 0.045, d) * (0.62 + 0.38 * g);""", [('UV', t, '')], 1)
    c = ex(m, U.MaterialExpressionConstant3Vector, constant=U.LinearColor(.42, .045, .02, 1)); r = ex(m, U.MaterialExpressionConstant, r=.9)
    ME.connect_material_property(c, '', MP.MP_BASE_COLOR); ME.connect_material_property(a, '', MP.MP_OPACITY); ME.connect_material_property(r, '', MP.MP_ROUGHNESS); ME.recompile_material(m); EA.save_loaded_asset(m)
    m = mat('M_Cristal'); f = ex(m, U.MaterialExpressionFresnel); k = custom(m, 'return lerp(float3(0.05, 0.75, 1.5), float3(0.9, 2.4, 3.2), F);', [('F', f, '')], 3); b = ex(m, U.MaterialExpressionConstant3Vector, constant=U.LinearColor(.02, .25, .45, 1)); r = ex(m, U.MaterialExpressionConstant, r=.12)
    ME.connect_material_property(k, '', MP.MP_EMISSIVE_COLOR); ME.connect_material_property(b, '', MP.MP_BASE_COLOR); ME.connect_material_property(r, '', MP.MP_ROUGHNESS); ME.recompile_material(m); EA.save_loaded_asset(m)
def caminho():
    import random; R = random.Random(11); W0 = UES.get_editor_world(); d0 = '/Game/Orvane/Cenario/Soltos/soltos/StaticMeshes/'
    for a in ACT.get_all_level_actors():
        if str(a.get_folder_path()) == 'Caminho': ACT.destroy_actor(a)
    def alt(x, y): h = U.SystemLibrary.line_trace_single(W0, U.Vector(x, y, 9000), U.Vector(x, y, -9000), U.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], U.DrawDebugTrace.NONE, True); return h.to_tuple()[5].z if h else 0
    def poe(n, x, y, e, dz=0, r=None, col=True):
        m = EA.load_asset(d0 + n); a = ACT.spawn_actor_from_object(m, U.Vector(x, y, alt(x, y) + dz), U.Rotator(roll=0, pitch=0, yaw=R.uniform(0, 360) if r is None else r)); a.set_actor_scale3d(U.Vector(e, e, e)); a.set_folder_path('Caminho'); a.static_mesh_component.set_collision_profile_name('InvisibleWall' if col else 'NoCollision'); return a
    for n in ('rocha0', 'rocha1', 'rocha2', 'rocha3', 'rocha4', 'planta_vermelha', 'planta_ocre'):
        m = EA.load_asset(d0 + n); b = m.get_bounds(); log('solto', n, [round(v) for v in b.box_extent.to_tuple()], [round(v) for v in b.origin.to_tuple()])
        if n[0] == 'r': m.get_editor_property('body_setup').set_editor_property('collision_trace_flag', U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); s = m.get_editor_property('nanite_settings'); s.set_editor_property('enabled', False); m.set_editor_property('nanite_settings', s); EA.save_loaded_asset(m)
    y = 2600
    while y < 52000:
        for l in (-1, 1):
            if R.random() < .85:
                x = l * R.uniform(1300, 5200); g = R.random() < .28; e = R.uniform(2.4, 5.0) if g else R.uniform(.7, 1.9); poe('rocha%d' % R.randrange(5), x, y + R.uniform(-500, 500), e, -12 * e)
                for _ in range(R.randrange(3)): poe(R.choice(('planta_vermelha', 'planta_ocre', 'rocha%d' % R.randrange(5))), x + R.uniform(-420, 420), y + R.uniform(-420, 420), R.uniform(.5, 1.1), -4, None, False)
        y += R.uniform(900, 1700)
    for i in range(9): poe('planta_vermelha' if i % 3 else 'planta_ocre', P1[0] + R.uniform(-260, 260), P1[1] + R.uniform(-260, 260), R.uniform(.8, 1.7), -4, None, False)
    a = poe('rocha1', P2[0], P2[1], 3.2, -30, 0); o, ext = a.get_actor_bounds(False); de = ACT.spawn_actor_from_class(U.DecalActor, U.Vector(o.x + ext.x * .2, o.y - ext.y * .62, o.z + ext.z * .42), U.Rotator(roll=0, pitch=-22, yaw=90)); de.set_folder_path('Caminho'); de.decal.set_decal_material(EA.load_asset('/Game/Orvane/Mat/M_Marca')); de.decal.set_editor_property('decal_size', U.Vector(ext.y * 1.1, 120, 120))
    poe('rocha3', P3[0] + 120, P3[1] + 60, 1.8, -20); co = EA.load_asset('/Engine/BasicShapes/Cone')
    for i in range(7):
        an = i * .9; x, yy = P3[0] + 55 * U.MathLibrary.cos(an) * (1 if i else 0), P3[1] + 55 * U.MathLibrary.sin(an) * (1 if i else 0); h = 1.9 if i == 0 else R.uniform(.7, 1.3)
        c = ACT.spawn_actor_from_object(co, U.Vector(x, yy, alt(x, yy) + 40 * h), U.Rotator(roll=R.uniform(-22, 22), pitch=R.uniform(-22, 22), yaw=an * 57)); c.set_actor_scale3d(U.Vector(.34, .30, h)); c.set_folder_path('Caminho'); c.static_mesh_component.set_material(0, EA.load_asset('/Game/Orvane/Mat/M_Cristal')); c.static_mesh_component.set_collision_profile_name('NoCollision')
    l = ACT.spawn_actor_from_class(U.PointLight, U.Vector(P3[0], P3[1], alt(*P3) + 160)); l.set_folder_path('Caminho'); l.point_light_component.set_mobility(U.ComponentMobility.MOVABLE); l.point_light_component.set_light_color(U.LinearColor(.25, .8, 1, 1)); l.point_light_component.set_intensity(35); l.point_light_component.set_attenuation_radius(900); l.point_light_component.set_cast_shadows(False)
    LES.save_current_level()
def faz():
    for n, f in (('tinta', tinta), ('areia', areia), ('po', po), ('fonte', fonte_nova), ('luzes', luzes)): passo(n, f)
