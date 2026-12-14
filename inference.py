"""Forward pass shared in format with Spora Android (no sklearn required at runtime)."""
from math import exp, isfinite, tanh


def probability(model, values):
    state = []
    for f in model['features']:
        v = values[f['key']]
        if f['kind'] == 'number':
            if not isfinite(v) or not f['min'] <= v <= f['max']:
                raise ValueError(f"{f['label']} di luar rentang formulir")
            state.append((v-f['mean'])/f['scale'])
        else:
            options = [o['value'] for o in f['options']]
            if v not in options:
                raise ValueError(f"Pilihan {f['label']} tidak dikenal")
            state.extend(float(o == v) for o in options)
    act = model.get('activation', 'relu')
    *hidden, final = model['layers']
    for layer in hidden:
        next_state = []
        for weights, bias in zip(zip(*layer['weights'], strict=True), layer['bias'], strict=True):
            z = sum(v*w for v, w in zip(state, weights, strict=True)) + bias
            next_state.append(tanh(z) if act == 'tanh' else max(0., z))
        state = next_state
    logit = sum(v*w[0] for v,w in zip(state, final['weights'], strict=True)) + final['bias'][0]
    em = exp(-abs(logit))
    return 1/(1+em) if logit >= 0 else em/(1+em)
