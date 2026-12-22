"""Opt-in desktop cursor coach. No key recording, screenshot capture or clicks."""
import tkinter as tk
import ctypes, sys, os, time
from .live import popup_position, ClickEdge

class CursorCoach:
    def __init__(self, root, instruction, status):
        self.root=root; self.instruction=instruction; self.status=status
        self.enabled=False; self.win=None; self.timer=None; self.edge=ClickEdge(); self.until=0; self.started=0
    def start(self):
        if sys.platform!='win32':
            self.status('Cursor coach requires Windows. Use Preview popup to test the design.'); return False
        if self.enabled:return True
        self.enabled=True; self.edge=ClickEdge(); self.until=time.monotonic()+6; self.started=time.monotonic()
        self.timer=self.root.after(100,self.tick); return True
    def stop(self):
        self.enabled=False
        if self.timer is not None:
            try:self.root.after_cancel(self.timer)
            except tk.TclError:pass
            self.timer=None
        self.hide()
    def hide(self):
        if self.win:
            try:self.win.destroy()
            except tk.TclError:pass
            self.win=None
    def create(self):
        w=tk.Toplevel(self.root); w.withdraw(); w.overrideredirect(True); w.configure(bg='#4166ff'); w.attributes('-topmost',True); w.attributes('-alpha',0.98)
        font='Segoe UI' if sys.platform=='win32' else 'Inter'
        frame=tk.Frame(w,bg='#101427',padx=14,pady=11); frame.pack(fill='both',expand=True,padx=1,pady=1)
        header=tk.Frame(frame,bg='#101427');header.pack(fill='x')
        logo=tk.Canvas(header,width=30,height=30,bg='#101427',highlightthickness=0);logo.pack(side='left',padx=(0,8));logo.create_rectangle(1,1,29,29,fill='#254bf0',outline='');logo.create_oval(6,6,24,24,outline='#fff',width=2);logo.create_oval(12,12,18,18,fill='#fff',outline='')
        names=tk.Frame(header,bg='#101427');names.pack(side='left');tk.Label(names,text='ROOK VISION',font=(font,10,'bold'),fg='#f7f8ff',bg='#101427').pack(anchor='w');tk.Label(names,text='●  MOTION / CURSOR COACH',font=(font,8),fg='#b2c2ff',bg='#101427').pack(anchor='w')
        tk.Label(frame,text='NEXT ACTION',font=(font,8,'bold'),fg='#a2b5ff',bg='#101427').pack(anchor='w',pady=(11,0))
        self.msg=tk.Label(frame,text='',justify='left',anchor='w',wraplength=300,font=(font,11),fg='#f7f8ff',bg='#222c4d',padx=10,pady=9); self.msg.pack(fill='x',pady=(4,9))
        self.bar=tk.Canvas(frame,height=3,bg='#303b60',highlightthickness=0); self.bar.pack(fill='x'); self.bar.create_rectangle(0,0,0,3,fill='#b2c2ff',outline='',tags='progress')
        tk.Label(frame,text='Offline guidance  •  No automatic clicks',font=(font,8),fg='#b0badd',bg='#101427').pack(anchor='w',pady=(7,0)); w.update_idletasks()
        if sys.platform=='win32':
            try:
                from ctypes import wintypes
                u=ctypes.windll.user32; u.GetAncestor.argtypes=[wintypes.HWND,wintypes.UINT];u.GetAncestor.restype=wintypes.HWND
                u.GetWindowLongW.argtypes=[wintypes.HWND,ctypes.c_int];u.GetWindowLongW.restype=ctypes.c_long
                u.SetWindowLongW.argtypes=[wintypes.HWND,ctypes.c_int,ctypes.c_long];u.SetWindowLongW.restype=ctypes.c_long
                hwnd=u.GetAncestor(w.winfo_id(),2); style=u.GetWindowLongW(hwnd,-20)
                u.SetWindowLongW(hwnd,-20,style|0x20|0x80000|0x08000000|0x80)
                if not (u.GetWindowLongW(hwnd,-20)&0x08000000): raise RuntimeError('Cannot set non-activating window')
            except Exception:
                w.destroy(); raise
        self.win=w; return w
    def display(self,x,y,text,fraction=1):
        w=self.win or self.create(); self.msg.configure(text=text[:460]); w.update_idletasks(); width=w.winfo_reqwidth(); height=w.winfo_reqheight()
        try:
            l=w.winfo_vrootx();t=w.winfo_vrooty();r=l+w.winfo_vrootwidth();b=t+w.winfo_vrootheight()
            if sys.platform=='win32':
                from ctypes import wintypes
                u=ctypes.windll.user32; l=u.GetSystemMetrics(76);t=u.GetSystemMetrics(77);r=l+u.GetSystemMetrics(78);b=t+u.GetSystemMetrics(79)
            px,py=popup_position(x,y,width,height,(l,t,r,b)); w.geometry(f'{width}x{height}{px:+d}{py:+d}'); self.bar.coords('progress',0,0,max(0,min(1,fraction))*max(1,width-30),3); w.attributes('-alpha',min(.98,max(.08,fraction*4)))
            if w.state()=='withdrawn':w.deiconify()
            if sys.platform=='win32':
                u.SetWindowPos.argtypes=[wintypes.HWND,wintypes.HWND,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,wintypes.UINT]
                u.SetWindowPos(u.GetAncestor(w.winfo_id(),2),-1,px,py,width,height,0x0010|0x0040)
        except tk.TclError:self.hide()
    def tick(self):
        self.timer=None
        if not self.enabled:return
        try:
            u=ctypes.windll.user32
            from ctypes import wintypes
            u.GetForegroundWindow.restype=wintypes.HWND; u.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
            hwnd=u.GetForegroundWindow(); pid=wintypes.DWORD(); u.GetWindowThreadProcessId(hwnd,ctypes.byref(pid)); down=bool(u.GetAsyncKeyState(1)&0x8000); click=self.edge.update(down)
            now=time.monotonic()
            if pid.value!=os.getpid() and pid.value and self.root.state()=='iconic':
                if click:self.started=now; self.until=now+6
                if now<self.until:
                    x,y=self.root.winfo_pointerxy(); self.display(x,y,self.instruction(),(self.until-now)/6)
                else:self.hide()
            else:self.hide()
        except Exception as e:
            self.stop(); self.status('Live coach stopped: '+str(e)[:140]); return
        self.timer=self.root.after(65,self.tick)
    def preview(self,text):
        self.hide(); x,y=self.root.winfo_pointerxy(); self.display(x,y,text)
        win=self.win
        end=time.monotonic()+3.5
        def animate():
            if self.win is not win or self.enabled:return
            left=end-time.monotonic()
            if left<=0:self.hide();return
            self.bar.coords('progress',0,0,(left/3.5)*max(1,self.bar.winfo_width()),3);win.attributes('-alpha',min(.98,left*4));self.root.after(70,animate)
        self.root.after(70,animate)
