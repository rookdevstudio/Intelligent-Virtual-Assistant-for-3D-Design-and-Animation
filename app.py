import tkinter as tk
from tkinter import ttk, messagebox
import threading, queue, time, sys, ctypes, os
from rookvision.blender_lessons import LESSONS, lesson_step
from pathlib import Path
from rookvision.core import *
from rookvision.guide import guide
from rookvision.mind import predict
from rookvision.popup import CursorCoach
from rookvision.motion import Sculpture
from rookvision.screen import dpi_awareness,grab,elements_for_screen,ocr_elements,foreground_handle,foreground_is_blender
from rookvision.context_link import read_context
from rookvision.preferences import load_preferences,save_preferences
from rookvision.diagnostics import checks

dpi_awareness()
BG='#f0f1f4'; PANEL='#ffffff'; TEXT='#151929'; MUTED='#566178'; ACC='#254bf0'; SIDEBAR='#fafbfe'; TEAL='#2347cc'; BORDER='#d6dbe7'; FONT='Segoe UI' if sys.platform=='win32' else 'Inter'

class App:
    def __init__(self, root):
        prefs=load_preferences(); self.motion_enabled=tk.BooleanVar(value=prefs['motion']); self.root=root; root.title('ROOK VISION AI 7.0 | Intelligent Studio'); root.geometry('1240x740'); root.minsize(1030,650); root.configure(bg=BG)
        self.q=queue.Queue(); self.busy=False; self.elements=[]; self.img=None; self.step=None; self.prior=''; self.overlay=None; self.job=0; self.voice_busy=False; self.lesson_index=0; self.lesson_topic=tk.StringVar(value='Navigation')
        self.lang=tk.StringVar(value=prefs['language']); self.mode=tk.StringVar(value=prefs['engine']); self.ocr=tk.BooleanVar(value=prefs['ocr']); self.link=tk.BooleanVar(value=prefs['blender_link']); self.capture_hwnd=None; self.scene_context=None; self.guide_index=0; self.log=tk.BooleanVar(value=False)
        self.goal=tk.StringVar(value=''); self.status=tk.StringVar(value='Ready • screen capture is on demand only'); self.db=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'RookVisionAI'/'metrics.db'
        self.coach=CursorCoach(root,lambda:getattr(self,'coach_text','Enter a task in the dashboard.'),self.status.set)
        self.live_text=tk.StringVar(value='Start live coach'); self.busy_text=tk.StringVar(value='●  OFFLINE ENGINE READY')
        style=ttk.Style(); style.theme_use('clam')
        style.configure('.',font=(FONT,10),background=BG,foreground=TEXT,fieldbackground=PANEL,bordercolor=BORDER,lightcolor=PANEL,darkcolor=PANEL)
        style.configure('TFrame',background=BG); style.configure('TLabel',background=BG,foreground=TEXT); style.configure('TCheckbutton',background=BG,foreground=TEXT,indicatorcolor=PANEL)
        style.configure('TButton',background='#e6e9f1',foreground=TEXT,padding=(12,8),borderwidth=0,relief='flat'); style.map('TButton',background=[('active','#d5def8'),('disabled','#e7eaf0')],foreground=[('disabled',MUTED)])
        style.configure('Accent.TButton',background=ACC,foreground='#fff',font=(FONT,10,'bold')); style.map('Accent.TButton',background=[('active','#1735ba'),('disabled','#b3bedf')])
        style.configure('Coach.TButton',background='#dbe5ff',foreground=TEAL,font=(FONT,10,'bold'));style.map('Coach.TButton',background=[('active','#c5d4ff')])
        style.configure('Nav.TButton',background=SIDEBAR,foreground=MUTED,anchor='w',padding=(14,12));style.map('Nav.TButton',background=[('active','#e4e9f7')],foreground=[('active',TEXT)])
        style.configure('Selected.TButton',background='#dce4ff',foreground='#193ab9',anchor='w',padding=(14,12),font=(FONT,10,'bold'));style.map('Selected.TButton',background=[('active','#c8d5ff')])
        style.configure('Chip.TButton',background='#edf0f6',foreground='#303b57',padding=(9,5),font=(FONT,9));style.map('Chip.TButton',background=[('active','#dce5fc')])
        style.configure('TCombobox',fieldbackground=PANEL,foreground=TEXT,arrowcolor=TEAL,padding=4);style.map('TCombobox',fieldbackground=[('readonly',PANEL)],foreground=[('readonly',TEXT)],selectbackground=[('readonly',PANEL)],selectforeground=[('readonly',TEXT)])
        style.configure('TEntry',fieldbackground='#edf0f6',foreground=TEXT,insertcolor=TEXT,padding=9)
        style.configure('Treeview',rowheight=28,background=PANEL,fieldbackground=PANEL,foreground=TEXT,borderwidth=0,font=(FONT,9));style.configure('Treeview.Heading',background='#e6e9f1',foreground=MUTED,relief='flat',font=(FONT,9,'bold'));style.map('Treeview',background=[('selected','#c8d5ff')],foreground=[('selected','#151929')]);style.configure('TPanedwindow',background=BG);style.configure('Vertical.TScrollbar',background='#d5dbe8',troughcolor=PANEL,arrowcolor=MUTED,borderwidth=0)
        root.option_add('*TCombobox*Listbox.background',PANEL);root.option_add('*TCombobox*Listbox.foreground',TEXT);root.option_add('*TCombobox*Listbox.selectBackground','#c8d5ff')
        def label(parent,text='',size=10,fg=TEXT,bg=BG,bold=False,**kw):
            return tk.Label(parent,text=text,font=(FONT,size,'bold' if bold else 'normal'),fg=fg,bg=bg,**kw)
        def card(parent):return tk.Frame(parent,bg=PANEL,highlightbackground=BORDER,highlightthickness=1,bd=0)
        sidebar=tk.Frame(root,bg=SIDEBAR,width=202,highlightthickness=0);sidebar.pack(side='left',fill='y');sidebar.pack_propagate(False)
        brand=tk.Frame(sidebar,bg=SIDEBAR);brand.pack(fill='x',padx=15,pady=(22,20))
        mark=tk.Canvas(brand,width=42,height=42,bg=SIDEBAR,highlightthickness=0);mark.pack(side='left');mark.create_rectangle(3,3,39,39,fill='#254bf0',outline='');mark.create_oval(10,10,32,32,outline='white',width=2);mark.create_oval(17,17,25,25,fill='white',outline='');mark.create_line(29,12,35,6,fill='#dbe5ff',width=2)
        brandtext=tk.Frame(brand,bg=SIDEBAR);brandtext.pack(side='left',padx=8);label(brandtext,'ROOK VISION',12,bg=SIDEBAR,bold=True).pack(anchor='w');label(brandtext,'STUDIO / V7',8,TEAL,SIDEBAR,bold=True).pack(anchor='w',pady=2)
        label(sidebar,'WORKSPACE',9,MUTED,SIDEBAR,bold=True).pack(anchor='w',padx=20,pady=(5,7))
        for i,(title,cmd) in enumerate([('Screen assistant',lambda:self.root.deiconify()),('Blender studio',self.blender_tutor),('Offline AI',self.ask_offline),('Performance',self.show_metrics),('Extension setup',self.blender_install),('Settings',self.settings),('System check',self.diagnostics),('Lesson library',self.library)]):
            ttk.Button(sidebar,text=f'{i+1:02d}   {title}',style='Selected.TButton' if i==0 else 'Nav.TButton',command=cmd).pack(fill='x',padx=10,pady=2)
        label(sidebar,'Created by rookdevstudio',8,MUTED,SIDEBAR).pack(side='bottom',anchor='w',padx=16,pady=(3,17))
        private=tk.Frame(sidebar,bg='#e8edfd',highlightbackground='#cbd6f4',highlightthickness=1);private.pack(side='bottom',fill='x',padx=12,pady=8)
        label(private,'●  LOCAL AI',10,TEAL,'#e8edfd',True).pack(anchor='w',padx=11,pady=(11,2));label(private,'Your screen stays\non this device.',9,'#52617f','#e8edfd',justify='left').pack(anchor='w',padx=11,pady=(2,11))
        main=tk.Frame(root,bg=BG);main.pack(side='left',fill='both',expand=True,padx=19,pady=13)
        header=tk.Frame(main,bg=BG);header.pack(fill='x',pady=(0,6));titles=tk.Frame(header,bg=BG);titles.pack(side='left')
        label(titles,'WORKSPACE  /  SCREEN ASSISTANT',8,MUTED,bold=True).pack(anchor='w');label(titles,'Intelligence in motion.',22,bold=True).pack(anchor='w',pady=(2,0))
        statusbox=tk.Frame(header,bg='#e5ecff',highlightbackground='#c8d4ff',highlightthickness=1);statusbox.pack(side='right',anchor='n',pady=4);tk.Label(statusbox,textvariable=self.busy_text,font=(FONT,8,'bold'),fg=TEAL,bg='#e5ecff',padx=10,pady=8).pack()
        hero=tk.Frame(main,bg='#101427',highlightthickness=0);hero.pack(fill='x',pady=(0,8))
        self.hero_art=tk.Canvas(hero,width=258,height=102,bg='#101427',highlightthickness=0);self.hero_art.pack(side='right',padx=(0,9),pady=1)
        self.sculpture=Sculpture(self.hero_art)
        hcopy=tk.Frame(hero,bg='#101427');hcopy.pack(side='left',padx=18,pady=9)
        label(hcopy,'01 — THE OFFLINE INTELLIGENCE ENGINE',8,'#a2b5ff','#101427',True).pack(anchor='w')
        self.hero_title=label(hcopy,'See differently.\nCreate freely.',21,'#ffffff','#101427',True,justify='left');self.hero_title.pack(anchor='w',pady=(1,0))
        self.hero_sub=label(hcopy,'Screen guidance  /  Blender  /  Tamil + English',9,'#aeb9db','#101427');self.hero_sub.pack(anchor='w');self.hero_copy=hcopy
        task=card(main);task.pack(fill='x',pady=(0,6));taskhead=tk.Frame(task,bg=PANEL);taskhead.pack(fill='x',padx=12,pady=(5,1));label(taskhead,'ASK ROOK-MIND',9,TEAL,PANEL,True).pack(side='left');ttk.Combobox(taskhead,textvariable=self.lang,values=['English','Tamil'],state='readonly',width=8).pack(side='right')
        composer=tk.Frame(task,bg=PANEL);composer.pack(fill='x',padx=12,pady=2);self.entry=ttk.Entry(composer,textvariable=self.goal,font=(FONT,12));self.entry.pack(side='left',fill='x',expand=True,padx=(0,7));self.entry.bind('<Return>',lambda e:self.ask_inline());self.entry.bind('<Control-Return>',lambda e:self.start(False));self.go=ttk.Button(composer,text='Capture & guide',style='Accent.TButton',command=lambda:self.start(False));self.go.pack(side='right');ttk.Button(composer,text='Ask offline',command=self.ask_inline).pack(side='right',padx=(0,6))
        chips=tk.Frame(task,bg=PANEL);chips.pack(fill='x',padx=12,pady=(2,5));label(chips,'TRY:',8,MUTED,PANEL,True).pack(side='left',padx=(0,6))
        for title,goal in [('Blender materials','How to add materials in Blender?'),('3D modeling','How to create a 3D cube?'),('Render image','How to render an image in Blender?')]:ttk.Button(chips,text=title,style='Chip.TButton',command=lambda g=goal:self.choose_goal(g)).pack(side='left',padx=(0,5))
        ttk.Button(chips,text='Run demo',style='Chip.TButton',command=self.demo).pack(side='right')
        actions=tk.Frame(main,bg=BG);actions.pack(fill='x',pady=(0,5));self.live_button=ttk.Button(actions,textvariable=self.live_text,style='Coach.TButton',command=self.toggle_coach);self.live_button.pack(side='left',padx=(0,6));ttk.Button(actions,text='Preview popup',command=self.preview_coach).pack(side='left');ttk.Button(actions,text='Next step',command=self.next_instruction).pack(side='right');ttk.Button(actions,text='Back',command=self.back_instruction).pack(side='right',padx=5);ttk.Button(actions,text='Clear',command=self.cancel).pack(side='right',padx=6)
        self.pulse=tk.Canvas(main,height=3,bg='#dbe1ee',highlightthickness=0);self.pulse.pack(fill='x',pady=(0,9));self.pulse.create_rectangle(0,0,0,3,fill=TEAL,outline='',tags='pulse')
        body=ttk.Panedwindow(main,orient='horizontal');body.pack(fill='both',expand=True);l=card(body);r=card(body);body.add(l,weight=5);body.add(r,weight=4);self.body=body;root.after(180,lambda:body.sashpos(0,int(body.winfo_width()*.53)))
        def panelhead(parent,title,sub):
            row=tk.Frame(parent,bg=PANEL);row.pack(fill='x',padx=12,pady=(6,2));label(row,title,11,TEXT,PANEL,True).pack(side='left');label(row,sub,8,MUTED,PANEL).pack(side='right')
        panelhead(l,'Screen preview','ON DEMAND');self.preview=tk.Label(l,bg='#e9edf6',fg=MUTED,text='No capture yet\n\nStart a task to preview your screen',anchor='center',font=(FONT,12));self.preview.pack(fill='both',expand=True,padx=10,pady=(3,7));self.preview.bind('<Configure>',self.preview_resize);self.preview_job=None
        lower=tk.Frame(l,bg=PANEL);lower.pack(fill='x',padx=12,pady=(0,10));self.capture_info=tk.StringVar(value='Local capture · no screen history');tk.Label(lower,textvariable=self.capture_info,font=(FONT,8),fg=MUTED,bg=PANEL).pack(side='left');ttk.Button(lower,text='Highlight',style='Chip.TButton',command=self.highlight).pack(side='right')
        panelhead(r,'AI guidance','ROOK-MIND 1.0');bubble=tk.Frame(r,bg='#e9eeff');bubble.pack(fill='x',padx=10,pady=(3,4));label(bubble,'●   YOUR ASSISTANT',8,'#2948ae','#e9eeff',True).pack(anchor='w',padx=10,pady=(8,0));answer_area=tk.Frame(bubble,bg='#e9eeff');answer_area.pack(fill='x');self.answer=tk.Text(answer_area,height=3,wrap='word',bg='#e9eeff',fg=TEXT,insertbackground=TEXT,font=(FONT,11),relief='flat',padx=10,pady=3,highlightthickness=0);answer_scroll=ttk.Scrollbar(answer_area,orient='vertical',command=self.answer.yview);self.answer.configure(yscrollcommand=answer_scroll.set);answer_scroll.pack(side='right',fill='y');self.answer.pack(side='left',fill='both',expand=True);self.answer.configure(state='disabled');self.answer.tag_configure('source',foreground='#2948ae',font=(FONT,8)); self.progress=tk.StringVar(value='Ready to guide'); tk.Label(bubble,textvariable=self.progress,font=(FONT,8,'bold'),fg=TEAL,bg='#e9eeff',anchor='w',padx=10).pack(fill='x',pady=(0,4))
        tools=tk.Frame(r,bg=PANEL);tools.pack(fill='x',padx=10,pady=(0,3));ttk.Button(tools,text='Speak',style='Chip.TButton',command=self.speak).pack(side='left');ttk.Button(tools,text='Copy response',style='Chip.TButton',command=self.copy_response).pack(side='left',padx=5)
        panelhead(r,'Detected controls','DOUBLE-CLICK TO SELECT');table=tk.Frame(r,bg=PANEL);table.pack(fill='both',expand=True,padx=10,pady=(3,10));self.tree=ttk.Treeview(table,columns=('id','name','source'),show='headings',height=2);self.tree.heading('id',text='ID');self.tree.heading('name',text='Control');self.tree.heading('source',text='Source');self.tree.column('id',width=34,stretch=False);self.tree.column('name',width=130);self.tree.column('source',width=70,stretch=False);scroll=ttk.Scrollbar(table,orient='vertical',command=self.tree.yview);self.tree.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');self.tree.pack(fill='both',expand=True);self.tree.bind('<Double-1>',self.select)
        footer=tk.Frame(main,bg=BG);footer.pack(side='bottom',fill='x',pady=(6,0),before=body);tk.Label(footer,textvariable=self.status,wraplength=650,justify='left',fg=MUTED,bg=BG,font=(FONT,8)).pack(side='left');label(footer,'V7.0  •  OFFLINE',8,TEAL,bold=True).pack(side='right')
        root.after(100,self.poll);root.after(80,self.animate);root.protocol('WM_DELETE_WINDOW',self.close)
        root.bind('<Configure>',self.adapt_layout,add='+');root.bind('<Escape>',lambda e:self.stop_coach()); self.set_answer('Hi! What would you like to learn today?\nChoose a task or try the demo.')
    def adapt_layout(self,event):
        if event.widget is not self.root:return
        compact=event.height<710
        if compact==getattr(self,"_compact",None):return
        self._compact=compact
        self.hero_title.configure(text="See differently. Create freely." if compact else "See differently.\nCreate freely.",font=(FONT,15 if compact else 21,"bold"))
        self.hero_art.configure(height=48 if compact else 102)
        self.hero_copy.pack_configure(pady=4 if compact else 9)
        if compact:self.hero_sub.pack_forget()
        else:self.hero_sub.pack(anchor='w')
        self.answer.configure(height=2 if compact else 3)
    def animate(self):
        import math
        if self.root.state()=='normal':self.sculpture.render(time.monotonic(),self.motion_enabled.get())
        width=max(1,self.pulse.winfo_width()); active=self.busy or self.coach.enabled
        if active:
            x=(time.monotonic()*180)%(width+100)-100;self.pulse.coords('pulse',x,0,x+100,3)
        else:self.pulse.coords('pulse',0,0,width,3)
        self.busy_text.set('●  ANALYSING SCREEN' if self.busy else ('●  LIVE COACH ACTIVE' if self.coach.enabled else '●  OFFLINE ENGINE READY'))
        if self.coach.enabled and self.root.state()=='normal' and time.monotonic()-self.coach.started>0.8:self.stop_coach()
        if not self.coach.enabled:self.live_text.set('Start live coach')
        self.root.after(80,self.animate)
    def choose_goal(self,goal):
        self.goal.set(goal);self.entry.focus_set()
    def copy_response(self):
        self.root.clipboard_clear();self.root.clipboard_append(self.answer.get('1.0','end-1c'));self.status.set('Response copied to clipboard')
    def ask_inline(self):
        if self.busy:return
        goal=self.goal.get().strip()
        if not goal or len(goal)>600:messagebox.showinfo('Task','Enter a question of 1–600 characters.');return
        self.cancel();self.previous_goal=goal
        try:
            self.offline_only=True;self.step=guide(goal,[],0,self.lang.get()=='Tamil');self.set_answer(self.step.instruction+'\n\nSource: '+self.step.source);self.status.set('Offline response · no screen captured')
        except Exception as e:self.status.set('Offline guide unavailable: '+str(e))
    def next_instruction(self):
        if self.busy:return
        if self.step and self.step.done and self.goal.get().strip()==getattr(self,'previous_goal',None):self.status.set('Task guide complete • use Back or start a new task');return
        if getattr(self,'offline_only',False) and self.step and self.goal.get().strip()==getattr(self,'previous_goal',None):
            if self.step.done:self.status.set('Task guide complete');return
            try:
                self.guide_index+=1;self.step=guide(self.previous_goal,[],self.guide_index,self.lang.get()=='Tamil');self.set_answer(self.step.instruction+'\n\nSource: '+self.step.source)
            except Exception as e:self.status.set('Offline guide unavailable: '+str(e))
        elif self.img and self.is_demo and self.goal.get().strip()==getattr(self,'previous_goal',None):
            self.guide_index+=1;self.step=guide(self.previous_goal,self.elements,self.guide_index,self.lang.get()=='Tamil');self.set_answer(self.step.instruction+'\n\nSource: '+self.step.source);self.draw_preview()
        else:self.start(True)
    def back_instruction(self):
        if self.busy or not self.step:return
        goal=self.goal.get().strip()
        if goal!=getattr(self,'previous_goal',None):self.status.set('Task changed • start a new guide');return
        if self.guide_index<=0:self.status.set('Already at first step');return
        old_index=self.guide_index;self.guide_index-=1
        if self.offline_only or self.is_demo:
            self.step=guide(goal,self.elements,self.guide_index,self.lang.get()=='Tamil');self.set_answer(self.step.instruction+'\n\nSource: '+self.step.source)
            if self.img:self.draw_preview()
        else:
            # Fresh capture rather than reusing screen positions.
            wanted=self.guide_index;self.guide_index=old_index;self.start(False,index_override=wanted)
    def persist(self):
        try:save_preferences({'language':self.lang.get(),'engine':self.mode.get(),'ocr':self.ocr.get(),'motion':self.motion_enabled.get(),'blender_link':self.link.get()})
        except OSError as e:self.status.set('Settings not saved: '+str(e)[:100])
    def diagnostics(self):
        w=tk.Toplevel(self.root);w.title('ROOK / System check');w.geometry('660x440');w.configure(bg=BG)
        ttk.Label(w,text='System readiness',font=(FONT,18,'bold')).pack(anchor='w',padx=18,pady=14)
        out=tk.Text(w,wrap='word',bg=PANEL,fg=TEXT,font=(FONT,11),padx=12,pady=10);out.pack(fill='both',expand=True,padx=18,pady=6)
        def refresh():
            out.configure(state='normal');out.delete('1.0','end');out.insert('1.0','\n\n'.join(f'{name}: {result}' for name,result in checks()));out.configure(state='disabled')
        ttk.Button(w,text='Refresh checks',command=refresh).pack(anchor='e',padx=18,pady=10);refresh()
    def library(self):
        w=tk.Toplevel(self.root);w.title('ROOK / Lesson library');w.geometry('620x500');w.configure(bg=BG)
        ttk.Label(w,text='Blender lesson library',font=(FONT,18,'bold')).pack(anchor='w',padx=18,pady=12)
        q=tk.StringVar();ttk.Entry(w,textvariable=q).pack(fill='x',padx=18,pady=4)
        box=tk.Listbox(w,bg=PANEL,fg=TEXT,font=(FONT,11),activestyle='none');box.pack(fill='both',expand=True,padx=18,pady=8)
        def refresh(*args):
            box.delete(0,'end')
            for title in LESSONS:
                if q.get().casefold() in title.casefold():box.insert('end',title)
        def open_lesson(*args):
            if not box.curselection():return
            self.lesson_topic.set(box.get(box.curselection()[0]));w.destroy();self.blender_tutor()
        q.trace_add('write',refresh);box.bind('<Double-1>',open_lesson);ttk.Button(w,text='Open selected lesson',command=open_lesson).pack(anchor='e',padx=18,pady=10);refresh()
    def settings(self):
        w=tk.Toplevel(self.root);w.title('ROOK VISION / Settings');w.geometry('520x420');w.configure(bg=BG);w.transient(self.root)
        ttk.Label(w,text='Workspace settings',font=(FONT,18,'bold')).pack(anchor='w',padx=20,pady=15)
        ttk.Label(w,text='Guidance engine').pack(anchor='w',padx=20);ttk.Combobox(w,textvariable=self.mode,values=['ROOK-MIND','Local rules'],state='readonly').pack(fill='x',padx=20,pady=6)
        ttk.Checkbutton(w,text='Enable OCR (Tesseract required)',variable=self.ocr).pack(anchor='w',padx=20,pady=6);ttk.Checkbutton(w,text='Record local performance metrics',variable=self.log).pack(anchor='w',padx=20,pady=6)
        ttk.Checkbutton(w,text='Enable interactive 3D motion (disable for low power)',variable=self.motion_enabled).pack(anchor='w',padx=20,pady=6)
        ttk.Checkbutton(w,text='Read opt-in local Blender context during capture',variable=self.link).pack(anchor='w',padx=20,pady=6)
        ttk.Label(w,text='Also enable Share local context in the Blender add-on. No scene names or file paths are shared.',wraplength=470).pack(anchor='w',padx=20,pady=4)
        def done():self.persist();w.destroy()
        w.protocol('WM_DELETE_WINDOW',done)
        ttk.Button(w,text='Save settings',style='Accent.TButton',command=done).pack(anchor='e',padx=20,pady=14)
    def coach_instruction(self):
        goal=self.goal.get().strip()
        if self.step and getattr(self,'previous_goal',None)==goal:return self.step.instruction
        if goal:
            try:return guide(goal,[],self.guide_index,self.lang.get()=='Tamil').instruction
            except Exception:pass
        return 'Task guidance: enter a goal in the dashboard. For automatic Blender tool tips, enable Cursor Coach in the Blender extension.'
    def toggle_coach(self):
        if self.coach.enabled:self.stop_coach();return
        if self.busy:return
        if not messagebox.askokcancel('Live cursor coach','Show the current task instruction beside your cursor when you click in another app? No screenshots or typed input are recorded. Restore this dashboard to stop. For automatic Blender tool recognition use the native extension.'):return
        self.clear_overlay()
        self.coach_text=self.coach_instruction()
        if self.coach.start():self.live_text.set('Stop live coach');self.status.set('Live coach active • restore dashboard to stop');self.root.iconify()
    def stop_coach(self):
        was=self.coach.enabled;self.coach.stop();self.live_text.set('Start live coach')
        if was:self.status.set('Live coach stopped • screen capture is on demand')
    def preview_coach(self):
        try:self.coach.preview(self.coach_instruction())
        except Exception as e:self.status.set('Popup preview unavailable: '+str(e))
    def set_answer(self,s):
        import re
        match=re.match(r'(\d+)/(\d+) •',s)
        self.progress.set(f'STEP {match[1]} OF {match[2]}' if match else ('GUIDE COMPLETE' if self.step and self.step.done else 'OFFLINE GUIDANCE'))
        self.answer.configure(state='normal'); self.answer.delete('1.0','end'); main,sep,source=s.partition('\n\nSource: '); self.answer.insert('1.0',main); self.answer.insert('end',sep+source,'source') if sep else None; self.answer.configure(state='disabled')
    def clear_overlay(self):
        if self.overlay:
            try:self.overlay.destroy()
            except tk.TclError:pass
            self.overlay=None
    def cancel(self):
        self.stop_coach()
        self.offline_only=False;self.job+=1; self.busy=False; self.go.configure(state='normal'); self.clear_overlay(); self.img=None; self.elements=[]; self.step=None; self.capture_hwnd=None; self.scene_context=None; self.prior=''; self.guide_index=0; self.preview.configure(image='',text='No capture yet'); self.preview.image=None; self.capture_info.set('Local capture · no screen history'); self.tree.delete(*self.tree.get_children()); self.set_answer(''); self.progress.set('Ready to guide'); self.status.set('Cleared • an in-flight local request may finish, but its result is discarded.'); self.root.deiconify()
    def start(self,next_step,index_override=None):
        if self.busy:return
        self.stop_coach()
        goal=self.goal.get().strip()
        if not goal or len(goal)>600: messagebox.showinfo('Task','Enter a goal of 1–600 characters.'); return
        if not messagebox.askokcancel('Screen capture permission','The primary screen will be captured once after 3 seconds. Switch to the target window. Close sensitive content first. Screen image stays on this PC. Continue?'):return
        self.guide_index=self.guide_index+(0 if 'context prerequisite' in self.step.source else 1) if next_step and self.step and not self.step.done and getattr(self,'previous_goal',None)==goal else 0
        if index_override is not None:self.guide_index=max(0,index_override)
        self.previous_goal=goal;self.offline_only=False
        opts=(goal,self.lang.get()=='Tamil',self.mode.get(),self.ocr.get(),self.log.get(),self.guide_index,self.link.get())
        self.clear_overlay(); self.busy=True; self.job+=1; job=self.job; self.go.configure(state='disabled'); self.status.set('Switch to your target window within 3 seconds…'); self.root.iconify()
        self.root.after(3000,lambda:self.capture(job,opts))
    def capture(self,job,opts):
        if job!=self.job:return
        threading.Thread(target=self.worker,args=(job,opts),daemon=True).start()
    def worker(self,job,opts):
        goal,tamil,mode,ocr,logging,index,link=opts; t=time.monotonic(); notes=[]
        try:
            hwnd=foreground_handle();img=grab()
            try: els=elements_for_screen(img.width,img.height,hwnd)
            except Exception as e: els=[]; notes.append('UIA unavailable: '+str(e)[:100])
            if ocr:
                try: els+=ocr_elements(img,len(els)+1)
                except Exception as e: notes.append('OCR unavailable: '+str(e)[:100])
            if hwnd!=foreground_handle():raise RuntimeError('Foreground window changed during capture; try again.')
            is_blender=foreground_is_blender(hwnd)
            state=read_context() if link and is_blender else None
            if is_blender and not els:notes.append('Blender controls are custom-drawn; use the native extension')
            if state:notes.append('Blender context linked')
            step=guide(goal,els,index,tamil,state) if mode=='ROOK-MIND' else local_step(goal,els,tamil)
            elapsed=time.monotonic()-t
            if logging:
                try:self.db.parent.mkdir(parents=True,exist_ok=True); record_metric(self.db,step.source,elapsed,'success' if step.target is not None else 'no target')
                except Exception as e:notes.append('Metrics unavailable')
            self.q.put((job,'result',(img,els,step,elapsed,notes,False,hwnd,state)))
        except Exception as e:self.q.put((job,'error',str(e)))
    def poll(self):
        try:
            while True:
                job,kind,data=self.q.get_nowait()
                if kind=='voice_done': self.voice_busy=False; continue
                if job!=self.job:continue
                if kind=='voice': self.status.set(data); continue
                self.busy=False; self.go.configure(state='normal'); self.root.deiconify()
                if kind=='error':
                    self.img=None; self.elements=[]; self.step=None; self.capture_hwnd=None; self.scene_context=None; self.tree.delete(*self.tree.get_children()); self.preview.configure(image='',text='Capture failed'); self.preview.image=None; self.capture_info.set('Capture unavailable'); self.set_answer(''); self.status.set('Operation failed: '+data); continue
                self.render(*data)
        except queue.Empty:pass
        self.root.after(100,self.poll)
    def render(self,img,els,step,elapsed,notes,demo,hwnd=None,state=None):
        self.offline_only=False;self.capture_hwnd=hwnd;self.scene_context=state;self.img=img; self.elements=els; self.step=step; self.is_demo=demo; self.set_answer(step.instruction+'\n\nSource: '+step.source); self.tree.delete(*self.tree.get_children())
        for e in els:self.tree.insert('','end',values=(e.id,e.name,e.source))
        self.draw_preview(); self.capture_info.set(f'{len(els)} controls · {img.width} × {img.height}'+(' · Blender '+str(state.get('mode')) if state else '')); self.status.set(('Demo (synthetic) • ' if demo else 'Capture complete • ')+f'{len(els)} controls • {elapsed:.2f}s'+(' • '+'; '.join(notes) if notes else ''))
    def preview_resize(self,event):
        if not self.img:return
        if self.preview_job is not None:self.root.after_cancel(self.preview_job)
        self.preview_job=self.root.after(130,self.resize_preview)
    def resize_preview(self):
        self.preview_job=None
        if self.img:self.draw_preview()
    def draw_preview(self):
        from PIL import ImageDraw,ImageTk
        im=self.img.copy(); d=ImageDraw.Draw(im); target=find_target(self.elements,self.step.target)
        if target:d.rectangle(target.box,outline='#00f5ce',width=6)
        im.thumbnail((max(1,self.preview.winfo_width()-10),max(1,self.preview.winfo_height()-10))); p=ImageTk.PhotoImage(im); self.preview.configure(image=p,text=''); self.preview.image=p
    def select(self,event):
        selection=self.tree.selection()
        if self.busy or not selection:return
        ident=int(self.tree.item(selection[0],'values')[0]); e=find_target(self.elements,ident)
        if e:self.step=Step('Manually selected: '+e.name,e.id,False,'manual');self.set_answer(self.step.instruction);self.draw_preview()
    def highlight(self):
        if self.busy or not self.step or not self.img:return
        target=find_target(self.elements,self.step.target)
        if not target: messagebox.showinfo('Highlight','No grounded control.');return
        if self.is_demo: self.draw_preview(); return
        if sys.platform!='win32':messagebox.showinfo('Highlight','Desktop overlay is Windows-only; preview remains available.');return
        self.clear_overlay(); self.root.iconify(); job=self.job; self.root.after(850,lambda:self.show_target(target) if job==self.job and not self.busy else None)
    def show_target(self,target):
        if not self.img or not self.step or self.step.target!=target.id:
            self.root.deiconify();return
        x,y,r,b=target.box; w,h=r-x,b-y
        try:
            from PIL import ImageChops,ImageStat
            if self.capture_hwnd is not None and foreground_handle()!=self.capture_hwnd:
                self.root.deiconify();self.status.set('Target window changed. Capture again.');return
            fresh=grab()
            if fresh.size!=self.img.size or sum(ImageStat.Stat(ImageChops.difference(fresh.crop(target.box),self.img.crop(target.box))).mean)/3>16:
                self.root.deiconify(); self.status.set('Target changed. Capture again before highlighting.'); return
        except Exception as e:
            self.root.deiconify(); self.status.set('Cannot verify highlight: '+str(e)); return
        # No input injection. Four thin borders, no filled obstruction.
        o=tk.Toplevel(self.root); self.overlay=o; o.overrideredirect(True); o.attributes('-topmost',True); o.configure(bg='#ff00ff'); o.wm_attributes('-transparentcolor','#ff00ff'); o.geometry(f'{w+8}x{h+8}+{max(0,x-4)}+{max(0,y-4)}'); c=tk.Canvas(o,bg='#ff00ff',highlightthickness=0); c.pack(fill='both',expand=True); c.create_rectangle(3,3,w+4,h+4,outline='#00ffcc',width=4); o.update_idletasks()
        try:
            from ctypes import wintypes
            u=ctypes.windll.user32;u.GetAncestor.argtypes=[wintypes.HWND,wintypes.UINT];u.GetAncestor.restype=wintypes.HWND
            u.GetWindowLongW.argtypes=[wintypes.HWND,ctypes.c_int];u.GetWindowLongW.restype=ctypes.c_long
            u.SetWindowLongW.argtypes=[wintypes.HWND,ctypes.c_int,ctypes.c_long];u.SetWindowLongW.restype=ctypes.c_long
            hwnd=u.GetAncestor(o.winfo_id(),2);style=u.GetWindowLongW(hwnd,-20);u.SetWindowLongW(hwnd,-20,style|0x20|0x80000|0x08000000)
            if u.GetWindowLongW(hwnd,-20)&0x08000020!=0x08000020:raise RuntimeError('Cannot make overlay non-interactive')
        except Exception as e:
            self.clear_overlay();self.root.deiconify();self.status.set('Highlight unavailable: '+str(e));return
        job=self.job; o.after(4500,lambda:self.clear_overlay() if self.overlay is o else None); self.root.after(4600,lambda:self.root.deiconify() if job==self.job and not self.busy else None)
    def demo(self):
        if self.busy:return
        from PIL import Image,ImageDraw
        img=Image.new('RGB',(900,520),'#edf3fb'); d=ImageDraw.Draw(img); d.rectangle((0,0,900,55),fill='#185abd'); d.text((20,20),'DEMO DOCUMENT EDITOR',fill='white'); els=[Element(1,'File','Button',(20,70,130,120),'Demo'),Element(2,'Save as PDF','Button',(150,70,300,120),'Demo'),Element(3,'Print','Button',(320,70,420,120),'Demo')]
        for e in els:d.rectangle(e.box,fill='#ffffff',outline='#8193a7',width=2);d.text((e.box[0]+10,e.box[1]+15),e.name,fill='#101827')
        d.rectangle((200,155,700,490),fill='white'); d.text((240,185),'Sample document - no private information',fill='#101827'); self.goal.set('convert document to pdf'); self.guide_index=0; self.previous_goal=self.goal.get(); self.render(img,els,guide(self.goal.get(),els,0,self.lang.get()=='Tamil'),0,[],True)
    def speak(self):
        if not self.step or self.voice_busy:return
        self.speak_text(self.step.instruction)
    def speak_text(self,text):
        if self.voice_busy:return
        self.voice_busy=True; tamil=self.lang.get()=='Tamil'; job=self.job
        def run():
            try:
                import pyttsx3
                e=pyttsx3.init(); voices=e.getProperty('voices'); match=next((v for v in voices if ('tamil' in (v.name+' '+v.id).lower() or 'ta-in' in v.id.lower())),None)
                if tamil and not match: raise RuntimeError('Install a Tamil SAPI voice; Tamil text remains available.')
                if tamil:e.setProperty('voice',match.id)
                e.say(text);e.runAndWait()
            except Exception as err:self.q.put((job,'voice','Voice: '+str(err)))
            finally:self.q.put((job,'voice_done',None))
        threading.Thread(target=run,daemon=True).start()
    def blender_install(self):
        messagebox.showinfo('Blender native tutor','In Blender 4.2 or newer, open Edit > Preferences > Get Extensions. Use the menu > Install from Disk and select blender/ROOK_Vision_Blender_Extension.zip from the project folder. Enable the add-on if required. In the 3D Viewport press N and choose Rook Vision. Click Start Cursor Coach and select Move / Rotate / Bevel etc. The native tutor runs offline.')
    def blender_tutor(self):
        w=tk.Toplevel(self.root); w.title('ROOK VISION | Blender Studio'); w.geometry('720x440'); w.configure(bg=BG)
        ttk.Label(w,text='BLENDER STUDIO • Guided learning',font=('Segoe UI',17,'bold')).pack(anchor='w',padx=20,pady=15)
        topic=tk.StringVar(value=self.lesson_topic.get()); idx=[0]; display=tk.StringVar(); count=tk.StringVar()
        combo=ttk.Combobox(w,textvariable=topic,values=list(LESSONS),state='readonly',width=43); combo.pack(fill='x',padx=20)
        ttk.Label(w,textvariable=count).pack(anchor='w',padx=20,pady=10)
        ttk.Label(w,textvariable=display,wraplength=650,font=('Segoe UI',14)).pack(fill='x',padx=20,pady=10)
        def refresh():
            display.set(lesson_step(topic.get(),idx[0],self.lang.get()=='Tamil')); count.set(f'Step {idx[0]+1} / {len(LESSONS[topic.get()])} • confirm progress manually'); self.lesson_topic.set(topic.get())
        def advance(n):
            idx[0]=max(0,min(len(LESSONS[topic.get()])-1,idx[0]+n)); refresh()
        def changed(event): idx[0]=0; refresh()
        combo.bind('<<ComboboxSelected>>',changed)
        row=ttk.Frame(w); row.pack(fill='x',padx=20,pady=10)
        ttk.Button(row,text='Back',command=lambda:advance(-1)).pack(side='left'); ttk.Button(row,text='Done / Next',command=lambda:advance(1)).pack(side='left',padx=6); ttk.Button(row,text='Speak',command=lambda:self.speak_text(display.get())).pack(side='left',padx=6)
        def use_goal():
            self.goal.set('Blender: '+topic.get()); w.destroy()
        ttk.Button(row,text='Use as screen AI goal',command=use_goal).pack(side='left',padx=6)
        ttk.Button(w,text='Native extension installation',command=self.blender_install).pack(anchor='w',padx=20); refresh()
    def ask_offline(self):
        w=tk.Toplevel(self.root); w.title('ROOK-MIND | Offline task guide'); w.geometry('670x480'); w.configure(bg=BG)
        ttk.Label(w,text='ROOK-MIND 1.0 • Ask in Tamil or English',font=('Segoe UI',16,'bold')).pack(anchor='w',padx=18,pady=14)
        query=tk.StringVar(value=self.goal.get()); entry=ttk.Entry(w,textvariable=query); entry.pack(fill='x',padx=18,pady=6)
        out=tk.Text(w,wrap='word',height=12,bg=PANEL,fg=TEXT,font=('Segoe UI',12)); out.pack(fill='both',expand=True,padx=18,pady=8); out.configure(state='disabled')
        index=[0]; current=['']; answer=[None]
        def show(reset=False):
            text=query.get().strip()
            if not text:return
            if reset or text!=current[0]:index[0]=0; current[0]=text
            elif answer[0] and not answer[0].done:index[0]+=1
            try: answer[0]=guide(text,[],index[0],self.lang.get()=='Tamil'); msg=answer[0].instruction+'\n\n'+answer[0].source
            except Exception as e:msg='Model unavailable: '+str(e)
            out.configure(state='normal');out.delete('1.0','end');out.insert('1.0',msg);out.configure(state='disabled')
        row=ttk.Frame(w);row.pack(fill='x',padx=18,pady=8)
        ttk.Button(row,text='Ask',command=lambda:show(True)).pack(side='left');ttk.Button(row,text='Done / Next',command=show).pack(side='left',padx=5);ttk.Button(row,text='Speak',command=lambda:self.speak_text(answer[0].instruction) if answer[0] else None).pack(side='left');entry.bind('<Return>',lambda e:show(True))
        entry.focus_set()
    def show_metrics(self):
        try: rows=metrics(self.db); messagebox.showinfo('Opt-in metrics','Source | Samples | Mean ms | Grounded targets\n'+'\n'.join(' | '.join(map(str,r)) for r in rows) if rows else 'No metrics recorded. Enable Metrics first.')
        except Exception as e:messagebox.showerror('Metrics',str(e))
    def close(self): self.persist(); self.stop_coach(); self.job+=1; self.clear_overlay(); self.root.destroy()

if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()
