# Orvane: areia, impacto, passos, rastro da prancha e vento (Niagara)
from cons import *
NS = 'NiagaraToolsets.NiagaraToolset_System'; TE = '/Niagara/DefaultAssets/Templates/Emitters/'; PO = '/Game/Orvane/Mat/M_Po.M_Po'
ST = {'f': '/Script/Niagara.NiagaraFloat', 'i': '/Script/Niagara.NiagaraInt32', 'v2': '/Script/CoreUObject.Vector2f', 'v3': '/Script/CoreUObject.Vector3f', 'c': '/Script/CoreUObject.LinearColor'}
SC = {'SpawnBurst_Instantaneous': 'EmitterUpdateScript', 'SpawnRate': 'EmitterUpdateScript', 'InitializeParticle': 'ParticleSpawnScript', 'ShapeLocation': 'ParticleSpawnScript', 'AddVelocity': 'ParticleSpawnScript'}
def val(t, v): return {'f': lambda: {'value': v}, 'i': lambda: {'value': v}, 'v2': lambda: dict(zip('xy', v)), 'v3': lambda: dict(zip('xyz', v)), 'c': lambda: dict(zip('rgba', v))}[t]()
class Sis:
    def __init__(s, n):
        p = '/Game/Orvane/FX/' + n
        if not EA.does_asset_exist(p): tool(NS, 'CreateNiagaraSystem', assetName=n, assetPath='/Game/Orvane/FX', templateSystem=None)
        s.p = p; s.s = {'refPath': p + '.' + n}; s.ex = str(tool(NS, 'GetSystemSummary', system=s.s))
    def em(s, nome, tpl, **k):
        if '"%s"' % nome not in s.ex: tool(NS, 'AddEmitter', system=s.s, templateEmitter={'refPath': TE + tpl + '.' + tpl}, emitterName=nome)
        s.e = nome; r = tool(NS, 'SetRendererData', rendererRef={'system': s.s, 'emitterName': nome, 'rendererIndex': 0}, rendererData={'propertyValues': json.dumps({'Material': {'refPath': PO}})}); 
        if 'ERRO' in str(r): log('rend', nome, str(r)[:300])
    def set(s, mod, nome, t, v):
        q = nome if isinstance(nome, list) else [nome]
        r = tool(NS, 'SetStackInputData', stackInputRef={'system': s.s, 'emitterName': s.e, 'scriptName': SC.get(mod, 'ParticleUpdateScript'), 'moduleName': mod, 'inputNameStack': q}, inputData={'struct': {'refPath': ST[t]}, 'value': val(t, v)})
        if 'ERRO' in str(r): log('nia', s.p, s.e, mod, q, str(r)[:260])
    def liga(s, mod, on):
        r = tool(NS, 'SetModuleEnabled', moduleRef={'system': s.s, 'emitterName': s.e, 'scriptName': SC.get(mod, 'ParticleUpdateScript'), 'moduleName': mod}, bEnabled=on)
        if 'ERRO' in str(r): log('liga', mod, str(r)[:300])
    def jorro(s, nome, n, vida, tam, vel, cone, grav, arr, cor, risco=False):
        s.em(nome, 'DirectionalBurst'); s.set('SpawnBurst_Instantaneous', 'Spawn Count', 'i', n); I = 'InitializeParticle'
        s.set(I, 'Lifetime Min', 'f', vida[0]); s.set(I, 'Lifetime Max', 'f', vida[1]); a, b = tam; a = a if isinstance(a, tuple) else (a, a); b = b if isinstance(b, tuple) else (b, b)
        s.set(I, 'Sprite Size Min', 'v2', a); s.set(I, 'Sprite Size Max', 'v2', b); s.set(I, 'Color', 'c', cor); V = 'AddVelocity'
        s.set(V, ['Velocity Speed', 'Minimum'], 'f', vel[0]); s.set(V, ['Velocity Speed', 'Maximum'], 'f', vel[1]); s.set(V, 'Cone Axis', 'v3', (0, 0, 1)); s.set(V, 'Cone Angle', 'f', cone)
        s.set('GravityForce', 'Gravity', 'v3', (0, 0, grav)); s.set('Drag', ['Drag', 'Minimum'], 'f', arr); s.set('Drag', ['Drag', 'Maximum'], 'f', arr * 1.6); s.liga('ScaleSpriteSizeBySpeed', risco)
    def sopro(s, nome, taxa, vida, tam, vel, raio, cor):
        s.em(nome, 'Fountain'); I = 'InitializeParticle'; s.set('SpawnRate', 'SpawnRate', 'f', taxa); s.set(I, 'Lifetime Min', 'f', vida[0]); s.set(I, 'Lifetime Max', 'f', vida[1]); s.set(I, 'Uniform Sprite Size Min', 'f', tam[0]); s.set(I, 'Uniform Sprite Size Max', 'f', tam[1]); s.set(I, 'Color', 'c', cor)
        s.set('ShapeLocation', 'Sphere Radius', 'f', raio); s.set('AddVelocity', ['Velocity Speed', 'Minimum'], 'f', vel[0]); s.set('AddVelocity', ['Velocity Speed', 'Maximum'], 'f', vel[1]); s.set('AddVelocity', 'Cone Axis', 'v3', (1, .15, .03)); s.set('AddVelocity', 'Cone Angle', 'f', 9.0); s.set('GravityForce', 'Gravity', 'v3', (0, 0, -4)); s.set('Drag', 'Drag', 'f', .05)
    def fim(s): EA.save_asset(s.p); log('efeito', s.p, str(tool(NS, 'GetSystemCompileState', system=s.s))[:160])
AR = (1.45, 1.22, .95)
def efeitos():
    s = Sis('NS_Areia'); s.jorro('Po', 26, (.7, 1.6), (70, 180), (120, 620), 85, -70, 2.2, AR + (.34,)); s.jorro('Graos', 70, (.5, 1.1), ((3, 7), (6, 15)), (320, 950), 42, -980, .3, AR + (1,), True); s.fim()
    s = Sis('NS_Impacto'); s.jorro('Faisca', 24, (.12, .34), ((4, 22), (7, 52)), (600, 1900), 180, -300, 2.0, (7, 3.6, 1.1, 1), True); s.jorro('Clarao', 2, (.06, .11), (70, 130), (0, 5), 180, 0, 0, (6, 4.2, 2.0, .55)); s.jorro('Po', 8, (.3, .7), (45, 120), (100, 420), 180, -40, 2.5, AR + (.4,)); s.fim()
    s = Sis('NS_Passo'); s.jorro('Po', 5, (.35, .8), (20, 55), (25, 120), 75, -20, 2.0, AR + (.35,)); s.fim()
    s = Sis('NS_Rastro'); s.jorro('Po', 7, (.4, 1.05), (40, 125), (110, 420), 66, -120, 1.6, AR + (.46,)); s.jorro('Graos', 14, (.35, .75), ((3, 6), (5, 13)), (220, 620), 52, -980, .3, AR + (1,), True); s.fim()
    s = Sis('NS_Vento'); s.sopro('Veu', 9, (2.2, 4.0), (240, 520), (480, 900), 1500, AR + (.085,)); s.sopro('Graos', 75, (1.4, 2.8), (2.2, 5), (600, 1300), 1300, AR + (.8,)); s.fim()
