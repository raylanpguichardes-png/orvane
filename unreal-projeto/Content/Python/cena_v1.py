import unreal, os, time, traceback
U = unreal
def log(*a):
    s = ' '.join(str(x) for x in a); U.log('[Orvane] ' + s)
    with open(LOG, 'a', encoding='utf-8') as f: f.write(time.strftime('%H:%M:%S ') + s + '\n')
def passo(nome, f):
    try:
        r = f(); log('ok', nome); return r
    except Exception:
        log('FALHOU', nome, '\n' + traceback.format_exc())
R = '/Game/Orvane'; OR = os.path.join(PROJ, 'Origem')
AT = U.AssetToolsHelpers.get_asset_tools(); AR = U.AssetRegistryHelpers.get_asset_registry(); EA = U.EditorAssetLibrary
ACT = U.get_editor_subsystem(U.EditorActorSubsystem); LES = U.get_editor_subsystem(U.LevelEditorSubsystem); UES = U.get_editor_subsystem(U.UnrealEditorSubsystem)
log('--- montagem', U.SystemLibrary.get_engine_version())

def ativos(p, cls):
    AR.scan_paths_synchronous([p], True); r = []
    for d in AR.get_assets_by_path(p, True):
        a = d.get_asset()
        if isinstance(a, cls): r.append(a)
    return r
def importar(n, pasta):
    d = R + '/' + pasta
    if EA.does_directory_exist(d) and EA.list_assets(d, True, False): return log('ja importado', n)
    t = U.AssetImportTask(); t.set_editor_property('filename', os.path.join(OR, n + '.glb')); t.set_editor_property('destination_path', d)
    for k in ('automated', 'save', 'replace_existing'): t.set_editor_property(k, True)
    AT.import_asset_tasks([t]); log(n, '->', len(EA.list_assets(d, True, False)), 'ativos')
for n, p in (('terreno', 'Cenario/Terreno'), ('cenario', 'Cenario/Cemiterio'), ('ilhas', 'Cenario/Ilhas'), ('ceu', 'Cenario/Ceu'), ('zuri', 'Personagens/Zuri'), ('brugo', 'Personagens/Brugo'), ('sevel', 'Personagens/Sevel'), ('davor', 'Personagens/Davor')):
    passo('importar ' + n, lambda: importar(n, p))
passo('salvar', lambda: EA.save_directory(R, True, True))

MAPA = R + '/Mapas/Despertar'
def mapa():
    if EA.does_asset_exist(MAPA): LES.load_level(MAPA)
    else: LES.new_level(MAPA)
    for a in ACT.get_all_level_actors():
        try: ACT.destroy_actor(a)
        except Exception: pass
passo('mapa', mapa)
V = U.Vector
def poe(o, nome, loc=(0, 0, 0), rot=(0, 0, 0), pasta='Cena'):
    f = ACT.spawn_actor_from_class if isinstance(o, type) else ACT.spawn_actor_from_object
    a = f(o, V(*loc), U.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])); a.set_actor_label(nome); a.set_folder_path(pasta); return a
