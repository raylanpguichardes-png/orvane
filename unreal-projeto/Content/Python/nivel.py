from jogo3 import *
ACT = U.get_editor_subsystem(U.EditorActorSubsystem); LES = U.get_editor_subsystem(U.LevelEditorSubsystem); UES = U.get_editor_subsystem(U.UnrealEditorSubsystem)
MAPA = '/Game/Orvane/Mapas/Despertar'
def nivel(teste=0):
    if UES.get_editor_world().get_name() != 'Despertar': LES.load_level(MAPA)
    for a in ACT.get_all_level_actors():
        l = a.get_actor_label()
        if l in ('Zuri', 'Brugo', 'Sevel', 'Davor', 'Olhos do Davor', 'Cena do despertar', 'Inicio', 'Diretor'): ACT.destroy_actor(a)
    def poe(c, nome, l, y=0): a = ACT.spawn_actor_from_class(c, U.Vector(*l), U.Rotator(roll=0, pitch=0, yaw=y)); a.set_actor_label(nome); a.set_folder_path('Cena'); return a
    poe(U.PlayerStart, 'Inicio', (10, 265, 130), -90); poe(cls('BP_Zuri'), 'Zuri', (130, 120, 130), 90); poe(cls('BP_Brugo'), 'Brugo', (-460, -550, 200), 60); poe(cls('BP_Sevel'), 'Sevel', (520, -700, 200), 120)
    d = poe(cls('BP_Diretor'), 'Diretor', (0, 0, 500)); d.set_editor_property('Teste', teste)
    UES.get_editor_world().get_world_settings().set_editor_property('default_game_mode', cls('BP_Modo')); LES.save_current_level()
class Vigia:
    """roda o jogo no editor, tira fotos e anota o estado"""
    def __init__(s, nome, fim, cada=3.0, acoes=None):
        s.n = nome; s.fim = fim; s.cada = cada; s.ac = acoes or (lambda s, t: None); s.i = 0; s.t0 = None; s.prox = 0; s.m = {}; s.cD = cls('BP_Diretor'); s.cS = cls('BP_Soterrado'); LES.editor_request_begin_play(); s.ini = time.time(); log('classes', s.cD, s.cS); s.h = U.register_slate_post_tick_callback(s.tk)
        import builtins; old = getattr(builtins, '_vigia', None)
        if old:
            try: U.unregister_slate_post_tick_callback(old.h)
            except Exception: pass
        builtins._vigia = s
    def tk(s, dt):
        try:
            w = UES.get_game_world()
            if not w:
                if time.time() - s.ini > 40: s.para('sem mundo')
                return
            if s.t0 is None: s.t0 = time.time(); s.w = w; s.fps = []
            s.fps.append(dt); t = time.time() - s.t0; s.dir = U.GameplayStatics.get_actor_of_class(w, s.cD); s.dav = U.GameplayStatics.get_player_character(w, 0)
            if s.dir and s.dav: s.ac(s, t)
            if t >= s.prox:
                s.prox += s.cada; p = s.dav.get_actor_location() if s.dav else None; f = s.fps[-60:]; inis = U.GameplayStatics.get_all_actors_of_class(w, s.cS)
                g = lambda o, k: o.get_editor_property(k)
                log('%s%02d t=%.1f fps=%.0f' % (s.n, s.i, t, len(f) / max(sum(f), .001)), 'pos', [round(x) for x in p.to_tuple()] if p else None, *(['est', g(s.dav, 'Estado'), 'anim', g(s.dav, 'AnimAtual'), 'vida', round(g(s.dav, 'Vida')), 'fase', g(s.dir, 'Fase'), 'papo', g(s.dir, 'Papo'), 'mortos', g(s.dav, 'Mortos'), 'pede', g(s.dav, 'Pede'), 'forca', round(g(s.dav, 'Forca'), 2), 'vel', round(s.dav.get_velocity().length()), 'inim', [(g(e, 'Estado'), str(g(e, 'AnimAtual')), round(g(e, 'Vida'))) for e in inis]] if s.dir and s.dav else []))
                U.SystemLibrary.execute_console_command(w, 'Shot showui filename=%s%02d' % (s.n, s.i)); s.i += 1
            if t > s.fim: s.para('fim')
        except Exception: log('vigia', traceback.format_exc()); s.para('erro')
    def para(s, m): U.unregister_slate_post_tick_callback(s.h); LES.editor_request_end_play(); log('=== vigia', s.n, m)

def G_(o, k): return o.get_editor_property(k)
def joga(lado=True, poupa=True, escolhe=True):
    """faz as vezes do jogador: escolhe, sobe na prancha, surfa ate a emboscada, luta e decide"""
    def ac(s, t):
        d, v = s.dir, s.dav; m = s.m; f = G_(d, 'Fase'); e = G_(v, 'Estado'); esc = G_(d, 'Escolhendo')
        m.setdefault('n', 0); m['n'] += 1
        for i, q in enumerate((f == 2 and G_(d, 'Papo') > 2, f == 4 and G_(v, 'Mortos') > 0)):
            if q and not m.get('gpu%d' % i): m['gpu%d' % i] = 1; U.SystemLibrary.execute_console_command(s.w, 'ProfileGPU'); log('gpu', i)
        if esc:
            m.setdefault('esc%d' % esc, t)
            if t - m['esc%d' % esc] > 2.5:
                d.set_editor_property('Escolhendo', 0)
                if esc == 1: d.set_editor_property('Carinho', lado); d.call_method('Depois1')
                else: d.set_editor_property('Poupou', poupa); d.call_method('Depois2')
                log('escolhi', esc)
        if e == 6: return
        if f == 1 and not G_(v, 'NaPrancha'):
            m.setdefault('p', t)
            if t - m['p'] < 2.5: v.add_movement_input(U.Vector(0.3, 1, 0), 1.0, True)
            else: v.call_method('Sobe', (True,))
        if f == 2:
            p = v.get_actor_location(); al = G_(d, 'Pt'); dr = U.Vector(al.x - p.x, al.y - p.y, 0); v.add_movement_input(dr.normal(), 1.0, True)
        if f == 4 and e in (0, 1, 4):
            if G_(v, 'Pede'):
                m.setdefault('pt', t)
                if t - m['pt'] > 1.6:
                    m['np'] = m.get('np', 0) + 1; m.pop('pt')
                    if m['np'] % 2: v.call_method('Contra')
                    else: v.set_editor_property('PedeAte', 0.0)
            else: m.pop('pt', None)
            if e == 4 and m['n'] % 2 == 0: v.set_editor_property('Forca', G_(v, 'Forca') + .11)
            if e == 0 and not G_(v, 'Pede') and t - m.get('g', 0) > .55: m['g'] = t; m['c'] = (m.get('c', 0) + 1) % 4; v.call_method('Ataca', (m['c'],))
    return ac
