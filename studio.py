"""ROOK VISION AI V8: dedicated local Blender workspace."""
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
import os,sys,time,threading,queue,subprocess,ctypes
from pathlib import Path
from rookvision import studio_link as bridge
from rookvision.blender_lessons import LESSONS
from rookvision.mind import predict
from rookvision.screen import dpi_awareness,foreground_handle,foreground_is_blender
from rookvision.live import popup_position
from rookvision.workflow import steps_for
BG='#101522'; CARD='#192235'; BORDER='#2b3851'; WHITE='#f5f7ff'; MUTED='#a7b5d0'; BLUE='#6385ff'; GREEN='#67e2bb'; FONT='Segoe UI' if sys.platform=='win32' else 'DejaVu Sans'

def capture_blender(pid):
    if sys.platform!='win32':raise RuntimeError('Live window capture requires Windows')
    from ctypes import wintypes
    from PIL import ImageGrab
    u=ctypes.windll.user32; hwnd=foreground_handle()
    if not foreground_is_blender(hwnd):raise RuntimeError('Bring Blender to the foreground')
    u.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)];p=wintypes.DWORD();u.GetWindowThreadProcessId(hwnd,ctypes.byref(p))
    if p.value!=pid:raise RuntimeError('Foreground Blender is not the connected instance')
    u.GetWindowRect.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.RECT)];r=wintypes.RECT()
    if not u.GetWindowRect(hwnd,ctypes.byref(r)):raise RuntimeError('Cannot read window bounds')
    l=max(r.left,u.GetSystemMetrics(76));t=max(r.top,u.GetSystemMetrics(77));right=min(r.right,u.GetSystemMetrics(76)+u.GetSystemMetrics(78));bottom=min(r.bottom,u.GetSystemMetrics(77)+u.GetSystemMetrics(79))
    if right-l<100 or bottom-t<100:raise RuntimeError('Blender window not visible')
    im=ImageGrab.grab(bbox=(l,t,right,bottom),all_screens=True).convert('RGB')
    if foreground_handle()!=hwnd:raise RuntimeError('Window changed; frame discarded')
    im.thumbnail((950,650));return im

