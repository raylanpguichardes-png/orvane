# Orvane: elenco, modo de jogo e diretor das cenas
from jogo2 import *
P0 = '/Game/Orvane/P/'
ELENCO = [('BP_Davor', None, 'davor', ''), ('BP_Zuri', 'BP_Aliado', 'zuri', 'Zuri'), ('BP_Brugo', 'BP_Aliado', 'brugo', 'Brugo'), ('BP_Sevel', 'BP_Aliado', 'sevel', 'Sével'), ('BP_S_Timo', 'BP_Soterrado', 'timo', 'Timo')] + [('BP_S_' + x, 'BP_Soterrado', x, '') for x in ('batM', 'saqM', 'conM', 'batcon', 'saqbat', 'consaq')]
def elenco():
    for n, pai, p, quem in ELENCO:
        if pai: bp(n, cls(pai)); compila(n)
        an = U.Map(U.Name, U.AnimSequence); pre_ = 'p_' + p
        for a in EA.list_assets(P0 + p, True, False):
            o = EA.load_asset(a)
            if isinstance(o, U.AnimSequence) and o.get_name().startswith(pre_): an[o.get_name()[len(pre_):]] = o
        d = U.get_default_object(cls(n)); d.set_editor_property('Anims', an); d.set_editor_property('Quem', 'Davor' if p == 'davor' else quem); d.set_editor_property('Quieto', 'parado')
        m = d.get_editor_property('mesh'); sk = EA.load_asset('%s%s/p_%s/SkeletalMeshes/p_%s' % (P0, p, p, p)); m.set_editor_property('skeletal_mesh_asset', sk); m.set_editor_property('anim_class', cls('ABP_Slot'))
        m.set_editor_property('relative_location', U.Vector(0, 0, -88)); m.set_editor_property('relative_rotation', U.Rotator(roll=0, pitch=0, yaw=-90)); m.set_editor_property('bounds_scale', 2.0)
        cp = d.get_editor_property('capsule_component'); cp.set_capsule_size(30, 88)
        mv = d.get_editor_property('character_movement')
        for k, v in dict(max_walk_speed=540.0, jump_z_velocity=620.0, gravity_scale=1.35, max_step_height=55.0, orient_rotation_to_movement=False).items(): mv.set_editor_property(k, v)
        mv.set_walkable_floor_angle(58.0); d.set_editor_property('use_controller_rotation_yaw', False)
        if n != 'BP_Davor': d.set_editor_property('auto_possess_ai', U.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED); mv.set_editor_property('run_physics_with_no_controller', True)
        if p == 'timo': d.set_editor_property('Timo', True)
        if pai == 'BP_Aliado': d.set_editor_property('Lado', U.Vector(*{'zuri': (90, 260, 0), 'brugo': (-260, -330, 0), 'sevel': (-420, 380, 0)}[p]))
        BL.compile_blueprint(EA.load_asset(BPD + '/' + n)); EA.save_asset(BPD + '/' + n); d = U.get_default_object(cls(n)); log('elenco', n, len(d.get_editor_property('Anims')), d.get_editor_property('mesh').get_editor_property('skeletal_mesh_asset').get_name())
    g = bp('BP_Modo', U.GameModeBase); d = U.get_default_object(cls('BP_Modo')); d.set_editor_property('default_pawn_class', cls('BP_Davor')); compila('BP_Modo')
def sons():
    for x in ('vento', 'areia_prancha', 'impulso', 'mus_calma', 'mus_misterio', 'mus_luta'): s = EA.load_asset(SOM + x); s.set_editor_property('looping', True); EA.save_loaded_asset(s)
def hud2():
    t = Tela('W_HUD')
    i = t.add(U.Image, 'Marco', 'Raiz'); i.set_editor_property('brush', pincel(T('ponto'), 30, 30)); i.set_render_opacity(0.0); t.pos('Marco', (0, 0, 0, 0), (0, 0, 30, 30), (.5, .5), False, 4)
    x = t.add(U.TextBlock, 'MarcoT', 'Raiz'); fonte(x, 16, rgb(1, .98, .93), 2); x.set_render_opacity(0.0); t.pos('MarcoT', (0, 0, 0, 0), (0, 0, 0, 0), (.5, 0), True, 4); t.fim()

# ---------- diretor ----------
Q = {'D': '(~self.Davor)', 'Z': '(~self.Zuri)', 'B': '(~self.Brugo)', 'S': '(~self.Sevel)', 'T': '(~self.Timo)'}
PE = '~@B.BP_Pessoa.'; DA = '~@B.BP_Davor.'; HH = '(%sHud (~self.Davor))' % DA
def D(t): return '(~@S.Delay :~Duration %.2f)' % t
def dur(t): return round(1.15 + len(t) * .056, 2)
def F(q, t, extra=.2, grito=False, esp=True): d = dur(t); return '(%sFala %s "%s" %s %s)%s' % (PE, Q[q], t, d, 'true' if grito else 'false', D(d + extra) if esp else '')
def L(t, extra=.4): d = dur(t) + .6; return '(~self.Legenda "%s" %s) %s' % (t, d, D(d + extra))
def A(q, c, rep=False, mix=.25, v=1.0): return '(%sToca %s "%s" %s %s %s)' % (PE, Q[q], c, 'true' if rep else 'false', mix, v)
def P(a, b, la, lb, d, fov=45, esp=None): f = lambda v: v if isinstance(v, str) else vec(*v); return '(~self.Plano %s %s %s %s %s %s)%s' % (f(a), f(b), f(la), f(lb), d, fov, D(esp) if esp else '')
def Poe(q, x, y, yaw): return '(~self.Poe %s %s %s %s)' % (Q[q], x, y, yaw)
def Olha(q, alvo): return '(set %sOlhaOn %s true) (set %sOlhaP %s %s)' % (PE, Q[q], PE, Q[q], alvo if isinstance(alvo, str) else vec(*alvo))
def OlhaQ(q, r): return Olha(q, '(~Actor.K2_GetActorLocation %s)' % Q[r])
def Vai(q, x, y, v=170): return '(%sVai %s %s %s)' % (PE, Q[q], vec(x, y, 0), v)
def Fade(v, vel=2.0): return '(set ~self.FadeAlvo %s) (set ~self.FadeVel %s)' % (v, vel)
def S2(n, v=1.0, p=1.0): return som(n, v, p)
def Esc(i, a, b): return '(~self.Escolha %d "%s" "%s")' % (i, a, b)
def Mus(i): return '(set ~self.Mus %d)' % i
def Obj(t): return '(~TextBlock.SetText :~self (~@B.W_HUD.Objetivo %s) :~InText "%s")' % (HH, t)
def Dica(t): return '(~TextBlock.SetText :~self (~@B.W_HUD.Dica %s) :~InText "%s")' % (HH, t)
CAR = lambda a, b: '(if (~self.Carinho) %s (else %s))' % (a, b)
P1, P2, P3, PE_ = (900, 10000), (-900, 22000), (700, 34000), (0, 45000)

