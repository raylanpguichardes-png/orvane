# Orvane: ao abrir o projeto, monta a cena do despertar se ela ainda nao existe
# (ou se o arquivo orvane_montar.py mudou desde a ultima montagem).
import unreal, os, json, time, traceback
_P = unreal.SystemLibrary.get_project_directory()
_S = os.path.join(_P, 'Content', 'Python', 'orvane_montar.py')
_E = os.path.join(_P, 'Saved', 'orvane_estado.json')
_L = os.path.join(_P, 'Saved', 'orvane_log.txt')
_st = {'t': 0.0, 'on': False}

def _visto():
    try:
        return json.load(open(_E)).get('mtime')
    except Exception:
        return None

def _tick(dt):
    if _st['on'] or time.time() - _st['t'] < 3:
        return
    _st['t'] = time.time()
    try:
        if unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets():
            return
        m = os.path.getmtime(_S)
        if _visto() == m:
            return
        _st['on'] = True
        os.makedirs(os.path.dirname(_E), exist_ok=True)
        json.dump({'mtime': m}, open(_E, 'w'))
        ns = {'__name__': 'orvane_montar', 'PROJ': _P, 'LOG': _L}
        exec(compile(open(_S, encoding='utf-8').read(), _S, 'exec'), ns)
    except Exception:
        open(_L, 'a', encoding='utf-8').write(traceback.format_exc())
    finally:
        _st['on'] = False

_h = unreal.register_slate_post_tick_callback(_tick)
