# Orvane: base das pessoas, balao, HUD
from cons import *
import traceback, time
W = U.get_editor_subsystem(U.WidgetBlueprintEditorSubsystem); UI = '/Game/Orvane/UI/'; SOM = '/Game/Orvane/Som/'
def T(n): return EA.load_asset(UI + n)
def som(n, v=1.0, p=1.0): return '(~@G.PlaySound2D :~Sound "%s%s.%s" :~VolumeMultiplier %s :~PitchMultiplier %s)' % (SOM, n, n, v, p)
def rgb(r, g, b, a=1.0): return U.LinearColor(r, g, b, a)
def slate(c): return U.SlateColor(c)
def fonte(tb, t, cor, contorno=0):
    f = tb.get_editor_property('font'); ff = T('F_Orvane')
    f.set_editor_property('font_object', ff); f.set_editor_property('size', t)
    if contorno:
        o = f.get_editor_property('outline_settings'); o.set_editor_property('outline_size', contorno); o.set_editor_property('outline_color', rgb(.02, .03, .07, 1)); f.set_editor_property('outline_settings', o)
    tb.set_editor_property('font', f); tb.set_editor_property('color_and_opacity', slate(cor))
def pincel(img, w, h, caixa=0, cor=None):
    b = U.SlateBrush(); b.set_editor_property('resource_object', img); b.set_editor_property('image_size', U.DeprecateSlateVector2D(x=w, y=h) if hasattr(U, 'DeprecateSlateVector2D') else U.Vector2D(w, h))
    if caixa: b.set_editor_property('draw_as', U.SlateBrushDrawType.BOX); b.set_editor_property('margin', U.Margin(caixa, caixa, caixa, caixa))
    if cor: b.set_editor_property('tint_color', slate(cor))
    return b
class Tela:
    def __init__(s, n):
        p = BPD + '/' + n; s.n = n; s.b = EA.load_asset(p) if EA.does_asset_exist(p) else W.create_widget_blueprint(BPD, n, U.UserWidget); s.nova = not W.get_widgets(s.b) or True; s.w = {}
        for i in (W.get_widgets(s.b).get_editor_property('widgets') if hasattr(W.get_widgets(s.b), 'get_editor_property') else []): s.w[str(i.get_editor_property('widget_name'))] = i.get_editor_property('widget')
    def add(s, c, nome, pai=None, v=True):
        if nome in s.w: return s.w[nome]
        r = W.create_and_add_widget(s.b, c, nome, s.w.get(pai), 9999); x = r.get_editor_property('widget'); s.w[nome] = x
        if v: W.toggle_widget_as_variable(s.b, x, True, True)
        return x
    def pos(s, nome, anc, off, al=(0, 0), auto=False, z=0):
        sl = s.w[nome].get_editor_property('slot'); sl.set_anchors(U.Anchors(minimum=U.Vector2D(anc[0], anc[1]), maximum=U.Vector2D(anc[2], anc[3]))); sl.set_offsets(U.Margin(*off)); sl.set_alignment(U.Vector2D(*al)); sl.set_auto_size(auto); sl.set_z_order(z)
    def fim(s): log('tela', s.n, W.compile_widget_blueprint(s.b)); EA.save_loaded_asset(s.b)
def balao():
    t = Tela('W_Balao'); t.add(U.VerticalBox, 'Raiz', None, False); f = t.add(U.Border, 'Fundo', 'Raiz'); f.set_editor_property('background', pincel(T('balao'), 256, 256, .30)); f.set_editor_property('brush_color', rgb(1, 1, 1)); f.set_editor_property('padding', U.Margin(34, 20, 34, 24))
    t.add(U.VerticalBox, 'Col', 'Fundo', False); n = t.add(U.TextBlock, 'Nome', 'Col'); fonte(n, 17, rgb(.75, .22, .08)); x = t.add(U.TextBlock, 'Texto', 'Col'); fonte(x, 23, rgb(.035, .025, .045)); x.set_editor_property('wrap_text_at', 420.0)
    r = t.add(U.Image, 'Rabo', 'Raiz'); r.set_editor_property('brush', pincel(T('rabo'), 40, 44)); s = r.get_editor_property('slot'); s.set_horizontal_alignment(U.HorizontalAlignment.H_ALIGN_CENTER); s.set_padding(U.Margin(0, -7, 0, 0)); t.fim()
