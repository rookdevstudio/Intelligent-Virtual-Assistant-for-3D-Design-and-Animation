"""Optional topmost controls for the live Blender workflow; actual cursor text is drawn by Blender."""
import json,sys,time,tkinter as tk,urllib.request
from tkinter import ttk
from rookvision.live import popup_position
from rookvision.screen import dpi_awareness

def main():
    port=int(sys.argv[1]);base=f'http://127.0.0.1:{port}';token='';root=tk.Tk();root.title('ROOK / LIVE GUIDE');root.configure(bg='#101522');root.attributes('-topmost',True);root.resizable(False,False)
    top=tk.Frame(root,bg='#222b48');top.pack(fill='x');tk.Label(top,text='●  ROOK / LIVE GUIDE',font=('Segoe UI',11,'bold'),bg='#222b48',fg='#a4b4ff').pack(side='left',padx=12,pady=10);tk.Button(top,text='×',command=root.destroy,relief='flat',bg='#222b48',fg='white').pack(side='right',padx=6)
    step=tk.StringVar(value='Awaiting Blender');text=tk.StringVar(value='Connect Blender to begin.');where=tk.StringVar();notice=tk.StringVar();tk.Label(root,textvariable=step,bg='#101522',fg='#8ea6ff',font=('Segoe UI',10,'bold')).pack(anchor='w',padx=12,pady=(10,4));tk.Label(root,textvariable=text,bg='#192235',fg='#f4f7ff',font=('Segoe UI',11),wraplength=320,justify='left',anchor='w',padx=10,pady=12).pack(fill='x',padx=12);tk.Label(root,textvariable=where,bg='#101522',fg='#a7b5d0',wraplength=320,justify='left').pack(anchor='w',padx=12,pady=5)
    bar=tk.Frame(root,bg='#101522');bar.pack(padx=10,pady=4);buttons={}
    def req(path,payload=None):
        nonlocal token
        if payload is not None and not token:token=req('/api/session')['token']
        r=urllib.request.Request(base+path,data=json.dumps(payload).encode() if payload is not None else None,headers={'Content-Type':'application/json','X-Rook-Token':token})
        with urllib.request.urlopen(r,timeout=.8) as f:return json.load(f)
    def action(a):
        try:
            r=req('/api/action',{'action':a});notice.set(r.get('message') or ('Accepted' if r.get('ok') else 'Unavailable'))
        except Exception as e:notice.set(str(e)[:100])
    def copy():root.clipboard_clear();root.clipboard_append(text.get());notice.set('Instruction copied')
    for label,a in [('Text','copy'),('Speak','speak'),('Test','test'),('Back','back'),('Next','next'),('Stop','cancel')]:
        b=ttk.Button(bar,text=label,width=6,command=copy if a=='copy' else lambda a=a:action(a));b.pack(side='left',padx=1);buttons[a]=b
    # The yellow cursor is drawn on the hint control and never moves the OS pointer.
    coach=tk.Canvas(root,height=72,bg='#101522',highlightthickness=0,width=340)
    coach.pack(fill='x',padx=12)
    stamp=None
    since=time.monotonic()
    tip=''
    label=''
    def reset(event=None):
        nonlocal since
        since=time.monotonic()
        coach.delete('pointer')
    def click(e):
        if not label:return
        if e.y>33 and e.x<coach.winfo_width()*.62:action('hint')
        elif e.y>33:
            nonlocal since
            since=time.monotonic()-15
    coach.bind('<Button-1>',click)
    for event in ('<Motion>','<KeyPress>','<MouseWheel>'):
        root.bind(event,reset)
    def animate():
        coach.delete('pointer')
        elapsed=time.monotonic()-since
        if label and elapsed>=15:
            t=(elapsed-15)%3.3
            travel=(1-min(1,t/.9))**3
            x=coach.winfo_width()*.52+35*travel
            y=49-32*travel
            if .9<t<1.7:
                r=5+(t-.9)*16
                coach.create_oval(x-r,y-r,x+r,y+r,outline='#ffce60',width=2,tags='pointer')
            coach.create_polygon(x,y,x+3,y+21,x+9,y+14,x+19,y+13,fill='#ffce60',outline='#231a0d',tags='pointer')
        root.after(70 if label and elapsed>=15 else 180,animate)
    def guide(v,ta):
        nonlocal stamp,label,tip
        identity=(v.get('topic'),v.get('index'),v.get('guide_tip'),v.get('text'),ta,coach.winfo_width())
        if stamp==identity:return
        stamp=identity
        reset()
        coach.delete('all')
        label=''
        if not v.get('topic'):return
        tip=v.get('guide_tip') or v.get('shortcut') or v.get('where','')
        label='Blender-ல் காட்டு' if ta else 'Show in Blender'
        w=coach.winfo_width()
        coach.create_text(w/2,16,text=tip[:70],width=w-8,fill='#ffda81',font=('Segoe UI',9,'bold'))
        for a,b,title in ((0,w*.62,label),(w*.62+4,w,'காட்டவும்' if ta else 'Show me')):
            coach.create_rectangle(a,33,b,70,fill='#183c43',outline='')
            coach.create_text((a+b)/2,51,text=title,fill='white',font=('Segoe UI',10,'bold'))
    animate()
    progress=ttk.Progressbar(root,maximum=100);progress.pack(fill='x',padx=12,pady=6);tk.Label(root,textvariable=notice,bg='#101522',fg='#a7b5d0',wraplength=320).pack(padx=12,pady=(0,9));misses=0
    def poll():
        nonlocal misses
        try:
            s=req('/api/state');p=s.get('packet');v=p.get('workflow',{}) if p else {};i=v.get('index',0);n=v.get('total',0);active=bool(v.get('topic'));step.set(('COMPLETE' if v.get('kind')=='done' else f'STEP {i+1} / {n}') if active else ('Blender connected' if p else 'Blender disconnected'));text.set(v.get('text') or 'Ask a Blender task in ROOK VISION.');where.set(v.get('where',''));progress['value']=100*i/max(n,1);buttons['test'].configure(state='normal' if p and not s['pending'] else 'disabled');buttons['speak'].configure(state='normal' if v.get('text') and not s['voiceBusy'] else 'disabled');buttons['copy'].configure(state='normal' if v.get('text') else 'disabled');buttons['back'].configure(state='normal' if active and i and not s['pending'] else 'disabled');buttons['next'].configure(state='normal' if active and i<n and not s['pending'] else 'disabled');buttons['cancel'].configure(state='normal' if active and not s['pending'] else 'disabled');misses=0
            guide(v,p and p.get('tamil'))
        except Exception:
            guide({},False)
            misses+=1;step.set('Local service unavailable');text.set('Restart ROOK VISION.');where.set('');progress['value']=0
            for b in buttons.values():b.configure(state='disabled')
            if misses>=5:root.destroy();return
        root.after(650,poll)
    root.update_idletasks();x,y=root.winfo_pointerxy();px,py=popup_position(x,y,root.winfo_reqwidth(),root.winfo_reqheight(),(0,0,root.winfo_screenwidth(),root.winfo_screenheight()));root.geometry(f'+{px}+{py}');poll();root.mainloop()
if __name__=='__main__':dpi_awareness();main()
