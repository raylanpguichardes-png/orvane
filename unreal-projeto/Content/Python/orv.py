import unreal, os, json, time, traceback
U = unreal; PROJ = U.SystemLibrary.get_project_directory(); LOG = os.path.join(PROJ, 'Saved', 'orvane_log.txt')
def log(*a):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
def guarda(nome, s):
    with open(os.path.join(PROJ, 'Saved', nome), 'w', encoding='utf-8') as f: f.write(s if isinstance(s, str) else json.dumps(s, ensure_ascii=False, indent=1))
def tool(ts, nome, **a):
    r = U.ToolsetRegistry.execute_tool(ts, nome, json.dumps(a))
    for k in ('error', 'value'):
        pass
    e = ''
    try: e = r.get_error() if hasattr(r, 'get_error') else r.get_editor_property('error')
    except Exception as x: e = ''
    v = None
    try: v = r.get_value() if hasattr(r, 'get_value') else r.get_editor_property('value')
    except Exception as x: v = 'SEM VALOR ' + str(x) + ' ' + str([m for m in dir(r) if not m.startswith('_')][:60])
    return v if not e else 'ERRO ' + str(e)
DSL = 'BlueprintToolsets.BlueprintDslToolset'
def passo(nome, f):
    try:
        r = f(); log('ok', nome); return r
    except Exception:
        log('FALHOU', nome, '\n' + traceback.format_exc())
def foto(n, p, l, fov=60, w=1280, h=720, q=24):
    A = U.get_editor_subsystem(U.EditorActorSubsystem); W = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
    rt = U.RenderingLibrary.create_render_target2d(W, w, h, U.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    c = A.spawn_actor_from_class(U.SceneCapture2D, U.Vector(*p), U.MathLibrary.find_look_at_rotation(U.Vector(*p), U.Vector(*l))); k = c.capture_component2d
    for a, b in dict(texture_target=rt, fov_angle=fov, capture_source=U.SceneCaptureSource.SCS_FINAL_COLOR_LDR, always_persist_rendering_state=True, capture_every_frame=False).items(): k.set_editor_property(a, b)
    for i in range(q): k.capture_scene()
    U.RenderingLibrary.export_render_target(W, rt, os.path.join(PROJ, 'Saved'), 'foto_' + n + '.png'); A.destroy_actor(c)
