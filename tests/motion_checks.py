"""Focused real-browser checks for asynchronous card navigation.

Run with --browser-config as in browser_checks.py. Development tools only.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.request

PROBE='''
window.journeyTransitions=[];
if(document.startViewTransition){
  const original=document.startViewTransition.bind(document);
  document.startViewTransition=update=>{
    const record={start:performance.now()}, transition=original(update);
    window.journeyTransitions.push(record);
    transition.ready.then(()=>{
      record.readyMs=performance.now()-record.start;
      record.groups=document.getAnimations().map(a=>a.effect.pseudoElement).filter(Boolean);
    },error=>record.skipped=error.name);
    transition.finished.then(()=>record.finished=true,()=>record.finished=true);
    return transition;
  };
}
'''

def main():
    from playwright.sync_api import sync_playwright, expect
    parser=argparse.ArgumentParser()
    parser.add_argument('--browser-config',type=Path)
    parser.add_argument('--screenshots',type=Path)
    parser.add_argument('--port',type=int,default=8518)
    parser.add_argument('--base-path',default='')
    args=parser.parse_args()
    project=Path(__file__).resolve().parents[1]
    config=json.loads(args.browser_config.read_text()) if args.browser_config else {}
    launch={'headless':True}
    if config: launch.update(executable_path=config['executablePath'],args=config.get('args',[]))
    url=f'http://127.0.0.1:{args.port}'+('/'+args.base_path.strip('/') if args.base_path else '')
    names={'about':'Meet Dr Khatamifar','fit':'Open PhD with me','scholarship':'Open scholarship preparation','home':'Back to all cards'}
    errors=[]

    def idle(page,stage):
        page.wait_for_function('''stage=>{
            if(document.documentElement.hasAttribute('data-journey-mode')) return false;
            if(document.querySelector('.path-deck')?.dataset.active!==stage) return false;
            return stage==='home' ? !!document.querySelector('.landing-nav') :
                !!document.querySelector('.st-key-'+stage+'_workspace');
        }''',arg=stage,timeout=12000)
        assert not page.locator('html').get_attribute('class') or 'journey-fade-' not in page.locator('html').get_attribute('class')

    def go(page,stage):
        previous=page.locator('.path-deck').get_attribute('data-active')
        page.get_by_role('button',name=names[stage],exact=True).click()
        idle(page,stage)
        if previous=='home': page.wait_for_timeout(750)

    def capture(page,name):
        if args.screenshots:
            args.screenshots.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=str(args.screenshots/(name+'.png')))

    def open_page(browser,**options):
        page=browser.new_page(**options)
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.add_init_script(PROBE)
        page.goto(url)
        page.locator('.path-deck').wait_for(timeout=25000)
        return page

    with tempfile.TemporaryFile(mode='w+t') as log:
        command=[sys.executable,'-m','streamlit','run','streamlit_app.py','--server.headless','true','--server.port',str(args.port),'--server.address','127.0.0.1','--server.enableStaticServing','false']
        if args.base_path: command.extend(['--server.baseUrlPath',args.base_path.strip('/')])
        server=subprocess.Popen(command,cwd=project,stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                try: urllib.request.urlopen(url+'/_stcore/health',timeout=.5);break
                except Exception: time.sleep(.1)
            else: raise RuntimeError('Test server did not start')
            with sync_playwright() as p:
                browser=p.chromium.launch(**launch)
                page=open_page(browser,viewport={'width':1440,'height':1050})
                go(page,'about')
                assert page.evaluate('journeyTransitions.length')==0,'Forward flip must remain unchanged'
                before=page.evaluate('journeyTransitions.length')
                page.get_by_role('button',name='Explore my research fit →',exact=True).click()
                idle(page,'fit')
                assert page.evaluate('journeyTransitions.length')==before+1,'Continue must share the page transition'
                paths=[]
                for source,target in [('fit','scholarship'),('scholarship','about'),('about','scholarship'),('scholarship','fit'),('fit','about'),('about','fit')]:
                    go(page,target);paths.append(source+' → '+target)
                for stage in ('fit','scholarship','about'):
                    if page.locator('.path-deck').get_attribute('data-active')!=stage:go(page,stage)
                    go(page,'home')
                    expect(page.get_by_role('button',name=names[stage],exact=True)).to_be_focused()
                    assert page.locator('[data-testid="stAppViewContainer"]').evaluate('e=>getComputedStyle(e).backgroundImage.includes("data:image/webp;base64,")')
                    if stage!='about':go(page,'about')
                native=page.evaluate('journeyTransitions')
                assert all(record.get('finished') and not record.get('skipped') for record in native),native
                groups={group for record in native for group in record.get('groups',[])}
                for name in ('journey-about','journey-fit','journey-scholarship','journey-page'):
                    assert any('('+name+')' in group for group in groups),name
                capture(page,'native_return_end')

                # Hold the emitted route briefly to mimic a slower backend.
                go(page,'fit')
                page.evaluate('''()=>{const s=document.querySelector('#journey-deck-root')._journey, emit=s.emit;s.emit=(...args)=>setTimeout(()=>emit(...args),320);}''')
                go(page,'scholarship')
                slow=page.evaluate('journeyTransitions.at(-1)')
                assert slow['readyMs']>=320 and slow.get('finished') and not slow.get('skipped'),slow

                # Requests arriving during a transition retain the final destination.
                page.evaluate('''()=>{const s=document.querySelector('#journey-deck-root')._journey;s.navigate('about');s.navigate('fit');}''')
                idle(page,'fit')
                expect(page.get_by_role('combobox',name='Your qualification and research background',exact=True)).to_be_visible()
                page.get_by_role('button',name='Back to all cards',exact=True).focus()
                page.keyboard.press('Escape')
                idle(page,'home')
                expect(page.get_by_role('button',name=names['fit'],exact=True)).to_be_focused()

                mobile=open_page(browser,viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
                go(mobile,'fit');go(mobile,'scholarship');go(mobile,'about');go(mobile,'home')
                assert not mobile.evaluate('document.documentElement.scrollWidth>innerWidth')
                assert all(record.get('finished') and not record.get('skipped') for record in mobile.evaluate('journeyTransitions'))
                capture(mobile,'mobile_return_end')

                fallback=browser.new_page(viewport={'width':1440,'height':1050})
                fallback.on('pageerror',lambda error:errors.append(str(error)))
                fallback.add_init_script('document.startViewTransition=undefined;')
                fallback.goto(url);fallback.locator('.path-deck').wait_for(timeout=25000)
                go(fallback,'about');go(fallback,'fit');go(fallback,'scholarship');go(fallback,'home')
                capture(fallback,'fallback_return_end')

                reduced=open_page(browser,viewport={'width':390,'height':844},reduced_motion='reduce')
                go(reduced,'about');go(reduced,'fit');go(reduced,'scholarship');go(reduced,'home')
                assert reduced.evaluate('journeyTransitions.length')==0
                assert not errors,errors
                browser.close()
                print(json.dumps({'native_direct_paths':paths,'home_from_all_cards':True,'named_card_and_page_snapshots':True,'profile_continue_transition':True,'delayed_backend_ready_ms':round(slow['readyMs']),'rapid_final_destination':True,'escape_focus':True,'mobile':True,'no_api_fallback':True,'reduced_motion':True,'browser_errors':errors}))
        finally:
            server.terminate()
            try:server.wait(timeout=5)
            except subprocess.TimeoutExpired:server.kill()

if __name__=='__main__':main()