class Studio:
    def __init__(self,root):
        self.root=root;root.title('ROOK VISION AI 8 | Blender Live Studio');root.geometry('1240x720');root.minsize(970,610);root.configure(bg=BG)
        self.packet=None;self.pending=None;self.pending_at=0;self.session=None;self.speak_id=0;self.voice_busy=False;self.frame_busy=False;self.frames=queue.Queue();self.capture_gen=0;self.last_capture=0;self.last_frame=None;self.auto_voice=tk.BooleanVar(value=False);self.live_preview=tk.BooleanVar(value=False);self.language=tk.StringVar(value='English');self.goal=tk.StringVar();self.topic=tk.StringVar(value='Materials and color');self.connected=tk.StringVar(value='●  WAITING FOR BLENDER');self.status=tk.StringVar(value='Install the V8 extension, then connect from Blender.');self.facts=tk.StringVar(value='No live scene • not connected');self.progress=tk.StringVar(value='NO ACTIVE TASK');self.where=tk.StringVar(value='Target location will appear here');self.method=tk.StringVar(value='Connect Blender to begin');self.instruction=tk.StringVar(value='Your live Blender guidance will appear here.');self.preview_note=tk.StringVar(value='Preview OFF • no screen captured');self.popup=None;self.last_step=None;self.closed=False
        st=ttk.Style();st.theme_use('clam');st.configure('.',font=(FONT,10),background=BG,foreground=WHITE,fieldbackground=CARD,bordercolor=BORDER,lightcolor=BORDER,darkcolor=BORDER);st.configure('TButton',background='#2a3853',foreground=WHITE,padding=(10,8),borderwidth=0);st.map('TButton',background=[('active','#394b72'),('disabled','#1e293c')],foreground=[('disabled','#7987a2')]);st.configure('Primary.TButton',background='#526ef5',foreground='white',font=(FONT,10,'bold'));st.map('Primary.TButton',background=[('active','#7089ff'),('disabled','#344164')]);st.configure('TEntry',fieldbackground='#111a2b',foreground=WHITE,insertcolor=WHITE,padding=9);st.configure('TCombobox',fieldbackground='#111a2b',foreground=WHITE,arrowcolor=BLUE,padding=5);st.map('TCombobox',fieldbackground=[('readonly','#111a2b')],foreground=[('readonly',WHITE)],selectbackground=[('readonly','#111a2b')],selectforeground=[('readonly',WHITE)]);st.configure('TCheckbutton',background=CARD,foreground=WHITE);st.map('TCheckbutton',background=[('active',CARD)]);st.configure('Horizontal.TProgressbar',background=GREEN,troughcolor='#2a3853',bordercolor=CARD,lightcolor=GREEN,darkcolor=GREEN);root.option_add('*TCombobox*Listbox.background',CARD);root.option_add('*TCombobox*Listbox.foreground',WHITE)
        self.build();root.protocol('WM_DELETE_WINDOW',self.close);root.after(200,self.poll)
    def label(self,p,text='',size=10,fg=WHITE,bg=BG,bold=False,var=None,**kw):
        return tk.Label(p,text=text,textvariable=var,font=(FONT,size,'bold' if bold else 'normal'),fg=fg,bg=bg,**kw)
    def card(self,p):return tk.Frame(p,bg=CARD,highlightbackground=BORDER,highlightthickness=1)
    def button(self,p,text,fn,primary=False):return ttk.Button(p,text=text,command=fn,style='Primary.TButton' if primary else 'TButton')
    def build(self):
        r=self.root;top=tk.Frame(r,bg=BG);top.pack(fill='x',padx=20,pady=(13,8));left=tk.Frame(top,bg=BG);left.pack(side='left');self.label(left,'ROOK / VISION AI   •   08',10,BLUE,bold=True).pack(anchor='w');self.label(left,'Blender Live Studio',23,bold=True).pack(anchor='w');self.label(top,fg=GREEN,var=self.connected,bold=True).pack(side='right',anchor='n',pady=12)
        con=self.card(r);con.pack(fill='x',padx=20,pady=(0,8));line=tk.Frame(con,bg=CARD);line.pack(fill='x',padx=12,pady=8);self.label(line,'01   CONNECT',10,BLUE,CARD,True).pack(side='left',padx=(0,12));self.button(line,'Extension setup',self.setup).pack(side='left',padx=3);self.button(line,'Open Blender',self.launch).pack(side='left',padx=3);self.button(line,'Test connection',lambda:self.send('test')).pack(side='left',padx=3);self.label(line,fg=MUTED,bg=CARD,var=self.facts,anchor='w').pack(side='left',fill='x',expand=True,padx=10)
        task=self.card(r);task.pack(fill='x',padx=20,pady=(0,8));row=tk.Frame(task,bg=CARD);row.pack(fill='x',padx=12,pady=(7,2));self.label(row,'02   GIVE BLENDER A TASK',10,BLUE,CARD,True).pack(side='left');ttk.Combobox(row,values=['English','Tamil'],state='readonly',textvariable=self.language,width=9).pack(side='right');row=tk.Frame(task,bg=CARD);row.pack(fill='x',padx=12,pady=(2,6));entry=ttk.Entry(row,textvariable=self.goal);entry.pack(side='left',fill='x',expand=True,padx=(0,7));entry.bind('<Return>',lambda e:self.ask());self.button(row,'Start live task',self.ask,True).pack(side='right');row=tk.Frame(task,bg=CARD);row.pack(fill='x',padx=12,pady=(0,8));ttk.Combobox(row,values=list(LESSONS),state='readonly',textvariable=self.topic,width=27).pack(side='left');self.button(row,'Start selected lesson',self.start_selected).pack(side='left',padx=5);self.button(row,'Materials',lambda:self.quick('Materials and color')).pack(side='left',padx=3);self.button(row,'Extrude',lambda:self.quick('Edit mesh / extrusion')).pack(side='left',padx=3);self.button(row,'Render',lambda:self.quick('Rendering')).pack(side='left',padx=3)
        body=tk.PanedWindow(r,orient='horizontal',bg=BG,bd=0,sashwidth=6);body.pack(fill='both',expand=True,padx=20,pady=(0,8));view=self.card(body);guide=self.card(body);body.add(view,minsize=350,stretch='always');body.add(guide,minsize=350,stretch='always')
        head=tk.Frame(view,bg=CARD);head.pack(fill='x',padx=12,pady=8);self.label(head,'LIVE BLENDER WINDOW',10,BLUE,CARD,True).pack(side='left');ttk.Checkbutton(head,text='Enable preview',variable=self.live_preview,command=self.toggle_preview).pack(side='right');self.image=self.label(view,'No real screen captured.\nEnable preview, then switch to Blender.',11,MUTED,'#111a2b',justify='center');self.image.pack(fill='both',expand=True,padx=10,pady=(0,6));self.label(view,fg=MUTED,bg=CARD,var=self.preview_note,anchor='w',size=9).pack(fill='x',padx=12,pady=(0,8));self.image.bind('<Configure>',lambda e:self.redraw_image())
        h=tk.Frame(guide,bg=CARD);h.pack(fill='x',padx=13,pady=(9,2));self.label(h,'03   NEXT ACTION',10,BLUE,CARD,True).pack(side='left');self.label(h,fg=GREEN,bg=CARD,var=self.progress,bold=True,size=9).pack(side='right');self.pb=ttk.Progressbar(guide,maximum=100);self.pb.pack(fill='x',padx=13,pady=5)
        self.instruction_label=self.label(guide,var=self.instruction,fg=WHITE,bg='#111a2b',size=13,bold=True,justify='left',anchor='nw',padx=12,pady=10,wraplength=360);self.instruction_label.pack(fill='both',expand=True,padx=13,pady=(3,4));self.instruction_label.bind('<Configure>',lambda e:self.instruction_label.configure(wraplength=max(120,e.width-26)))
        self.where_label=self.label(guide,var=self.where,fg='#a9bcff',bg=CARD,size=10,justify='left',anchor='w',wraplength=360);self.where_label.pack(fill='x',padx=13);self.where_label.bind('<Configure>',lambda e:self.where_label.configure(wraplength=max(120,e.width-4)))
        self.label(guide,var=self.method,fg=MUTED,bg=CARD,size=9,anchor='w',justify='left',wraplength=365).pack(fill='x',padx=13,pady=(4,6));controls=tk.Frame(guide,bg=CARD);controls.pack(fill='x',padx=13,pady=(0,6));self.button(controls,'Back',lambda:self.send('back')).pack(side='left',padx=(0,4));self.button(controls,'Confirm / Next',lambda:self.send('next'),True).pack(side='left',padx=4);self.button(controls,'Speak',self.speak).pack(side='left',padx=4);self.button(controls,'Stop task',lambda:self.send('cancel')).pack(side='left',padx=4)
        controls=tk.Frame(guide,bg=CARD);controls.pack(fill='x',padx=13,pady=(0,9));self.button(controls,'Cursor control popup',self.show_popup).pack(side='left');ttk.Checkbutton(controls,text='Auto speak',variable=self.auto_voice).pack(side='right')
        self.label(r,var=self.status,fg=MUTED,anchor='w',size=9).pack(fill='x',padx=20,pady=(0,8))
    def setup(self):
        base=Path(sys.executable).parent if getattr(sys,'frozen',False) else Path(__file__).parent;ext=base/'blender'/'ROOK_Vision_Blender_Extension.zip'
        self.root.clipboard_clear();self.root.clipboard_append(str(ext));messagebox.showinfo('Install V8 Blender extension',f'1. Blender → Edit → Preferences → Get Extensions → menu → Install from Disk.\n2. Select this ZIP (path copied):\n{ext}\n3. Enable ROOK Vision AI Tutor.\n4. In 3D Viewport press N → Rook Vision → Connect Live Studio.\n5. Return here and click Test connection.\n\nReplace older ROOK extension if required.')
    def launch(self):
        file=filedialog.askopenfilename(title='Select blender.exe',filetypes=[('Blender executable','blender.exe'),('Executable','*.exe'),('All files','*')]);
        if file:
            try:subprocess.Popen([file]);self.status.set('Blender launched. Connect from the Rook Vision panel.')
            except OSError as e:messagebox.showerror('Launch failed',str(e))
    def send(self,action,**kw):
        p=bridge.fresh('state');
        if not p or p['session']!=self.session:self.status.set('Not connected. In Blender press N → Rook Vision → Connect Live Studio.');return False
        if self.pending:self.status.set('Waiting for Blender to acknowledge the previous action.');return False
        try:self.pending=bridge.command(self.session,action,**kw);self.pending_at=time.monotonic();self.status.set('Sent to Blender • waiting for acknowledgement');return True
        except (OSError,ValueError) as e:self.status.set(str(e));return False
    def ask(self):
        q=self.goal.get().strip()
        if not q or len(q)>600:self.status.set('Enter a Blender task (1–600 characters).');return
        topic=predict(q)['topic']
        if topic not in LESSONS:self.status.set('ROOK-MIND is uncertain or unsupported. Choose a Blender lesson below.');return
        self.topic.set(topic);self.send('start',topic=topic,question=q,tamil=self.language.get()=='Tamil')
    def start_selected(self):self.send('start',topic=self.topic.get(),tamil=self.language.get()=='Tamil')
    def quick(self,topic):self.topic.set(topic);self.goal.set(topic);self.start_selected()
    def show_popup(self):
        if self.popup and self.popup.winfo_exists():self.popup.lift();return
        w=tk.Toplevel(self.root);self.popup=w;w.title('ROOK • Cursor controls');w.configure(bg=CARD);w.attributes('-topmost',True);w.resizable(False,False);w.protocol('WM_DELETE_WINDOW',lambda:(w.destroy(),setattr(self,'popup',None)))
        self.label(w,'●  LIVE BLENDER COACH',10,GREEN,CARD,True).pack(anchor='w',padx=12,pady=(10,4));self.label(w,var=self.progress,fg=BLUE,bg=CARD,bold=True).pack(anchor='w',padx=12);self.label(w,var=self.instruction,bg='#111a2b',size=11,wraplength=305,justify='left',padx=9,pady=8).pack(fill='x',padx=12,pady=6);self.label(w,var=self.where,bg=CARD,fg=MUTED,wraplength=305,justify='left').pack(anchor='w',padx=12);bar=tk.Frame(w,bg=CARD);bar.pack(padx=9,pady=8);self.button(bar,'Test',lambda:self.send('test')).pack(side='left',padx=2);self.button(bar,'Speak',self.speak).pack(side='left',padx=2);self.button(bar,'Next',lambda:self.send('next'),True).pack(side='left',padx=2);self.button(bar,'Stop',lambda:self.send('cancel')).pack(side='left',padx=2);self.label(w,var=self.status,bg=CARD,fg=MUTED,size=8,wraplength=310).pack(padx=10,pady=(0,8));w.update_idletasks();x,y=self.root.winfo_pointerxy();px,py=popup_position(x,y,w.winfo_reqwidth(),w.winfo_reqheight(),(0,0,w.winfo_screenwidth(),w.winfo_screenheight()));w.geometry(f'+{px}+{py}')
    def speak(self):
        if self.voice_busy:return
        if not self.packet or not self.packet.get('workflow',{}).get('text'):self.status.set('No live instruction to speak.');return
        text=self.instruction.get();tamil=self.packet.get('tamil') is True;self.voice_busy=True
        def worker():
            error=''
            try:
                import pyttsx3
                e=pyttsx3.init();voices=e.getProperty('voices')
                if tamil:
                    voice=next((v for v in voices if 'tamil' in (str(v.name)+' '+str(v.id)+' '+str(v.languages)).lower() or 'ta-in' in (str(v.id)+' '+str(v.languages)).lower()),None)
                    if not voice:raise RuntimeError('Tamil OS voice not installed; Tamil text is still available')
                    e.setProperty('voice',voice.id)
                e.say(text);e.runAndWait();e.stop()
            except Exception as exc:error=str(exc)[:130]
            self.frames.put(('voice',error))
        threading.Thread(target=worker,daemon=True).start()
    def toggle_preview(self):
        self.capture_gen+=1;self.last_frame=None;self.redraw_image()
        if self.live_preview.get() and (sys.platform!='win32' or not messagebox.askyesno('Local Blender preview','Capture the visible connected Blender window every ~1.5 seconds while foreground? Close sensitive overlays. Images stay in memory and are never sent or saved.')):self.live_preview.set(False)
        self.preview_note.set('Waiting for foreground Blender' if self.live_preview.get() else 'Preview OFF • no screen captured')
    def redraw_image(self):
        if not self.last_frame:self.image.configure(image='',text='No current real frame.\nSwitch to Blender with preview enabled.');self.image.image=None;return
        from PIL import ImageTk
        im=self.last_frame.copy();im.thumbnail((max(100,self.image.winfo_width()-12),max(100,self.image.winfo_height()-12)));photo=ImageTk.PhotoImage(im);self.image.configure(image=photo,text='');self.image.image=photo
    def poll(self):
        if self.closed:return
        try:self.update_packet()
        except Exception as e:self.status.set('Live state unavailable: '+str(e)[:130])
        while True:
            try:kind,*args=self.frames.get_nowait()
            except queue.Empty:break
            if kind=='voice':self.voice_busy=False;self.status.set('Voice: '+args[0] if args[0] else 'Spoken instruction finished')
            else:
                self.frame_busy=False;gen,session,im,err=args
                if gen==self.capture_gen and session==self.session and self.live_preview.get():
                    if im is None and err=='Bring Blender to the foreground' and self.last_frame is not None:
                        self.preview_note.set('Paused • last Blender frame, not live')
                    else:
                        self.last_frame=im;self.redraw_image();self.preview_note.set(err if err else 'Actual Blender window • '+time.strftime('%H:%M:%S'))
        if self.live_preview.get() and self.packet and not self.frame_busy and time.monotonic()-self.last_capture>1.5:
            self.frame_busy=True;self.last_capture=time.monotonic();gen=self.capture_gen;session=self.session;pid=self.packet['state']['pid']
            def work():
                try:self.frames.put(('frame',gen,session,capture_blender(pid),''))
                except Exception as e:self.frames.put(('frame',gen,session,None,str(e)[:110]))
            threading.Thread(target=work,daemon=True).start()
        self.root.after(300,self.poll)
    def update_packet(self):
        p=bridge.fresh('state')
        if not p:
            if self.session:
                self.status.set('Blender disconnected or heartbeat expired. Reconnect from its sidebar.');self.capture_gen+=1;self.last_frame=None;self.redraw_image();self.preview_note.set('Disconnected • preview cleared')
            self.session=None;self.packet=None;self.pending=None;self.connected.set('●  WAITING FOR BLENDER');self.facts.set('No live scene • not connected');self.instruction.set('Connect Blender to continue.');self.progress.set('NO ACTIVE TASK');self.pb['value']=0;self.where.set('No verified target');self.method.set('No fresh context');return
        s=p['state'];v=p['workflow'];new=p['session']!=self.session
        if new:self.session=p['session'];self.pending=None;self.last_step=None;self.speak_id=p.get('speak',0);self.status.set('Connected to Blender '+str(s['version']));self.capture_gen+=1;self.last_frame=None;self.redraw_image()
        self.packet=p;self.connected.set('●  BLENDER '+str(s['version'])+' CONNECTED');self.facts.set(f"{s['mode']}  |  {s['object_type'] or 'No object'}  |  Material {s['material_count']}  |  {s['tool'].replace('builtin.','')[:24]}")
        if self.pending and p.get('ack')==self.pending:self.pending=None;self.status.set(p.get('notice') or 'Blender acknowledged action')
        elif self.pending and time.monotonic()-self.pending_at>4:self.pending=None;self.status.set('No acknowledgement. Try again after Blender is responsive.')
        self.instruction.set(v['text'] or 'Connected. Type a Blender task or select a lesson.');total=v['total'];idx=v['index'];self.pb['value']=100*idx/max(1,total);self.progress.set('COMPLETE' if v['kind']=='done' else f'STEP {idx+1} / {total}' if total else 'READY');self.where.set('WHERE  /  '+v['where'] if v['where'] else 'No active editor target');self.method.set({'verified':'Live state check • advances when requirement is met','manual':'Manual confirmation • inspect result, then Next','done':'Task ended • review the result','idle':'Awaiting Blender task'}.get(v['kind'],''))
        key=(v['topic'],idx,v['kind'],v['text']);
        if key!=self.last_step:
            self.last_step=key
            if self.auto_voice.get() and v['text']:self.speak()
        if p.get('speak',0)!=self.speak_id:self.speak_id=p.get('speak',0);self.speak()
    def close(self):
        if self.session:
            try:bridge.command(self.session,'cancel')
            except OSError:pass
        self.closed=True;self.root.destroy()

if __name__=='__main__':
    dpi_awareness();root=tk.Tk();Studio(root);root.mainloop()
