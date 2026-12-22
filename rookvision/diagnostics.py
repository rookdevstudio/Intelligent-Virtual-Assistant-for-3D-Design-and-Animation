"""Non-invasive dependency self check. Does not capture or access network."""
import importlib.util, sys, shutil
from .mind import load_model
from .context_link import read_context

def checks():
    rows=[('Python',sys.version.split()[0]),('Operating system',sys.platform),('Windows capture','Available to test' if sys.platform=='win32' else 'Windows required for UI Automation')]
    try:
        model=load_model();rows.append(('ROOK-MIND weights',f"Loaded • {len(model['labels'])} intents"))
    except Exception:rows.append(('ROOK-MIND weights','Missing or invalid; re-extract the ZIP'))
    for name,label in [('PIL','Screenshot library'),('pywinauto','Windows accessibility'),('pyttsx3','Voice library'),('pytesseract','OCR Python wrapper')]:
        try: found=importlib.util.find_spec(name) is not None
        except (ValueError,ImportError):found=False
        rows.append((label,'Installed' if found else 'Not installed'))
    rows.append(('Tesseract executable','Found on PATH' if shutil.which('tesseract') else 'Not on PATH (optional OCR)'))
    rows.append(('Blender context','Fresh local snapshot' if read_context() else 'Not connected / expired (optional)'))
    rows.append(('Cloud AI','Not required'))
    return rows