def diretor():
    n = 'BP_Diretor'; bp(n, U.Actor); PES = OBJ('BP_Pessoa')
    for v, t in (('Davor', OBJ('BP_Davor')), ('Zuri', PES), ('Brugo', PES), ('Sevel', PES), ('Timo', PES), ('Cam', 'CameraActor Object Reference'), ('CA', 'Vector Structure'), ('CB', 'Vector Structure'), ('OA', 'Vector Structure'), ('OB', 'Vector Structure'), ('CT', 'Float'), ('CD', 'Float'), ('Cine', 'Boolean'), ('FadeAlvo', 'Float'), ('FadeVel', 'Float'), ('FadeOp', 'Float'), ('LegAte', 'Float'), ('LegOp', 'Float'), ('Escolhendo', 'Integer'), ('Opcao', 'Integer'), ('EscT', 'Float'), ('EscOp', 'Float'), ('Mira', 'Float'), ('Carinho', 'Boolean'), ('Poupou', 'Boolean'), ('Fase', 'Integer'), ('Papo', 'Integer'), ('Mus', 'Integer'), ('M0', 'AudioComponent Object Reference'), ('M1', 'AudioComponent Object Reference'), ('M2', 'AudioComponent Object Reference'), ('Pt', 'Vector Structure'), ('Onda2', 'Boolean'), ('Barra', 'Float'), ('Viu1', 'Boolean'), ('Viu2', 'Boolean'), ('Viu3', 'Boolean'), ('Aqui', 'Vector Structure'), ('Teste', 'Integer'), ('TT', 'Float')): var(n, v, t)
    fn(n, 'Chao', 'Plano', 'Poe', 'Legenda', 'Escolha', 'Solta', 'Prende', 'Brota', 'Luz', 'Marca')
    V = ':type "Vector Structure"'; Fl = ':type "Float"'
    dsl(n, '''(fn ~Chao (params (P %s)) (returns (Ponto %s))
 (bind (hit deu) (~@S.LineTraceSingle :~Start (~@M.MakeVector (.x P) (.y P) 9000.0) :~End (~@M.MakeVector (.x P) (.y P) -9000.0) :~TraceChannel "TraceTypeQuery1" :~bTraceComplex true))
 (bind (bb io tt dd lo ip no) (~@G.BreakHitResult hit))
 (return (~@M.MakeVector (.x P) (.y P) (+ (.z P) (.z ip)))))''' % (V, V), 'Chao'); compila(n)
    dsl(n, '''(fn ~Plano (params (A %(V)s) (B %(V)s) (LA %(V)s) (LB %(V)s) (Dur %(F)s) (Fov %(F)s))
 (set ~self.CA (~self.Chao A)) (set ~self.CB (~self.Chao B)) (set ~self.OA (~self.Chao LA)) (set ~self.OB (~self.Chao LB)) (set ~self.CT 0.0) (set ~self.CD Dur)
 (~CameraComponent.SetFieldOfView (~CameraActor.CameraComponent (~self.Cam)) Fov))''' % dict(V=V, F=Fl), 'Plano')
    dsl(n, '''(fn ~Poe (params (Quem :type "%s") (X %s) (Y %s) (Yaw %s))
 (bind foi (~Actor.K2_SetActorLocationAndRotation Quem (~self.Chao (~@M.MakeVector X Y 90.0)) (~@M.MakeRotator 0.0 0.0 Yaw) false true)) (set ~@B.BP_Pessoa.Indo Quem false) (set ~@B.BP_Pessoa.OlhaOn Quem false))''' % (PES, Fl, Fl, Fl), 'Poe')
    dsl(n, '''(fn ~Legenda (params (Texto :type "String") (Dur %s)) (set ~self.LegAte (+ %s Dur)) (~TextBlock.SetText :~self (~@B.W_HUD.Legenda %s) :~InText (~KismetTextLibrary.Conv_StringToText Texto)))''' % (Fl, AGORA, HH), 'Legenda')
    dsl(n, '''(fn ~Escolha (params (Id :type "Integer") (A :type "String") (B :type "String")) (set ~self.Escolhendo Id) (set ~self.Opcao 0) (set ~self.Mira 0.0) (set ~self.EscT 0.0)
 (~TextBlock.SetText :~self (~@B.W_HUD.TxtA %(H)s) :~InText (~KismetTextLibrary.Conv_StringToText (~@T.Concat_StrStr "1   " A))) (~TextBlock.SetText :~self (~@B.W_HUD.TxtB %(H)s) :~InText (~KismetTextLibrary.Conv_StringToText (~@T.Concat_StrStr "2   " B))) %(S)s)''' % dict(H=HH, S=S2('escolha', .7)), 'Escolha')
    TODOS = ['Z', 'B', 'S']
    dsl(n, '(fn ~Solta (set ~self.Cine false) (set ~DACine (~self.Davor) false) (~PEMuda (~self.Davor) 0) (~PlayerController.SetControlRotation :~self (~@G.GetPlayerController 0) :~NewRotation (~@M.MakeRotator 0.0 -8.0 (.yaw (~Actor.K2_GetActorRotation (~self.Davor))))) (~PlayerController.SetViewTargetWithBlend :~self (~@G.GetPlayerController 0) :~NewViewTarget (~self.Davor) :~BlendTime 1.3 :~BlendFunc "VTBlend_Cubic") %s)'.replace('~DA', DA).replace('~PE', PE) % ' '.join('(%sMuda %s 0)' % (PE, Q[q]) for q in TODOS), 'Solta')
    dsl(n, '(fn ~Prende (set ~self.Cine true) (set ~DACine (~self.Davor) true) (set ~DAPede (~self.Davor) false) (~PEMuda (~self.Davor) 6) (~PlayerController.SetViewTargetWithBlend :~self (~@G.GetPlayerController 0) :~NewViewTarget (~self.Cam) :~BlendTime 0.0) %s)'.replace('~DA', DA).replace('~PE', PE) % ' '.join('(%sMuda %s 6)' % (PE, Q[q]) for q in TODOS), 'Prende')
    caso = lambda i, b: '(:~%d (bind s%d (~|SpawnActorFromClass :~Class "%s/%s.%s_C" :~SpawnTransform (~@M.MakeTransform onde (~@M.MakeRotator 0.0 0.0 (+ Ang 180.0)) (1 1 1)) :~CollisionHandlingOverride "AlwaysSpawn")) (set ~@B.BP_Soterrado.Vaga s%d Ang))' % (i, i, BPD, b, b, i)
    dsl(n, '''(fn ~Brota (params (Ang %s) (Dist %s) (Tipo :type "Integer"))
 (bind onde (~self.Chao (~@M.Add_VectorVector (~@M.MakeVector (.x (~Actor.K2_GetActorLocation (~self.Davor))) (.y (~Actor.K2_GetActorLocation (~self.Davor))) 92.0) (~@M.Multiply_VectorFloat (~@M.GetForwardVector (~@M.MakeRotator 0.0 0.0 Ang)) Dist))))
 (switch ~int (mod Tipo 6) %s))''' % (Fl, Fl, ' '.join(caso(i, 'BP_S_' + x) for i, x in enumerate(('batM', 'saqM', 'conM', 'batcon', 'saqbat', 'consaq')))), 'Brota')
    dsl(n, '''(fn ~Marca (params (Dt %s))
 (bind liga (and (not (~self.Cine)) (== (~self.Fase) 2)))
 (if liga (bind (pos ok) (~WidgetLayoutLibrary.ProjectWorldLocationToWidgetPosition :~PlayerController (~@G.GetPlayerController 0) :~WorldLocation (~@M.Add_VectorVector (~self.Pt) (0 0 260)) :~bPlayerViewportRelative true))
  (~Widget.SetRenderTranslation (~@B.W_HUD.Marco %s) pos) (~Widget.SetRenderTranslation (~@B.W_HUD.MarcoT %s) (~@M.Add_Vector2DVector2D pos (~@M.MakeVector2D 0.0 20.0)))
  (~TextBlock.SetText :~self (~@B.W_HUD.MarcoT %s) :~InText (~KismetTextLibrary.Conv_StringToText (~@T.Concat_StrStr (~@T.Conv_IntToString (~@M.FTrunc (/ (~@M.Vector_Distance2D (~Actor.K2_GetActorLocation (~self.Davor)) (~self.Pt)) 100.0))) " m")))
  (~Widget.SetRenderOpacity (~@B.W_HUD.Marco %s) (~@M.SelectFloat 0.95 0.0 ok)) (~Widget.SetRenderOpacity (~@B.W_HUD.MarcoT %s) (~@M.SelectFloat 0.95 0.0 ok))
  (else (~Widget.SetRenderOpacity (~@B.W_HUD.Marco %s) 0.0) (~Widget.SetRenderOpacity (~@B.W_HUD.MarcoT %s) 0.0))))''' % ((Fl,) + (HH,) * 7), 'Marca')
    for e in ('Cena1', 'Depois1', 'Conversa', 'Olhar1', 'Olhar2', 'Olhar3', 'Cena3', 'Cena5', 'Depois2', 'Onda'): dsl(n, '(event ~%s _)' % e, 'EventGraph')
    log('edit', str(tool(BT, 'SetVariableInstanceEditable', blueprint=ref(n), variableName='Teste', bInstanceEditable=True))[:200]); [tool(BT, 'SetVariableInstanceEditable', blueprint=ref(n), variableName=x, bInstanceEditable=True) for x in ('Escolhendo', 'Carinho', 'Poupou')]
    compila(n); cenas(n); batida(n); compila(n)

