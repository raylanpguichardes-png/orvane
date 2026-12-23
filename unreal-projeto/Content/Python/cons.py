import importlib, orv, re; importlib.reload(orv); from orv import *
AT = U.AssetToolsHelpers.get_asset_tools(); EA = U.EditorAssetLibrary; BL = U.BlueprintEditorLibrary; BT = 'BlueprintToolsets.BlueprintToolset'
BPD = '/Game/Orvane/BP'
def full(n): return n if '.' in n else ((n if n.startswith('/') else BPD + '/' + n) + '.' + n.split('/')[-1])
def ref(n): return {'refPath': full(n)}
def bp(n, pai):
    p = BPD + '/' + n
    if EA.does_asset_exist(p): return EA.load_asset(p)
    f = U.BlueprintFactory(); f.set_editor_property('parent_class', pai); b = AT.create_asset(n, BPD, U.Blueprint, f); log('criei', n); return b
def cls(n): return EA.load_blueprint_class(BPD + '/' + n)
SDS = U.get_engine_subsystem(U.SubobjectDataSubsystem); FL = U.SubobjectDataBlueprintFunctionLibrary
def subs(b): return [(h, FL.get_object(SDS.k2_find_subobject_data_from_handle(h))) for h in SDS.k2_gather_subobject_data_for_blueprint(b)]
def comp(b, nome, c, pai=None):
    for h, o in subs(b):
        if o and o.get_name() in (nome + '_GEN_VARIABLE', nome): return o
    hs = subs(b); dono = hs[0][0]
    if pai:
        for h, o in hs:
            if o and o.get_name() in (pai + '_GEN_VARIABLE', pai): dono = h
    h, e = SDS.add_new_subobject(U.AddNewSubobjectParams(parent_handle=dono, new_class=c, blueprint_context=b)); SDS.rename_subobject(h, U.Text(nome))
    return FL.get_object(SDS.k2_find_subobject_data_from_handle(h))
def var(n, nome, tipo):
    r = tool(BT, 'AddVariable', blueprint=ref(n), variableName=nome, typeName=tipo)
    if 'ERRO' in str(r) and 'exist' not in str(r).lower() and 'already' not in str(r).lower() and 'uso' not in str(r).lower(): log('var', n, nome, str(r)[:300])
def fn(n, *nomes):
    for x in nomes:
        r = tool(BT, 'AddFunctionGraph', blueprint=ref(n), graphName=x)
        if 'ERRO' in str(r): log('fn', n, x, str(r)[:300])
SUB = {'@M.': 'KismetMathLibrary.', '@G.': 'GameplayStatics.', '@S.': 'KismetSystemLibrary.', '@A.': 'KismetArrayLibrary.', '@T.': 'KismetStringLibrary.', '@B.': BPD + '/'}
def pre(s):
    def r(m):
        x = m.group(1)
        for k, v in SUB.items(): x = x.replace(k, v) if x.startswith(k) else x
        return '`' + x + '`'
    return re.sub(r'~([@\w./|]+)', r, s)
ERR = []
def dsl(n, texto, scope=''):
    r = str(tool(DSL, 'Write', assetPath=full(n), dsl=pre(texto), scope=scope)); ruim = 'ERRO' in r or '"error' in r.lower()
    if ruim: ERR.append(n); log('DSL', n, scope, r.replace('\\n', '\n')[:2600])
    else:
        w = re.findall(r'"warnings?":\s*\[(.*?)\]', r)
        log('dsl ok', n, scope, (w[0][:400] if w and w[0] else ''))
    return not ruim
def compila(n):
    b = EA.load_asset(BPD + '/' + n); r = str(tool(BT, 'CompileBlueprint', blueprint=ref(n))); log('compila', n, r.replace('\\n', '\n')[:900]); EA.save_loaded_asset(b)
def padrao(n, **k):
    d = U.get_default_object(cls(n))
    for a, v in k.items():
        try: d.set_editor_property(a, v)
        except Exception as e: log('padrao', n, a, str(e)[:200])
# (if a .. (elif b ..) (else ..))  ->  o else entra dentro do elif, como o dialeto pede
_tok = re.compile(r'\s+|"(?:\\.|[^"\\])*"|:?`(?:\\.|[^`\\])*`|[()\[\]]|[^\s()\[\]"`]+')
def _ler(s):
    pilha = [[]]
    for m in _tok.finditer(s):
        t = m.group(0)
        if t.isspace():
            if '\n' in t: pilha[-1].append('\n')
            continue
        if t in '([': pilha.append([t])
        elif t in ')]': x = pilha.pop(); pilha[-1].append(x)
        else: pilha[-1].append(t)
    if len(pilha) != 1: raise Exception('parenteses: sobra %d perto de %s' % (len(pilha) - 1, str(pilha[-1])[:200]))
    return pilha[0]
def _cab(x): return x[1] if isinstance(x, list) and len(x) > 1 and isinstance(x[1], str) else ''
def _arr(x):
    if not isinstance(x, list): return x
    x = [_arr(i) for i in x]
    if _cab(x) in ('if', 'elif'):
        for i, k in enumerate(x):
            if _cab(k) == 'elif' and any(_cab(r) in ('elif', 'else') for r in x[i + 1:]): return _arr(x[:i] + [k + x[i + 1:]])
    return x
def _esc(x):
    if not isinstance(x, list): return x
    f = ')' if x[0] == '(' else ']'; r = x[0]
    for i in x[1:]: r += '\n ' if i == '\n' else ('' if r[-1] in '([ ' or r.endswith('\n ') else ' ') + _esc(i)
    return r + f
def nivela(s): return ' '.join(_esc(_arr(x)) if x != '\n' else '\n' for x in _ler(s))
_pre0 = pre
def pre(s): return nivela(_pre0(s))
