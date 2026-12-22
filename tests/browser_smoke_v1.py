"""Real Chromium smoke test, with explicitly simulated Blender telemetry only."""
import sys, threading, tempfile, time, os, shutil
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright, expect
import web_studio
from rookvision import studio_link as bridge

def main():
    server=web_studio.make_server(0); thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    with tempfile.TemporaryDirectory() as tmp, patch('rookvision.studio_link.data_dir',return_value=Path(tmp)), sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('ROOK_TEST_CHROMIUM') or shutil.which('chromium'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://'+server.host_header);expect(page.locator('#service-status')).to_contain_text('online');expect(page.locator('h1')).to_contain_text('What will you create?');page.screenshot(path=str(Path(tmp)/'home.png'));print('PASS ready UI / home')
        page.locator('#prompt').fill('How to add materials in Blender?');page.locator('#prompt').press('Enter');expect(page.locator('.reply')).to_contain_text('Select a mesh');page.locator('.thread [data-topic]').click();expect(page.locator('.offline-steps')).to_contain_text('Materials and color');expect(page.locator('.offline-steps li')).to_have_count(5);expect(page.locator('[data-action="next"]')).to_be_disabled();page.screenshot(path=str(Path(tmp)/'workspace.png'));print('PASS real offline model inference / 5 steps / disconnected controls')
        page.locator('#language').select_option('ta');page.locator('#prompt').fill('How to add materials in Blender?');page.locator('#prompt').press('Enter');expect(page.locator('.offline-steps li')).to_have_count(5);assert any('\u0b80'<=c<='\u0bff' for c in page.locator('.offline-steps').inner_text());print('PASS Tamil guidance')
        page.locator('nav [data-nav="learn"]').click();expect(page.locator('.lesson-grid button')).to_have_count(22);page.locator('#search').fill('material');expect(page.locator('.lesson-grid button')).to_have_count(1);print('PASS lesson library / search')
        page.locator('nav [data-nav="brain"]').click();page.locator('#shortcut-search').fill('extrude');expect(page.locator('#shortcut-list')).to_contain_text('Extrude');page.locator('nav [data-nav="history"]').click();expect(page.locator('.history-row')).to_have_count(3);print('PASS shortcut search / session history')
        page.locator('nav [data-nav="models"]').click();expect(page.locator('.setting-card')).to_contain_text('27');page.locator('nav [data-nav="settings"]').click();page.locator('#health-refresh').click();expect(page.locator('#health-info')).to_contain_text('Ready-to-run UI');page.locator('#light-setting').check();expect(page.locator('#root')).to_have_class('app light');page.locator('#low-setting').check();expect(page.locator('#root')).to_have_class('app light low-motion');print('PASS model information / health / themes / reduced motion')
        page.locator('#connect').click();expect(page.locator('#connect-dialog')).to_be_visible();expect(page.locator('#dialog-state')).to_contain_text('No fresh');page.locator('#open-workspace').click();expect(page.locator('#live-badge')).to_have_text('OFFLINE');print('PASS connection setup / no fabricated connected state')
        session='a'*32;scene={'pid':123,'version':'TEST-ONLY','mode':'OBJECT','object_type':'MESH','tool':'Move','material_count':0,'camera':True};workflow={'topic':'Materials and color','index':0,'total':5,'text':'Test fixture: select mesh','where':'3D Viewport','kind':'manual'}
        def publish(ack=''):bridge.send('state',session,state=scene,workflow=workflow,notice='Simulated heartbeat',ack=ack,speak=0,tamil=False)
        publish();expect(page.locator('#live-badge')).to_have_text('CONNECTED');expect(page.locator('#scene-info')).to_contain_text('TEST-ONLY');page.locator('[data-action="test"]').first.click();cmd=bridge.fresh('command');assert cmd['action']=='test';publish(cmd['id']);expect(page.locator('#activity-text')).to_contain_text('acknowledged');page.locator('[data-action="next"]').click();cmd=bridge.fresh('command');assert cmd['action']=='next';workflow.update(index=1,text='Test fixture: next step');publish(cmd['id']);expect(page.locator('#progress-text')).to_have_text('1 / 5');print('PASS simulated heartbeat / test command / next / acknowledgement')
        bridge.remove('state');expect(page.locator('#live-badge')).to_have_text('OFFLINE');expect(page.locator('[data-action="next"]')).to_be_disabled();page.set_viewport_size({'width':1024,'height':600});page.locator('nav [data-nav="home"]').click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors;print('PASS disconnect / compact layout / no JavaScript exceptions');browser.close()
    server.shutdown();server.server_close();thread.join()
if __name__=='__main__':main()