def hud():
    t = Tela('W_HUD'); t.add(U.CanvasPanel, 'Raiz', None, False); pr = rgb(0, 0, 0)
    def im(n, tex, anc, off, al=(0, 0), z=0, cor=None, op=1.0):
        i = t.add(U.Image, n, 'Raiz'); i.set_editor_property('brush', pincel(T(tex) if tex else None, 256, 256, 0, cor)); i.set_render_opacity(op); t.pos(n, anc, off, al, False, z)
    im('Fade', None, (0, 0, 1, 1), (0, 0, 0, 0), z=1, cor=pr, op=1.0); im('Dano', 'dano', (0, 0, 1, 1), (0, 0, 0, 0), z=2, op=0.0); im('BarraT', None, (0, 0, 1, 0), (0, 0, 0, 92), z=3, cor=pr, op=0.0); im('BarraB', None, (0, 1, 1, 1), (0, -92, 0, 92), z=3, cor=pr, op=0.0)
    def tx(n, tam, cor, anc, off, al, just=None, txt='', z=5, pai='Raiz', larg=0):
        x = t.add(U.TextBlock, n, pai); fonte(x, tam, cor, 2); x.set_editor_property('text', U.Text(txt))
        if just: x.set_editor_property('justification', just)
        if larg: x.set_editor_property('wrap_text_at', float(larg))
        if pai == 'Raiz': t.pos(n, anc, off, al, True, z)
        return x
    C = U.TextJustify.CENTER; br = rgb(1, .98, .93)
    b = t.add(U.Border, 'Faixa', 'Raiz'); b.set_editor_property('background', pincel(T('caixa'), 256, 256, .20)); b.set_editor_property('brush_color', rgb(1, 1, 1)); b.set_editor_property('padding', U.Margin(44, 18, 44, 18)); b.set_render_opacity(0.0); t.pos('Faixa', (.5, 1, .5, 1), (0, -112, 0, 0), (.5, 1), True, 6)
    x = tx('Legenda', 23, rgb(1, .93, .76), 0, 0, 0, C, '', pai='Faixa', larg=860)
    tx('Objetivo', 20, br, (0, 0, 0, 0), (44, 34, 0, 0), (0, 0)); tx('Combo', 46, rgb(1, .62, .22), (1, .42, 1, .42), (-70, 0, 0, 0), (1, .5), U.TextJustify.RIGHT); tx('Dica', 20, br, (.5, 1, .5, 1), (0, -40, 0, 0), (.5, 1), C)
    tx('RotVida', 15, br, (0, 1, 0, 1), (46, -104, 0, 0), (0, 0), txt='Vida'); tx('RotImp', 15, br, (0, 1, 0, 1), (46, -60, 0, 0), (0, 0), txt='Impulso')
    for n, y, c in (('VidaB', -80, rgb(.86, .20, .10)), ('ImpB', -36, rgb(.98, .66, .22))):
        p = t.add(U.ProgressBar, n, 'Raiz'); p.set_editor_property('fill_color_and_opacity', c); p.set_editor_property('percent', 1.0); t.pos(n, (0, 1, 0, 1), (46, y, 260, 14), (0, 0), False, 5)
    t.add(U.VerticalBox, 'Prompt', 'Raiz'); t.w['Prompt'].set_render_opacity(0.0); t.pos('Prompt', (.5, .62, .5, .62), (0, 0, 0, 0), (.5, .5), True, 8); t.add(U.Overlay, 'PO', 'Prompt', False); i = t.add(U.Image, 'TeclaI', 'PO'); i.set_editor_property('brush', pincel(T('tecla'), 118, 118)); l = t.add(U.TextBlock, 'Letra', 'PO'); fonte(l, 46, rgb(.05, .03, .05)); l.set_editor_property('text', U.Text('E'))
    s = l.get_editor_property('slot'); s.set_horizontal_alignment(U.HorizontalAlignment.H_ALIGN_CENTER); s.set_vertical_alignment(U.VerticalAlignment.V_ALIGN_CENTER); t.w['PO'].get_editor_property('slot').set_horizontal_alignment(U.HorizontalAlignment.H_ALIGN_CENTER)
    a = t.add(U.TextBlock, 'Acao', 'Prompt'); fonte(a, 24, br, 3); a.set_editor_property('justification', C); p = t.add(U.ProgressBar, 'Tempo', 'Prompt'); p.set_editor_property('fill_color_and_opacity', rgb(1, .45, .12)); p.get_editor_property('slot').set_padding(U.Margin(0, 8, 0, 0))
    for n, x0, al, tt in (('EscA', -14, 1, 'TxtA'), ('EscB', 14, 0, 'TxtB')):
        b = t.add(U.Border, n, 'Raiz'); b.set_editor_property('background', pincel(T('caixa'), 256, 256, .20)); b.set_editor_property('brush_color', rgb(1, 1, 1, .94)); b.set_editor_property('padding', U.Margin(34, 22, 34, 22)); b.set_render_opacity(0.0); t.pos(n, (.5, 1, .5, 1), (x0, -128, 0, 0), (al, 1), True, 9); tx(tt, 22, br, 0, 0, 0, C, '', pai=n, larg=420)
    t.fim()
