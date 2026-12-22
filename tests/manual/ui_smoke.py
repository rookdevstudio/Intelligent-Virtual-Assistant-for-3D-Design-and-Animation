import sys,tkinter as tk,subprocess,time
sys.path.insert(0,'.')
from app import App
from PIL import ImageGrab
def shot(w,path):
    w.update();x,y=w.winfo_rootx(),w.winfo_rooty();ImageGrab.grab(bbox=(x,y,x+w.winfo_width(),y+w.winfo_height())).save(path)
root=tk.Tk(); a=App(root);root.geometry('1240x740+25+20');root.update();a.demo();root.update();
assert len(a.tree.get_children())==3
assert 'Source:' in a.answer.get('1.0','end')
root.update();time.sleep(.25);root.update();time.sleep(.25);root.update();shot(root,'dashboard_smoke.png')
a.choose_goal('How to add materials in Blender?');a.ask_inline();root.update();assert a.step and a.offline_only and not a.img
old=a.guide_index;a.next_instruction();assert a.guide_index==old+1 or a.step.done
root.update();a.coach.display(750,350,'Select your mesh. Open Material Properties and choose New to create a material.');root.update();time.sleep(.15);root.update();shot(a.coach.win,'popup_smoke.png');a.coach.hide();a.cancel();root.update();assert not a.tree.get_children() and not a.img
root.geometry('1030x650');root.update();print('minimum layout',a.body.winfo_width(),a.body.winfo_height(),a.tree.winfo_height());assert a.tree.winfo_height()>20
root.destroy();print('GUI smoke passed')
