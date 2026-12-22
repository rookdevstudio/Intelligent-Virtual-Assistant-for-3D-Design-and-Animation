"""Optional GUI check: run with project root on PYTHONPATH and a display; not a unittest discovery file."""
import sys, tkinter as tk, time, os
from tempfile import TemporaryDirectory
profile=TemporaryDirectory();os.environ["LOCALAPPDATA"]=profile.name
from app import App
root=tk.Tk();errors=[]
root.report_callback_exception=lambda *e:errors.append(e)
a=App(root)
def settle(t=.3):
    end=time.monotonic()+t
    while time.monotonic()<end:root.update();time.sleep(.015)
settle(); a.demo();settle();assert a.progress.get()=='STEP 1 OF 3';assert len(a.tree.get_children())==3
for n in range(3):a.next_instruction();settle(.1)
assert a.step.done and a.progress.get()=='GUIDE COMPLETE';a.next_instruction();assert a.step.done;a.back_instruction();assert not a.step.done
# Offline material guidance and no screen retained.
a.goal.set('How to add materials in Blender?');a.ask_inline();settle();assert a.img is None and a.progress.get()=='STEP 1 OF 4';a.next_instruction();assert a.progress.get()=='STEP 2 OF 4';a.back_instruction();assert a.progress.get()=='STEP 1 OF 4'
a.demo();settle();root.geometry('1240x740+10+10');settle(.5)
root.geometry('1030x650+10+10');settle(.5);print('Compact table visible:',a.tree.winfo_viewable(), 'height',a.tree.winfo_height());assert a.tree.winfo_height()>=55 and a.tree.winfo_viewable()
a.preview_coach();settle(.3);assert a.coach.win and a.coach.win.winfo_viewable();a.coach.hide()
a.diagnostics();settle();a.library();settle();a.settings();settle();assert not errors,errors
a.close();profile.cleanup();print('GUI smoke checks passed')