OBJ_ = lambda n: BPD + '/' + n + ' Object Reference'
def pessoa():
    b = bp('BP_Pessoa', U.Character)
    for n, t in (('Anims', 'Map of Name to AnimSequence Object Reference'), ('AnimAtual', 'Name'), ('FalaAte', 'Float'), ('Quem', 'String'), ('TextoAlvo', 'String'), ('Letras', 'Float'), ('AltBalao', 'Float'), ('AnimFim', 'Float'), ('Mont', 'AnimMontage Object Reference'), ('Bal', OBJ_('W_Balao'))): var('BP_Pessoa', n, t)
    pr = comp(b, 'Prancha', U.StaticMeshComponent, 'CollisionCylinder'); pr.set_editor_property('static_mesh', EA.load_asset('/Game/Orvane/Cenario/Soltos/soltos/StaticMeshes/prancha')); pr.set_editor_property('relative_location', U.Vector(0, 0, -86)); pr.set_editor_property('relative_rotation', U.Rotator(roll=0, pitch=0, yaw=90)); pr.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); pr.set_editor_property('visible', False)
    bl = comp(b, 'Balao', U.WidgetComponent, 'CollisionCylinder'); bl.set_editor_property('widget_class', cls('W_Balao')); bl.set_editor_property('space', U.WidgetSpace.SCREEN); bl.set_editor_property('draw_at_desired_size', True); bl.set_editor_property('pivot', U.Vector2D(.5, 1)); bl.set_editor_property('relative_location', U.Vector(0, 0, 122)); bl.set_editor_property('visible', False); bl.set_collision_profile_name('NoCollision')
    fn('BP_Pessoa', 'Toca', 'Loco', 'Fala', 'OlhaPara'); compila('BP_Pessoa')
    dsl('BP_Pessoa', '''(fn ~Toca (params (Clipe :type "Name") (Repete :type "Boolean") (Mistura :type "Float") (Vel :type "Float"))
 (bind (seq achou) (~BlueprintMapLibrary.Map_Find (~self.Anims) Clipe))
 (if achou
  (set ~self.AnimAtual Clipe)
  (bind mont (~AnimInstance.PlaySlotAnimationAsDynamicMontage :~self (~SkeletalMeshComponent.GetAnimInstance (~self.Mesh)) :~Asset seq :~SlotNodeName "DefaultSlot" :~BlendInTime Mistura :~BlendOutTime Mistura :~InPlayRate Vel :~LoopCount (select ~bool Repete :~true 99999 :~false 1) :~BlendOutTriggerTime 0.0)) (set ~self.Mont mont) (set ~self.AnimFim (select ~bool Repete :~true 0.0 :~false (- (+ (~@G.GetTimeSeconds) (/ (~AnimSequenceBase.GetPlayLength seq) Vel)) 0.07)))))''', 'Toca')
    dsl('BP_Pessoa', '''(fn ~Loco (params (Clipe :type "Name") (Mistura :type "Float"))
 (if (~KismetMathLibrary.NotEqual_NameName (~self.AnimAtual) Clipe) (~self.Toca Clipe true Mistura 1.0)))''', 'Loco')
    dsl('BP_Pessoa', '''(fn ~Fala (params (Texto :type "String") (Dur :type "Float") (Grito :type "Boolean"))
 (set ~self.TextoAlvo Texto) (set ~self.Letras 0.0) (set ~self.FalaAte (+ (~@G.GetTimeSeconds) Dur))
 (if (not (~@S.IsValid (~self.Bal))) (set ~self.Bal (~|CreateWidget :~Class "%s" :~OwningPlayer (~@G.GetPlayerController 0))) (~UserWidget.AddToViewport (~self.Bal) 1) (~UserWidget.SetAlignmentInViewport (~self.Bal) (~@M.MakeVector2D 0.5 1.0)))
 (~TextBlock.SetText :~self (~@B.W_Balao.Nome (~self.Bal)) :~InText (~KismetTextLibrary.Conv_StringToText (~self.Quem)))
 (~TextBlock.SetText :~self (~@B.W_Balao.Texto (~self.Bal)) :~InText "")
 (if Grito (~Border.SetBrushFromTexture :~self (~@B.W_Balao.Fundo (~self.Bal)) :~Texture "/Game/Orvane/UI/balao_grito.balao_grito") (else (~Border.SetBrushFromTexture :~self (~@B.W_Balao.Fundo (~self.Bal)) :~Texture "/Game/Orvane/UI/balao.balao")))
 (~Widget.SetVisibility :~self (~self.Bal) :~InVisibility "HitTestInvisible") (~Widget.SetRenderOpacity (~self.Bal) 0.0)
 %s)''' % (BPD + '/W_Balao.W_Balao_C', som('balao', .7)), 'Fala')
    dsl('BP_Pessoa', '''(fn ~OlhaPara (params (Ponto :type "Vector Structure") (Vel :type "Float"))
 (bind r (~@M.FindLookAtRotation (~self.K2_GetActorLocation) Ponto))
 (bind alvo (~@M.MakeRotator 0.0 0.0 (.yaw r)))
 (bind ok (~self.K2_SetActorRotation (~@M.RInterpTo (~self.K2_GetActorRotation) alvo (~@G.GetWorldDeltaSeconds) Vel) false)))''', 'OlhaPara')
    compila('BP_Pessoa')