def cenario():
    for m in ativos(R + '/Cenario', U.StaticMesh):
        n = m.get_name(); a = poe(m, n, pasta='Cenario'); b = m.get_bounds(); log('malha', n, 'centro', [round(x) for x in b.origin.to_tuple()], 'raio', round(b.sphere_radius), 'materiais', m.get_num_sections(0))
        c = a.static_mesh_component
        if 'lua' in n.lower() or 'planeta' in n.lower(): c.set_editor_property('cast_shadow', False)
        if n.lower().startswith('ilha'): c.set_mobility(U.ComponentMobility.MOVABLE)
        if n.lower() in ('areia', 'cemiterio', 'pedras') or 'areia' in n.lower():
            bs = m.get_editor_property('body_setup')
            if bs: bs.set_editor_property('collision_trace_flag', U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
passo('cenario', cenario)

ALVO = {}
def pessoa(n, loc, yaw):
    d = R + '/Personagens/' + n; sk = ativos(d, U.SkeletalMesh); an = ativos(d, U.AnimSequence); log(n, 'malhas', [x.get_name() for x in sk], 'animacoes', [x.get_name() for x in an])
    a = poe(U.SkeletalMeshActor, n, loc, (0, 0, yaw), 'Personagens'); c = a.skeletal_mesh_component; c.set_skinned_asset_and_update(sk[0])
    if an:
        c.set_animation_mode(U.AnimationMode.ANIMATION_SINGLE_NODE); c.override_animation_data(an[0], True, True, 0.0, 1.0); c.set_update_animation_in_editor(True)
    o, e = a.get_actor_bounds(False); log(n, 'altura', round(e.z * 2), 'centro', [round(x) for x in o.to_tuple()]); ALVO[n] = a
passo('Zuri', lambda: pessoa('Zuri', (0, 0, -6), 0))
passo('Brugo', lambda: pessoa('Brugo', (-460, -550, 0), -28.6))
passo('Sevel', lambda: pessoa('Sevel', (520, -700, -20), 34))

def luz():
    s = V(.62, .30, .50); r = U.MathLibrary.find_look_at_rotation(s, V(0, 0, 0))
    a = ACT.spawn_actor_from_class(U.DirectionalLight, V(0, 0, 3000), r); a.set_actor_label('Sol'); a.set_folder_path('Luz'); c = a.light_component; c.set_mobility(U.ComponentMobility.MOVABLE)
    for k, v in dict(intensity=9.0, light_source_angle=.8, atmosphere_sun_light=True, dynamic_shadow_distance_movable_light=60000.0).items():
        try: c.set_editor_property(k, v)
        except Exception as e: log('luz', k, e)
    c.set_light_color(U.LinearColor(1.0, .93, .82, 1))
    poe(U.SkyAtmosphere, 'Atmosfera', pasta='Luz'); sk = poe(U.SkyLight, 'Luz do ceu', pasta='Luz'); k = sk.light_component; k.set_mobility(U.ComponentMobility.MOVABLE); k.set_editor_property('real_time_capture', True); k.set_editor_property('intensity', 1.15)
    f = poe(U.ExponentialHeightFog, 'Nevoa', (0, 0, -3000), pasta='Luz'); fc = f.component
    for kk, v in dict(fog_density=.004, fog_height_falloff=.06, start_distance=6000.0, fog_max_opacity=.72).items():
        try: fc.set_editor_property(kk, v)
        except Exception as e: log('nevoa', kk, e)
    poe(U.VolumetricCloud, 'Nuvens', pasta='Luz')
    p = poe(U.PostProcessVolume, 'Imagem', pasta='Luz'); p.set_editor_property('unbound', True); st = p.get_editor_property('settings')
    for kk, v in dict(auto_exposure_bias=-.2, bloom_intensity=.45, vignette_intensity=.3, film_slope=.92, color_saturation=U.Vector4(1.08, 1.08, 1.08, 1)).items():
        try: st.set_editor_property('override_' + kk, True); st.set_editor_property(kk, v)
        except Exception as e: log('imagem', kk, e)
    p.set_editor_property('settings', st)
passo('luz', luz)
passo('inicio', lambda: poe(U.PlayerStart, 'Inicio', (0, 520, 110), (0, 0, -90), 'Cena'))

SEQ = R + '/Cenas/Despertar_Cena'
def cena():
    if EA.does_asset_exist(SEQ): EA.delete_asset(SEQ)
    q = AT.create_asset('Despertar_Cena', R + '/Cenas', U.LevelSequence, U.LevelSequenceFactoryNew()); T = 24.0; fps = 24
    q.set_display_rate(U.FrameRate(fps, 1)); q.set_playback_start_seconds(0); q.set_playback_end_seconds(T)
    cam = poe(U.CineCameraActor, 'Olhos do Davor', (12, 215, 26), (0, 10, -92), 'Cena'); cc = cam.get_cine_camera_component(); cc.set_editor_property('current_focal_length', 20.0); cc.set_editor_property('current_aperture', 5.6)
    fs = cc.get_editor_property('focus_settings'); fs.set_editor_property('focus_method', U.CameraFocusMethod.DISABLE); cc.set_editor_property('focus_settings', fs)
    b = q.add_possessable(cam); tr = b.add_track(U.MovieScene3DTransformTrack); s = tr.add_section(); s.set_range_seconds(0, T); ch = s.get_all_channels()
    # tempo, posicao (cm), ponto olhado
    K = [(0, (12, 215, 24), (0, 0, 60)), (4, (12, 214, 27), (0, 0, 92)), (8, (10, 220, 34), (-180, -420, 110)), (11, (10, 220, 34), (260, -500, 115)), (14, (10, 222, 36), (0, 0, 98)), (18, (12, 262, 150), (0, 0, 112)), (24, (190, 560, 205), (30, -120, 130))]
    ant = None
    for t, p, l in K:
        r = U.MathLibrary.find_look_at_rotation(V(*p), V(*l)); y = r.yaw
        if ant is not None:
            while y - ant > 180: y -= 360
            while y - ant < -180: y += 360
        ant = y
        for i, v in enumerate((p[0], p[1], p[2], 0.0, r.pitch, y)): ch[i].add_key(U.FrameNumber(int(t * fps)), v)
    ct = q.add_track(U.MovieSceneCameraCutTrack); cs = ct.add_section(); cs.set_range_seconds(0, T); cs.set_camera_binding_id(q.get_binding_id(b))
    fd = q.add_track(U.MovieSceneFadeTrack); f = fd.add_section(); f.set_range_seconds(0, T); fc = f.get_all_channels()[0]
    for t, v in ((0, 1), (1.2, 1), (2.0, .35), (2.4, .9), (3.4, 0), (4.2, .55), (4.8, 0), (T, 0)): fc.add_key(U.FrameNumber(int(t * fps)), float(v))
    a = ACT.spawn_actor_from_object(q, V(0, 0, 0)); a.set_actor_label('Cena do despertar'); a.set_folder_path('Cena'); ps = a.get_editor_property('playback_settings'); ps.set_editor_property('auto_play', True); a.set_editor_property('playback_settings', ps); EA.save_loaded_asset(q)
passo('cena', cena)
passo('salvar mapa', lambda: (LES.save_current_level(), EA.save_directory(R, True, True)))
def olhar(p, l): UES.set_level_viewport_camera_info(V(*p), U.MathLibrary.find_look_at_rotation(V(*p), V(*l)))
FOTOS = [('a', (12, 260, 50), (0, 0, 105)), ('b', (-300, 900, 320), (0, -800, 180)), ('c', (140, 220, 120), (0, 0, 90)), ('d', (0, 4500, 1400), (1000, -9000, 1400))]
def fotos():
    est = {'i': 0, 't': time.time() + 25}
    def tk(dt):
        if time.time() < est['t']: return
        i = est['i']
        if i % 2 == 0 and i // 2 < len(FOTOS): olhar(*FOTOS[i // 2][1:]); est['t'] = time.time() + 8
        elif i // 2 < len(FOTOS): U.AutomationLibrary.take_high_res_screenshot(1600, 900, 'orvane_' + FOTOS[i // 2][0] + '.png'); est['t'] = time.time() + 6
        else: U.unregister_slate_post_tick_callback(est['h']); olhar(*FOTOS[0][1:]); log('fotos prontas')
        est['i'] += 1
    est['h'] = U.register_slate_post_tick_callback(tk)
passo('fotos', fotos)
log('--- fim da montagem')
