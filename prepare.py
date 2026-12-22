"""Restore the bundled search index. Download optional local inference files only with --ai."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / 'rookvision' / 'knowledge.sqlite'
ADDON = ROOT / 'blender' / 'rook_vision_tutor'
INDEX_HASH = '8ee150eca3c9e456412cc8fb0a0684ccf52f05a59b6e8e6c4bf7dffdddc57ca6'
MODEL_HASH = '9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031'
CPU_HASH = '1c61e1b217253870cd32b1f8b066c8d9873776b30a3f26720f33468361dd78f8'
MODEL = ROOT / 'models' / 'Qwen3-0.6B-Q8_0.gguf'
CPU = ROOT / 'runtime' / 'llama'

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as file:
        for block in iter(lambda: file.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def install(stream, dest, expected):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as work:
        tmp = Path(work) / 'download'
        with tmp.open('wb') as file:
            shutil.copyfileobj(stream, file, 1024 * 1024)
        if digest(tmp) != expected:
            raise ValueError(f'Unexpected SHA-256 for {dest.name}. Original left untouched.')
        os.replace(tmp, dest)

def prepare():
    (ROOT / 'runtime').mkdir(exist_ok=True)
    if not INDEX.is_file():
        with gzip.open(INDEX.with_suffix('.sqlite.gz'), 'rb') as db:
            install(db, INDEX, INDEX_HASH)
    target = ADDON / INDEX.name
    if not target.is_file():
        with INDEX.open('rb') as db:
            install(db, target, digest(INDEX))
    print('Local search index ready.')

def download(url, dest, expected):
    if dest.exists():
        if digest(dest) != expected:
            raise ValueError(f'{dest} has a different checksum. Move it aside before retrying.')
        return
    print('Downloading', dest.name, flush=True)
    request = urllib.request.Request(url, headers={'User-Agent': 'ROOK-Blender-Tutor-Setup'})
    with urllib.request.urlopen(request, timeout=120) as stream:
        install(stream, dest, expected)

def setup_ai():
    download('https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/main/' + MODEL.name,
             MODEL, MODEL_HASH)
    if not (CPU / 'llama-completion.exe').is_file():
        archive = CPU.parent / 'llama-b12977-bin-win-cpu-x64.zip'
        if not archive.exists():
            req = urllib.request.Request('https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b12977',
                                         headers={'User-Agent':'ROOK-Blender-Tutor-Setup'})
            with urllib.request.urlopen(req, timeout=60) as f:
                assets = json.load(f)['assets']
            item = next((a for a in assets if a.get('digest') == 'sha256:' + CPU_HASH or
                         a['name'] == archive.name), None)
            if not item:
                raise ValueError('Find the b12977 Windows x64 CPU package using README.md.')
            download(item['browser_download_url'], archive, CPU_HASH)
        if digest(archive) != CPU_HASH:
            raise ValueError('Unexpected llama.cpp archive. Check the version and SHA-256.')
        with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory(dir=CPU.parent) as work:
            z.extractall(work)
            exe = next(Path(work).rglob('llama-completion.exe'))
            shutil.copytree(exe.parent, CPU, dirs_exist_ok=True)
    print('Model verified and llama-completion.exe present. Run Check.bat.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ai', action='store_true', help='Download Qwen3 and Windows x64 llama.cpp once')
    args = parser.parse_args()
    try:
        prepare()
        if args.ai:
            setup_ai()
    except (OSError, ValueError, StopIteration, zipfile.BadZipFile) as error:
        raise SystemExit(f'Setup incomplete. See README.md for offline installation. {error}')