def cenas(n):
    J = lambda *a: '\n '.join(a)
    ev = {}
    ev['Cena1'] = J('(~self.Prende)', Mus(1), Poe('Z', 0, 0, 90), '(%sPrende (~self.Zuri) true)' % PE, '(bind fz (~Actor.K2_SetActorLocation (~self.Zuri) (0 0 82) false true))', A('Z', 'sentado', True, 0), Poe('B', -460, -550, 62), A('B', 'parado', True, 0), Poe('S', 520, -700, 122), A('S', 'parado', True, 0), Poe('D', 10, 265, -90), A('D', 'deitado', True, 0),
        P((-2600, 3400, 900), (-1500, 2300, 520), (200, -2500, 900), (100, -900, 300), 7.5, 52), Fade(0, .7), D(5.6), L('Areia branca até onde a vista alcança. E alguém caído no meio dela.', -1.2),
        P((250, 520, 30), (130, 430, 38), (10, 250, 25), (10, 250, 30), 5, 38, 3.6), Fade(1, 2.2), D(1.0), S2('coracao', .8), D(.9), S2('coracao', .8), D(.6),
        '(~SceneComponent.SetVisibility :~self (~Character.Mesh (~self.Davor)) :~bNewVisibility false)', P((12, 215, 24), (12, 214, 28), (0, 0, 110), (0, 0, 128), 9, 72), Fade(.3, 3), D(.7), Fade(1, 5), D(.5), Fade(.15, 3), D(.5), Fade(.9, 6), D(.3), Fade(0, 2.5), D(1.1),
        A('Z', 'sentadoFala', True, .3), F('Z', "Sehn'va oruvei, ah?"), L('Você nunca ouviu essa língua. Mesmo assim, entende cada palavra.'), F('Z', 'Finalmente acordou, hein?'),
        P((10, 220, 34), (10, 220, 34), (0, 0, 128), (-320, -420, 110), 1.6, 70, 2.1), P((10, 220, 34), (10, 220, 36), (-320, -420, 110), (380, -520, 115), 2.0, 70, 2.5),
        '(~SceneComponent.SetVisibility :~self (~Character.Mesh (~self.Davor)) :~bNewVisibility true)', A('D', 'acordar', False, 0), P((170, 420, 70), (120, 380, 95), (10, 265, 45), (10, 262, 95), 4, 54, 3.1), A('D', 'ajoelha', True, .35), F('D', 'O quê... Onde eu tô? Quem é você?'),
        P((-120, 170, 125), (-95, 140, 130), (0, 0, 122), (0, 0, 126), 6, 36), A('Z', 'sentado', True, .3), D(1.1), A('Z', 'sentadoFala', True, .3), F('Z', 'Cemitério de Pedras. Você perdeu o ar e apagou no meio do caminho.'), A('Z', 'sentado', True, .3),
        P((130, 90, 112), (95, 120, 108), (10, 265, 104), (10, 265, 106), 12, 38), D(.5), Esc(1, 'Dizer que está tudo bem', 'Não lembro de nada'))
    ev['Depois1'] = J(CAR(J(F('D', 'Eu não lembro de nada. Nem de você.'), P((-110, 150, 120), (-60, 110, 125), (0, 0, 122), (0, 0, 126), 5, 34), A('Z', 'sentado', True, .3), D(1.0), F('Z', 'Nada? Nem do seu nome?'), F('Z', 'Tá. Respira. A gente vai devagar.')),
                          J(F('D', 'Tô bem. Foi só... cansaço.'), P((-110, 150, 120), (-60, 110, 125), (0, 0, 122), (0, 0, 126), 5, 34), A('Z', 'sentadoDeboche', True, .3), D(.9), F('Z', 'Cansaço. Aham.'), F('Z', 'Todo mundo tira um cochilo no meio do cemitério.'))),
        A('D', 'levanta', False, .3), Poe('Z', 130, 120, 130), '(%sPrende (~self.Zuri) false)' % PE, A('Z', 'parado', True, 0), P((-260, 480, 120), (-220, 520, 150), (40, 230, 70), (60, 210, 105), 5, 46, 1.7), A('D', 'olhamaos', True, .3), Olha('Z', (10, 265, 0)), L('Davor. É assim que chamam esse corpo.'),
        CAR(J(Vai('Z', 70, 195), D(1.0), P((270, 350, 150), (235, 330, 150), (40, 228, 128), (40, 228, 132), 8, 40), A('Z', 'mao', True, .3), OlhaQ('D', 'Z'), F('Z', 'Eu sou a Zuri. Você é o Davor. Isso já dá pra começar, né?'), A('Z', 'carinho', True, .3), F('Z', 'Fica do meu lado. Se a areia te assustar, segura em mim.')),
            J(P((330, 390, 150), (290, 370, 150), (70, 190, 128), (70, 190, 132), 8, 42), A('Z', 'bracos', True, .3), OlhaQ('D', 'Z'), F('Z', 'Você tá olhando pra própria mão faz um minuto.'), A('Z', 'deboche', True, .3), F('Z', 'Ela continua com cinco dedos, se ajuda.'))),
        A('Z', 'parado', True, .3), Vai('B', -190, 190, 190), P((330, 120, 160), (300, 160, 165), (-100, 200, 130), (-90, 215, 140), 7, 48), D(1.6), OlhaQ('B', 'D'), OlhaQ('D', 'B'), A('B', 'fala', True, .3), F('B', 'Que bicho te mordeu? Bora, Davor. A carga não anda sozinha.', grito=False), A('B', 'parado', True, .3),
        P((420, 620, 170), (330, 560, 160), (60, 200, 110), (60, 200, 110), 6, 50), A('Z', 'aponta', True, .3), CAR(F('Z', 'A prancha te conhece. Sobe devagar que eu vou junto.'), F('Z', 'A prancha tá ali. Ou esqueceu como sobe também?')), A('Z', 'parado', True, .3), Poe('D', 10, 300, 90), A('D', 'parado', True, .2),
        '(~self.Solta)', Mus(0), '(set ~self.Fase 1)', '(set ~self.Papo 0)', Obj('Suba na prancha'), Dica('Q sobe na prancha     WASD anda     Mouse olha     Shift corre'))
    B = lambda a, b: CAR(a, b); X = lambda q, t, **k: F(q, t, esp=False, **k)
    papos = [
        J(B(X('Z', 'Isso. Joelho solto, olha pra longe. Eu tô do seu lado.'), X('Z', 'Nossa. Já vi pedra com mais jogo de cintura.')), Dica('Shift gasta impulso     Espaço pula     F olha de perto     Q desce')),
        B(J(X('Z', 'Tá sentindo? A areia canta quando a prancha acerta a linha.'), D(4.2), X('D', 'Ela canta mesmo.')), J(X('Z', 'Você surfava isso de olho fechado. Hoje tá de olho fechado?'), D(4.4), X('B', 'Deixa ele, Zuri.'))),
        B(X('Z', 'Ali, a planta vermelha. Para do lado e aperta F, você vai gostar.'), X('Z', 'Vai parar em cada mato agora? Tá. Aperta F, turista.')),
        X('B', 'Tá surfando que nem criança hoje, Davor.'),
        B(X('Z', 'De noite as ilhas do cemitério rangem. Eu contava elas pra dormir.'), X('Z', 'E esse silêncio todo? Você nunca cala a boca.')),
        B(J(X('Z', 'Você tá indo bem. De verdade.'), D(2.8), X('D', 'Tô pegando o jeito...')), J(X('D', 'Tô pegando o jeito...'), D(2.6), X('Z', 'Vinte anos de prancha e tá pegando o jeito. Que orgulho.'))),
        X('Z', 'Tá quieto demais.')]
    ev['Conversa'] = '(switch ~int (~self.Papo) %s)' % ' '.join('(:~%d %s)' % (i, p) for i, p in enumerate(papos))
    ev['Olhar1'] = B(J(X('D', 'Dá pra comer isso?'), D(2.4), X('Z', 'Dá! É azeda e gelada por dentro. Era a sua preferida.'), D(4.2), L('A fruta é azeda e gelada. O corpo dele já sabia o gosto.')), J(X('D', 'Dá pra comer isso?'), D(2.4), X('Z', 'Você já comeu umas mil. Mas pergunta, vai. Tá uma graça.'), D(4.4), L('A fruta é azeda e gelada. O corpo dele já sabia o gosto.')))
    ev['Olhar2'] = B(J(X('D', 'Isso aqui é uma placa?'), D(2.6), X('Z', 'Marca de caçador. O traço de baixo aponta a cidade. Quer que eu te ensine?')), J(X('D', 'Isso aqui é uma placa?'), D(2.6), X('Z', 'Marca de caçador. Você que me ensinou a ler essa. Engraçado, né?')))
    ev['Olhar3'] = J('(set ~@B.BP_Davor.CuraMul (~self.Davor) 2.4)', '(set ~@B.BP_Davor.Impulso (~self.Davor) 1.0)', S2('acerto', .8), X('D', 'Tá brilhando.'), D(2.1), B(X('Z', 'Cristal de impulso. Encosta na prancha... viu? Ela acordou.'), X('Z', 'Cristal de impulso. Brilha, faz a prancha andar. Anotou?')))
    ev['Cena3'] = J('(set ~self.Fase 3)', '(~self.Prende)', Mus(1), '(set ~self.Aqui (~Actor.K2_GetActorLocation (~self.Davor)))', *['(%sSobe %s false)' % (PE, Q[q]) for q in 'DZBS'], *['(~SceneComponent.K2_SetRelativeRotation :~self (~Character.Mesh %s) :~NewRotation (~@M.MakeRotator 0.0 0.0 -90.0)) %s' % (Q[q], A(q, 'guarda', True, .2)) for q in 'DZBS'])
    r = lambda x, y, z: '(~@M.Add_VectorVector (~@M.MakeVector (.x (~self.Aqui)) (.y (~self.Aqui)) 0.0) (~@M.MakeVector %s %s %s))' % (x, y, z)
    rp = lambda q, x, y, yaw: '(~self.Poe %s (+ (.x (~self.Aqui)) %s) (+ (.y (~self.Aqui)) %s) %s)' % (Q[q], x, y, yaw)
    ev['Cena3'] += J('', rp('D', 0, 0, 90), rp('Z', 170, -90, 80), rp('B', -190, -110, 100), rp('S', 60, -260, 90), P(r(260, 330, 95), r(200, 290, 100), r(40, -20, 110), r(40, -20, 115), 5, 44), A('Z', 'guarda', True, .3), F('Z', 'Para. Tem calor debaixo da areia.'),
        P(r(-60, 470, 16), r(-40, 430, 22), r(0, 0, 80), r(0, 0, 100), 3, 54), '(set ~@B.BP_Davor.Tremor (~self.Davor) 1.0)', S2('surge', .8, .6), D(1.5), P(r(-620, 620, 420), r(-520, 700, 360), r(0, 0, 40), r(0, 0, 80), 4, 56),
        *['(~self.Brota %s %s %d) %s' % (a, d, i, D(.13)) for i, (a, d) in enumerate(((20, 330), (75, 300), (130, 340), (190, 360), (250, 420), (315, 350)))], F('Z', 'Soterrados! Eles cercaram a gente!', .1, True), P(r(150, -210, 170), r(120, -190, 165), r(0, 120, 110), r(0, 160, 110), 3, 58), F('B', 'Então vem, seus vermes!', -.5, True),
        '(~self.Solta)', '(set ~@B.BP_Davor.EmLuta (~self.Davor) true)', '(set ~@B.BP_Davor.Mortos (~self.Davor) 0)', '(set ~@B.BP_Davor.ProxAtaque (~self.Davor) (+ %s 2.6))' % AGORA, '(set ~self.Fase 4)', '(set ~self.Onda2 false)', Mus(2), Obj('Derrote os Soterrados'), Dica('Clique ataca     Clique direito golpe forte     Espaço esquiva     E contra-ataca'))
    ev['Cena5'] = J('(set ~self.Fase 5)', '(set ~@B.BP_Davor.EmLuta (~self.Davor) false)', '(set ~@B.BP_Davor.LentoF (~self.Davor) 0.25)', '(set ~@B.BP_Davor.LentoAte (~self.Davor) (+ %s 1.6))' % REAL, D(1.9), Fade(1, 3), D(.8), '(~self.Prende)', Mus(1), '(set ~self.Aqui (~Actor.K2_GetActorLocation (~self.Davor)))',
        '(set ~self.Timo (~|SpawnActorFromClass :~Class "%s/BP_S_Timo.BP_S_Timo_C" :~SpawnTransform (~@M.MakeTransform (~@M.Add_VectorVector (~self.Aqui) (0 260 20)) (~@M.MakeRotator 0.0 0.0 -90.0) (1 1 1)) :~CollisionHandlingOverride "AlwaysSpawn"))' % BPD, D(.1), rp('T', 0, 250, -90), A('T', 'ferido', True, 0), rp('D', 0, 0, 90), A('D', 'parado', True, 0), rp('Z', 230, -60, 110), A('Z', 'parado', True, 0), rp('B', -260, -40, 70), A('B', 'parado', True, 0), rp('S', 420, 380, 200), A('S', 'parado', True, 0),
        P(r(230, 520, 70), r(190, 480, 76), r(0, 160, 85), r(0, 150, 95), 6, 46), Fade(0, 1.5), D(1.2), F('Z', 'Cuidado. Esse ainda respira.'), P(r(-150, 60, 130), r(-90, 110, 105), r(0, 250, 75), r(0, 250, 80), 9, 38), L('O capuz caiu. É um rapaz da sua idade.'), F('T', 'Davor...? É você mesmo.'), P(r(120, 180, 120), r(90, 170, 125), r(0, 0, 140), r(0, 0, 142), 4, 36, 1.8), P(r(-90, 120, 90), r(-60, 140, 85), r(0, 250, 78), r(0, 250, 80), 6, 34), F('T', 'Vai. Faz logo.'), Esc(2, 'Poupar', 'Finalizar'))
    ev['Depois2'] = J('(if (~self.Poupou) ' + J(A('D', 'mao', True, .4), P(r(-330, 330, 175), r(-290, 300, 165), r(20, 110, 75), r(20, 120, 75), 7, 50), D(1.0), F('D', 'Timo...'), F('T', 'Você lembrou.'), P(r(60, 60, 150), r(110, 100, 145), r(420, 380, 130), r(420, 380, 135), 1.6, 42), A('S', 'golpe3', False, .1), D(.45), S2('corte2', .9), A('T', 'morto', True, .1), S2('impacto2', 1), D(.4), A('S', 'parado', True, .4), D(1.1), L('Sével não diz nada. Só abaixa a lâmina.'), P(r(-90, 170, 150), r(-110, 140, 150), r(-260, -40, 150), r(-260, -40, 152), 6, 46), A('B', 'fala', True, .3), F('B', 'Soterrado vivo volta com mais dez. Você sabe disso.')) + '(else ' + J(P(r(-330, 330, 175), r(-290, 300, 165), r(20, 110, 75), r(20, 120, 75), 7, 50), A('D', 'pesado', False, .15), D(.55), S2('corte1', 1), S2('impacto1', 1), A('T', 'morto', True, .1), Fade(.8, 6), D(.7), Fade(0, 1.5), D(1.2), L('Dois meninos correndo na areia. Um deles era você.'), A('D', 'ajoelha', True, .4), P(r(130, 190, 90), r(110, 170, 95), r(0, 0, 95), r(0, 0, 95), 6, 38), F('D', 'Eu... eu conhecia ele.'), A('B', 'fala', True, .3), F('B', 'Todo mundo conhecia. Ele que escolheu a areia.')) + '))',
        P(r(70, 90, 150), r(95, 70, 150), r(230, -60, 142), r(230, -60, 145), 7, 40), A('Z', 'parado', True, .3), OlhaQ('Z', 'D'), CAR(J(A('Z', 'carinho', True, .3), F('Z', 'Vem. Não precisa falar nada agora.')), J(A('Z', 'bracos', True, .3), F('Z', 'O Davor que eu conheço teria feito uma piada. Quem é você?'))), Fade(1, 1.2), D(1.6),
        CAR(L('Zuri guardou o seu segredo. O caminho até Cimalta continua.'), L('Zuri não acreditou em você. O caminho até Cimalta continua.')), D(1.5), '(~@G.OpenLevel :~LevelName "Despertar")')
    for k, v in ev.items(): dsl(n, '(event ~%s\n %s)' % (k, v), 'EventGraph')

