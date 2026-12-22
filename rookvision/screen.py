"""Windows primary display capture and foreground accessibility tree."""
import sys, ctypes
from .core import Element, valid_box

def dpi_awareness():
    if sys.platform=='win32':
        try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception: ctypes.windll.user32.SetProcessDPIAware()

def grab():
    from PIL import ImageGrab
    return ImageGrab.grab().convert('RGB')

def foreground_handle():
    if sys.platform!='win32':return None
    from ctypes import wintypes
    fn=ctypes.windll.user32.GetForegroundWindow; fn.restype=wintypes.HWND
    return fn()

def foreground_is_blender(hwnd):
    if not hwnd or sys.platform!='win32':return False
    from ctypes import wintypes
    u=ctypes.windll.user32; k=ctypes.windll.kernel32
    pid=wintypes.DWORD(); u.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
    u.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
    k.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]; k.OpenProcess.restype=wintypes.HANDLE
    handle=k.OpenProcess(0x1000,False,pid.value)
    if not handle:return False
    try:
        size=wintypes.DWORD(32768); buf=ctypes.create_unicode_buffer(size.value)
        k.QueryFullProcessImageNameW.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.LPWSTR,ctypes.POINTER(wintypes.DWORD)]
        return bool(k.QueryFullProcessImageNameW(handle,0,buf,ctypes.byref(size))) and buf.value.rsplit('\\',1)[-1].lower()=='blender.exe'
    finally:
        k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle(handle)

def elements_for_screen(width,height,hwnd=None):
    if sys.platform!='win32': return []
    from pywinauto import Desktop
    hwnd=hwnd or foreground_handle()
    if not hwnd: return []
    root=Desktop(backend='uia').window(handle=hwnd).wrapper_object()
    out=[]; seen=set(); stack=[root]
    count=0
    roles={'Button','MenuItem','TabItem','Hyperlink','CheckBox','RadioButton','ComboBox','ListItem','TreeItem','Edit','ToolBar','SplitButton','Text'}
    while stack and count<1800 and len(out)<180:
        node=stack.pop(); count+=1
        try:
            info=node.element_info; role=info.control_type; name=(info.name or '').strip()[:120]
            if role in roles and role!='Edit' and name and node.is_visible():
                r=node.rectangle(); box=(r.left,r.top,r.right,r.bottom)
                if valid_box(box,width,height) and (name,box) not in seen:
                    seen.add((name,box)); out.append(Element(len(out)+1,name,role,box))
            stack.extend(reversed(node.children()))
        except Exception: continue
    return out

def ocr_elements(img,start=1):
    import pytesseract
    from pytesseract import Output
    data=pytesseract.image_to_data(img,output_type=Output.DICT, timeout=8)
    out=[]
    for i,t in enumerate(data['text']):
        t=t.strip()
        if not t or float(data['conf'][i])<65: continue
        x,y,w,h=(int(data[k][i]) for k in ('left','top','width','height'))
        box=(x,y,x+w,y+h)
        if valid_box(box,img.width,img.height): out.append(Element(start+len(out),t[:120],'OCR text',box,'OCR'))
        if len(out)>=120: break
    return out
