"""One-time, explicitly approved migration of the authors' legacy checkpoint."""
import hashlib
import io
import os
from pathlib import Path
import tempfile
import urllib.request
import zipfile

OFFICIAL = 'https://raw.githubusercontent.com/jayg996/BTC-ISMIR19/master/test/btc_model_large_voca.pt'
MAX_SIZE = 32 * 1024 * 1024


def paths(source):
    original = Path(source) / 'test' / 'btc_model_large_voca.pt'
    if not original.is_file() or not 100_000 <= original.stat().st_size <= MAX_SIZE:
        raise ValueError('Missing/invalid original BTC model: ' + str(original))
    digest = hashlib.sha256(original.read_bytes()).hexdigest()
    return original, original.with_name('btc_model_large_voca.safe-' + digest + '.pt')


def safe_load(path):
    import torch
    import numpy as np
    # Older official checkpoint metadata may contain NumPy arrays/scalars.
    allowed = [np.ndarray, np.dtype, np.core.multiarray._reconstruct,
               np.core.multiarray.scalar]
    allowed += [type(np.dtype(t)) for t in ('float16', 'float32', 'float64', 'int32', 'int64')]
    with torch.serialization.safe_globals(allowed):
        return torch.load(path, map_location='cpu', weights_only=True)


def tensor_payload(ckpt):
    import torch
    import numpy as np
    from collections.abc import Mapping
    if not isinstance(ckpt, Mapping) or not isinstance(ckpt.get('model'), Mapping):
        raise ValueError('Unexpected BTC checkpoint structure')
    state = {}
    for key, value in ckpt['model'].items():
        if not isinstance(key, str) or type(value) not in (torch.Tensor, torch.nn.Parameter):
            raise ValueError('Unexpected BTC state entry')
        if value.layout != torch.strided:
            raise ValueError('Unexpected sparse BTC tensor')
        state[key] = value.detach().cpu().contiguous().clone()
    if not state:
        raise ValueError('Empty BTC model')
    payload = {'model': state}
    for key in ('mean', 'std'):
        a = np.asarray(ckpt[key])
        if a.dtype.kind not in 'fiu' or a.size == 0 or a.size > 100000 or not np.all(np.isfinite(a)):
            raise ValueError('Invalid BTC normalization: ' + key)
        if key == 'std' and np.any(a <= 0):
            raise ValueError('Invalid BTC standard deviation')
        payload[key] = torch.tensor(a.copy())
    return payload


def load_checkpoint(source):
    original, converted = paths(source)
    selected = original if zipfile.is_zipfile(original) else converted
    if not selected.is_file() or not zipfile.is_zipfile(selected):
        raise RuntimeError('Legacy BTC checkpoint needs migration. Use Settings > BTC AI > Fix.')
    return safe_load(selected)


def prepare(source):
    import torch
    original, converted = paths(source)
    if zipfile.is_zipfile(original):
        tensor_payload(safe_load(original))
        print('BTC checkpoint already uses modern format.', flush=True)
        return
    if converted.is_file():
        try:
            tensor_payload(safe_load(converted))
            print('Using existing converted BTC checkpoint.', flush=True)
            return
        except Exception:
            print('Cached conversion invalid; checking original again.', flush=True)
    local = original.read_bytes()
    print('Verifying the installed model against the original GitHub repository...', flush=True)
    req = urllib.request.Request(OFFICIAL, headers={'User-Agent': 'ChordStudio BTC repair'})
    with urllib.request.urlopen(req, timeout=60) as response:
        if not response.geturl().startswith('https://raw.githubusercontent.com/'):
            raise RuntimeError('Unexpected download location; refusing legacy conversion.')
        reference = response.read(MAX_SIZE + 1)
    if len(reference) > MAX_SIZE or not hashlib.sha256(reference).digest() == hashlib.sha256(local).digest():
        raise RuntimeError('Model does not match the authors\' current official file; refusing conversion.')
    print('Official model matched. SHA256:', hashlib.sha256(local).hexdigest(), flush=True)
    print('WARNING: legacy PyTorch deserialization can execute arbitrary code.\n'
          'Only continue if you trust the original BTC authors and model.\n'
          'This one-time operation uses the verified bytes, then saves tensors only.\n'
          'Normal inference continues using weights_only=True.', flush=True)
    if input('Convert the verified original BTC checkpoint now? [y/N] ').strip().lower() != 'y':
        raise RuntimeError('Conversion declined; other engines remain available.')
    payload = tensor_payload(torch.load(io.BytesIO(local), map_location='cpu', weights_only=False))
    # Save and validate a new ZIP checkpoint without touching the original.
    fd, name = tempfile.mkstemp(prefix='btc-conversion-', suffix='.pt', dir=original.parent)
    os.close(fd)
    tmp = Path(name)
    try:
        torch.save(payload, tmp, _use_new_zipfile_serialization=True)
        tensor_payload(safe_load(tmp))
        os.replace(tmp, converted)
    finally:
        tmp.unlink(missing_ok=True)
    print('BTC checkpoint conversion OK.', flush=True)