def batida(n):
    PC = '(~@G.GetPlayerController 0)'; W_ = '~@B.W_HUD.'
    def tecla(*k): return '(or %s)' % ' '.join('(~PlayerController.WasInputKeyJustPressed %s "%s")' % (PC, x) for x in k)
    dsl(n, '''(event ~self.ReceiveBeginPlay
 (set ~self.FadeOp 1.0) (set ~self.FadeAlvo 1.0) (set ~self.FadeVel 2.0) (set ~self.Barra 1.0)
 (set ~self.Cam (~|SpawnActorFromClass :~Class "/Script/Engine.CameraActor" :~SpawnTransform (~@M.MakeTransform (0 900 300) (~@M.MakeRotator 0.0 0.0 -90.0) (1 1 1)) :~CollisionHandlingOverride "AlwaysSpawn"))
 (set ~CameraComponent.bConstrainAspectRatio (~CameraActor.CameraComponent (~self.Cam)) false)
 (set ~self.M0 (~@G.SpawnSound2D :~Sound "SSmus_calma.mus_calma" :~VolumeMultiplier 0.01 :~bAutoDestroy false)) (set ~self.M1 (~@G.SpawnSound2D :~Sound "SSmus_misterio.mus_misterio" :~VolumeMultiplier 0.01 :~bAutoDestroy false)) (set ~self.M2 (~@G.SpawnSound2D :~Sound "SSmus_luta.mus_luta" :~VolumeMultiplier 0.01 :~bAutoDestroy false))
 (set ~self.VM (1 1 1))
 (~@S.Delay :~Duration 0.35)
 (set ~self.Davor (cast ~@B.BP_Davor (~@G.GetPlayerCharacter 0)))
 (set ~self.Zuri (cast ~@B.BP_Pessoa (~@G.GetActorOfClass "BB/BP_Zuri.BP_Zuri_C"))) (set ~self.Brugo (cast ~@B.BP_Pessoa (~@G.GetActorOfClass "BB/BP_Brugo.BP_Brugo_C"))) (set ~self.Sevel (cast ~@B.BP_Pessoa (~@G.GetActorOfClass "BB/BP_Sevel.BP_Sevel_C")))
 (if (== (~self.Teste) 0) (~self.Cena1) (else (~self.Solta) (set ~self.FadeAlvo 0.0) (set ~self.Fase 2) (set ~self.Papo 7) (~PESobe (~self.Davor) true)
   (bind ondeT (~self.Chao (0 44000 120))) (bind foiT (~Actor.K2_SetActorLocation (~self.Davor) ondeT false true)))))'''.replace('(set ~self.VM (1 1 1))\n', '').replace('SS', SOM).replace('BB/', BPD + '/').replace('~PE', PE), 'EventGraph')
    prox = '(~@M.Vector_Distance2D (~Actor.K2_GetActorLocation (~self.Davor)) %s)'
    Y = '(.y (~Actor.K2_GetActorLocation (~self.Davor)))'
    lim = [700, 4200, 8000, 14000, 18500, 27000, 40500]
    dsl(n, '''(event ~self.ReceiveTick (params (DeltaSeconds))
 (bind g (~@G.GetGlobalTimeDilation)) (bind rd (/ DeltaSeconds (~@M.FMax g 0.02)))
 (if (~self.Cine)
  (set ~self.CT (+ (~self.CT) DeltaSeconds)) (bind u0 (~@M.FClamp (/ (~self.CT) (~@M.FMax (~self.CD) 0.05)) 0.0 1.0)) (bind u (* (* u0 u0) (- 3.0 (* 2.0 u0))))
  (bind h (~@G.GetTimeSeconds))
  (bind cp (~@M.Add_VectorVector (~@M.VLerp (~self.CA) (~self.CB) u) (~@M.MakeVector (* 1.2 (~@M.Sin (* h 0.9))) (* 1.2 (~@M.Sin (* h 1.17))) (* 1.0 (~@M.Sin (* h 1.4))))))
  (bind cl (~@M.VLerp (~self.OA) (~self.OB) u))
  (bind fc (~Actor.K2_SetActorLocationAndRotation (~self.Cam) cp (~@M.FindLookAtRotation cp cl) false true)))
 (bind cinef (~@M.SelectFloat 1.0 0.0 (~self.Cine)))
 (if (~@S.IsValid (~self.Davor)) (if (~@S.IsValid (~DAHud (~self.Davor)))
  (set ~self.FadeOp (~@M.FInterpTo_Constant (~self.FadeOp) (~self.FadeAlvo) DeltaSeconds (~self.FadeVel))) (~Widget.SetRenderOpacity (~WFade HH) (~self.FadeOp))
  (set ~self.Barra (~@M.FInterpTo (~self.Barra) cinef rd 4.0)) (~Widget.SetRenderOpacity (~WBarraT HH) (~self.Barra)) (~Widget.SetRenderOpacity (~WBarraB HH) (~self.Barra))
  (set ~self.LegOp (~@M.FInterpTo (~self.LegOp) (~@M.SelectFloat 1.0 0.0 (< (~@G.GetTimeSeconds) (~self.LegAte))) rd 7.0)) (~Widget.SetRenderOpacity (~WFaixa HH) (~self.LegOp))
  (set ~self.EscOp (~@M.FInterpTo (~self.EscOp) (~@M.SelectFloat 1.0 0.0 (> (~self.Escolhendo) 0)) rd 6.0))
  (~Widget.SetRenderOpacity (~WEscA HH) (* (~self.EscOp) (~@M.SelectFloat 1.0 0.78 (== (~self.Opcao) 0)))) (~Widget.SetRenderOpacity (~WEscB HH) (* (~self.EscOp) (~@M.SelectFloat 1.0 0.78 (== (~self.Opcao) 1))))
  (bind ea (~@M.SelectFloat 1.05 0.98 (== (~self.Opcao) 0))) (bind eb (~@M.SelectFloat 1.05 0.98 (== (~self.Opcao) 1))) (~Widget.SetRenderScale (~WEscA HH) (~@M.MakeVector2D ea ea)) (~Widget.SetRenderScale (~WEscB HH) (~@M.MakeVector2D eb eb))
  (~self.Marca DeltaSeconds)))
 (~AudioComponent.SetVolumeMultiplier (~self.M0) (~@M.SelectFloat 0.42 0.01 (== (~self.Mus) 0))) (~AudioComponent.SetVolumeMultiplier (~self.M1) (~@M.SelectFloat 0.45 0.01 (== (~self.Mus) 1))) (~AudioComponent.SetVolumeMultiplier (~self.M2) (~@M.SelectFloat 0.5 0.01 (== (~self.Mus) 2)))
 (if (> (~self.Escolhendo) 0)
  (set ~self.EscT (+ (~self.EscT) rd))
  (bind (mx my) (~PlayerController.GetInputMouseDelta PC)) (set ~self.Mira (~@M.FClamp (+ (~self.Mira) mx) -12.0 12.0))
  (if (or (< (~self.Mira) -6.0) TA) (set ~self.Opcao 0)) (if (or (> (~self.Mira) 6.0) TB) (set ~self.Opcao 1))
  (bind n1 T1) (bind n2 T2) (if n1 (set ~self.Opcao 0)) (if n2 (set ~self.Opcao 1))
  (if (and (> (~self.EscT) 0.6) (or n1 n2 TC)) (bind qual (~self.Escolhendo)) (set ~self.Escolhendo 0) SACERTO
   (if (== qual 1) (set ~self.Carinho (== (~self.Opcao) 1)) (~self.Depois1) (else (set ~self.Poupou (== (~self.Opcao) 0)) (~self.Depois2)))))
 (switch ~int (~self.Fase)
  (:~0 _)
  (:~1 (if (~PENaPrancha (~self.Davor)) (set ~self.Fase 2) (set ~self.Pt (~self.Chao (P1X P1Y 0))) OBJ2))
  (:~2 (bind y YY)
   (if (< (~self.Papo) 7) (bind lim (select ~int (~self.Papo) LIM)) (if (and (> y lim) (== (+ (+ (~PEFalaAte (~self.Zuri)) (~PEFalaAte (~self.Brugo))) (~PEFalaAte (~self.Davor))) 0.0)) (~self.Conversa) (set ~self.Papo (+ (~self.Papo) 1))))
   (bind efe TF)
   (if (and (not (~self.Viu1)) efe (< PX1 1100.0)) (set ~self.Viu1 true) (~self.Olhar1))
   (if (and (not (~self.Viu2)) efe (< PX2 1300.0)) (set ~self.Viu2 true) (~self.Olhar2))
   (if (and (not (~self.Viu3)) efe (< PX3 1000.0)) (set ~self.Viu3 true) (~self.Olhar3))
   (if (< y P1L) (set ~self.Pt (~self.Chao (P1X P1Y 0))) (elif (< y P2L) (set ~self.Pt (~self.Chao (P2X P2Y 0)))) (elif (< y P3L) (set ~self.Pt (~self.Chao (P3X P3Y 0)))) (else (set ~self.Pt (~self.Chao (0 PEY 0)))))
   (if (> y PEY) (~self.Cena3)))
  (:~3 _)
  (:~4 (if (and (not (~self.Onda2)) (>= (~DAMortos (~self.Davor)) 4)) (set ~self.Onda2 true) (~self.Onda))
   (if (>= (~DAMortos (~self.Davor)) 10) (~self.Cena5)))
  (:~5 _)))'''.replace('~DA', DA).replace('~PE', PE).replace('~W', W_).replace(' HH)', ' ' + HH + ')').replace('GetInputMouseDelta PC)', 'GetInputMouseDelta ' + PC + ')').replace(W_ + 'idget', '~Widget')
        .replace('TA)', tecla('A', 'Left', 'Gamepad_DPad_Left') + ')').replace('TB)', tecla('D', 'Right', 'Gamepad_DPad_Right') + ')').replace('n1 T1)', 'n1 ' + tecla('One', 'NumPadOne') + ')').replace('n2 T2)', 'n2 ' + tecla('Two', 'NumPadTwo') + ')').replace('n2 TC)', 'n2 ' + tecla('LeftMouseButton', 'SpaceBar', 'E', 'Gamepad_FaceButton_Bottom') + ')').replace('efe TF)', 'efe ' + tecla('F', 'Gamepad_FaceButton_Right') + ')')
        .replace('SACERTO', S2('acerto', .5)).replace('YY)', Y + ')').replace('LIM)', ' '.join(':~%d %s.0' % (i, v) for i, v in enumerate(lim)) + ')').replace('OBJ2', Obj('Atravesse as dunas até Cimalta'))
        .replace('PX1', prox % vec(P1[0], P1[1], 0)).replace('PX2', prox % vec(P2[0], P2[1], 0)).replace('PX3', prox % vec(P3[0], P3[1], 0)).replace('P1L', str(P1[1] + 300) + '.0').replace('P2L', str(P2[1] + 300) + '.0').replace('P3L', str(P3[1] + 300) + '.0')
        .replace('P1X', str(P1[0] - 650)).replace('P1Y', str(P1[1])).replace('P2X', str(P2[0] + 750)).replace('P2Y', str(P2[1])).replace('P3X', str(P3[0] - 350)).replace('P3Y', str(P3[1])).replace('PEY', str(PE_[1])), 'EventGraph')
    dsl(n, '(event ~Onda %s)' % (F('B', 'Tem mais vindo!', esp=False, grito=True) + ' '.join('(~self.Brota (~@M.RandomFloatInRange %s %s) %s %d) %s' % (a, a + 50, d, i, D(.35)) for i, (a, d) in enumerate(((10, 340), (100, 320), (190, 360), (280, 340)), 6))), 'EventGraph')
