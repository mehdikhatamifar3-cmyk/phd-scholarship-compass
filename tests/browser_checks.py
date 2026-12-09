"""Optional real-browser checks. Requires Playwright; no app dependency changes.

Run: python tests/browser_checks.py
Or pass --browser-config to a JSON file with executablePath and args.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.request

def main():
    from playwright.sync_api import sync_playwright, expect
    parser=argparse.ArgumentParser()
    parser.add_argument('--browser-config',type=Path)
    parser.add_argument('--screenshots',type=Path)
    parser.add_argument('--port',type=int,default=8515)
    args=parser.parse_args()
    project=Path(__file__).resolve().parents[1]
    config=json.loads(args.browser_config.read_text()) if args.browser_config else {}
    browser_options={'headless':True}
    if config:
        browser_options.update(executable_path=config['executablePath'],args=config.get('args',[]))
    url=f'http://127.0.0.1:{args.port}'
    if args.screenshots:
        args.screenshots.mkdir(parents=True,exist_ok=True)
    def capture(page,name):
        if args.screenshots:
            page.screenshot(path=str(args.screenshots/(name+'.png')))
    with tempfile.TemporaryFile(mode='w+t') as log:
        server=subprocess.Popen([sys.executable,'-m','streamlit','run','streamlit_app.py','--server.headless','true','--server.port',str(args.port),'--server.address','127.0.0.1'],cwd=project,stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                try:
                    urllib.request.urlopen(url+'/_stcore/health',timeout=.5)
                    break
                except Exception:
                    time.sleep(.1)
            else:
                raise RuntimeError('Local Streamlit test server did not become ready.')
            with sync_playwright() as p:
                browser=p.chromium.launch(**browser_options)
                page=browser.new_page(viewport={'width':1440,'height':1050})
                errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url)
                page.locator('.path-deck').wait_for(timeout=25000)
                assert page.locator('.path-card').count()==2
                assert page.locator('.st-key-fit_workspace').count()==0
                closed_width=page.locator('[data-stage="fit"]').bounding_box()['width']
                capture(page,'desktop_landing_final')
                page.get_by_role('button',name='Open PhD with me',exact=True).click()
                page.locator('.st-key-fit_workspace').wait_for(timeout=20000)
                page.wait_for_timeout(800)  # Let the 700 ms card transition settle.
                open_width=page.locator('[data-stage="fit"]').bounding_box()['width']
                parked_width=page.locator('[data-stage="scholarship"]').bounding_box()['width']
                assert open_width>closed_width and parked_width<closed_width
                page.get_by_role('combobox',name='Your qualification and research background').click()
                page.get_by_role('option',name="Research master's",exact=True).click()
                expect(page.locator('.centre-score')).to_have_text('1 / 8',timeout=15000)
                page.get_by_role('button',name='Open scholarship preparation',exact=True).click()
                page.locator('.st-key-scholarship_workspace').wait_for(timeout=20000)
                page.get_by_role('combobox',name='Which recent academic performance band fits your record?').click()
                page.get_by_role('option',name='75–84% — assessed or suitable percentage scale',exact=True).click()
                expect(page.locator('.centre-score')).not_to_have_text('Start here',timeout=15000)
                score=page.locator('.centre-score').text_content()
                page.get_by_role('button',name='Open PhD with me',exact=True).click()
                page.locator('.st-key-fit_workspace').wait_for(timeout=20000)
                field=page.get_by_role('combobox',name='Your qualification and research background')
                expect(field).to_have_value("Research master's")
                page.wait_for_timeout(800)
                capture(page,'desktop_fit_final')
                page.get_by_role('button',name='Back to both cards',exact=True).click()
                expect(page.locator('.path-deck')).to_have_attribute('data-active','home')
                page.get_by_role('button',name='Open scholarship preparation',exact=True).focus()
                page.keyboard.press('Enter')
                page.locator('.st-key-scholarship_workspace').wait_for(timeout=20000)
                page.get_by_role('button',name='Back to both cards',exact=True).focus()
                page.keyboard.press('Escape')
                expect(page.locator('.path-deck')).to_have_attribute('data-active','home')
                mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
                mobile.on('pageerror',lambda e:errors.append(str(e)))
                mobile.goto(url)
                mobile.locator('.path-deck').wait_for(timeout=25000)
                capture(mobile,'mobile_landing_final')
                mobile.get_by_role('button',name='Open scholarship preparation',exact=True).click()
                mobile.locator('.st-key-scholarship_workspace').wait_for(timeout=20000)
                mobile.wait_for_timeout(800)
                capture(mobile,'mobile_scholarship_final')
                assert not mobile.evaluate('document.documentElement.scrollWidth > innerWidth')
                assert mobile.locator('[data-testid="stException"]').count()==0
                assert page.locator('[data-testid="stException"]').count()==0
                reduced=browser.new_page(viewport={'width':1000,'height':800},reduced_motion='reduce')
                reduced.goto(url)
                reduced.locator('.path-deck').wait_for(timeout=25000)
                duration=reduced.locator('.card-front').first.evaluate('e=>getComputedStyle(e).transitionDuration')
                assert duration=='0s'
                assert not errors,errors
                browser.close()
                print(json.dumps({'desktop_card_width_before':round(closed_width),'active_width':round(open_width),'parked_width':round(parked_width),'live_scholarship_range':score,'answer_retention':True,'keyboard':True,'mobile_overflow':False,'reduced_motion':True,'browser_errors':errors}))
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()

if __name__=='__main__':
    main()
