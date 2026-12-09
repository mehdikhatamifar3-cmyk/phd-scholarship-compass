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
from dropdown_checks import check_dropdowns

def main():
    from playwright.sync_api import sync_playwright, expect
    parser=argparse.ArgumentParser()
    parser.add_argument('--browser-config',type=Path)
    parser.add_argument('--screenshots',type=Path)
    parser.add_argument('--port',type=int,default=8515)
    parser.add_argument('--base-path',default='')
    args=parser.parse_args()
    project=Path(__file__).resolve().parents[1]
    config=json.loads(args.browser_config.read_text()) if args.browser_config else {}
    browser_options={'headless':True}
    if config:
        browser_options.update(executable_path=config['executablePath'],args=config.get('args',[]))
    url=f'http://127.0.0.1:{args.port}'+('/'+args.base_path.strip('/') if args.base_path else '')
    if args.screenshots:
        args.screenshots.mkdir(parents=True,exist_ok=True)
    def capture(page,name):
        if args.screenshots:
            page.screenshot(path=str(args.screenshots/(name+'.png')))
    def dial_geometry(page,side):
        panel=page.locator('.st-key-fit_workspace' if side=='right' else '.st-key-scholarship_workspace').bounding_box()
        dial=page.locator('.score-dial').bounding_box()
        edge=panel['x']+panel['width'] if side=='right' else panel['x']
        centre=dial['x']+dial['width']/2
        assert dial['width']>=440,dial
        assert abs(centre-edge)<3,{'dial_centre':centre,'panel_edge':edge}
        return {'diameter':round(dial['width']),'centre_offset_from_card_edge':round(centre-edge,2)}
    def no_overflow(page):
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
        assert not page.locator('[data-testid="stAppViewContainer"]').evaluate('e=>e.scrollWidth > e.clientWidth')
    def readable_cards(page):
        cards=page.locator('.path-card[data-state="closed"] .card-front')
        for i in range(cards.count()):
            card=cards.nth(i)
            assert card.evaluate('e=>e.scrollHeight<=e.clientHeight+2'),'Clipped card text'
            assert card.locator('.card-description').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=18
            assert card.locator('.card-bottom small').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=16
    def type_sizes(page):
        selectors={'heading':'.path-card[data-state="active"] .card-back h2','body':'.path-card[data-state="active"] .card-back p','label':'[data-testid="stSelectbox"] [data-testid="stWidgetLabel"] p','field':'[data-testid="stSelectbox"] input','helper':'[data-testid="stCaptionContainer"] p','ring_label':'.area-title','ring_note':'.ring-note','ring_progress':'.centre-progress'}
        sizes={name:round(page.locator(selector).first.evaluate('e=>parseFloat(getComputedStyle(e).fontSize)'),2) for name,selector in selectors.items()}
        assert sizes['body']>=18 and sizes['label']>=18 and sizes['field']>=18,sizes
        assert all(sizes[name]>=16 for name in ('helper','ring_label','ring_note','ring_progress')),sizes
        assert sizes['heading']>=sizes['body']*1.5,sizes
        return sizes
    def readout_fits(page):
        dial=page.locator('.score-dial').bounding_box()
        readout=page.locator('.dial-readout').bounding_box()
        assert readout['height']<=dial['width']*214/480+3,{'dial':dial,'readout':readout}
    def fit_composition(page):
        overview=page.locator('.st-key-fit_overview')
        assert page.locator('.st-key-fit_ring_dock .ring-nav').count()==0
        assert overview.locator('.area-button').count()==8
        assert overview.locator('.score-dial,.dial-readout').count()==0
        assert page.locator('.score-dial').count()==1
        panel=page.locator('.st-key-fit_workspace').bounding_box()
        form=page.locator('.st-key-fit_questions').bounding_box()
        dial=page.locator('.st-key-fit_ring_dock').bounding_box()
        box=overview.bounding_box()
        assert box['width']>=panel['width']-65,{'panel':panel,'overview':box}
        assert box['y']>=max(form['y']+form['height'],dial['y']+dial['height'])-2
        if page.viewport_size['width']>=1100:
            assert box['y']-(form['y']+form['height'])<150,{'form':form,'overview':box}
            buttons=overview.locator('.area-button')
            assert abs(buttons.nth(0).bounding_box()['y']-buttons.nth(3).bounding_box()['y'])<2
            assert buttons.nth(4).bounding_box()['y']>buttons.nth(0).bounding_box()['y']
        return round(box['y']-(form['y']+form['height']),1)
    def campus_background(page):
        page.locator('.landing-nav').wait_for(timeout=20000)
        page.wait_for_function('''() => getComputedStyle(document.querySelector('[data-testid="stAppViewContainer"]')).backgroundImage.includes('data:image/webp;base64,')''',timeout=20000)
        dimensions=page.locator('[data-testid="stAppViewContainer"]').evaluate('''async e=>{
            const css=getComputedStyle(e).backgroundImage;
            const match=css.match(/url\\("?(data:image\\/webp;base64,[^"\\)]+)/);
            if(!match) throw new Error('Campus background missing');
            const image=new Image();image.src=match[1];await image.decode();
            return [image.naturalWidth,image.naturalHeight];
        }''')
        assert dimensions==[1360,766],dimensions
    def choose_option(page,name,option):
        page.wait_for_timeout(800)  # Complete the 700 ms card/layout transition.
        field=page.get_by_role('combobox',name=name,exact=True)
        field.scroll_into_view_if_needed()
        page.wait_for_timeout(150)
        field.locator('..').get_by_role('button',name='Open',exact=True).click()
        choice=page.get_by_role('option',name=option,exact=True)
        assert choice.evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=18
        choice.click()
    def profile_check(page):
        panel=page.locator('.st-key-about_workspace')
        panel.wait_for(timeout=20000)
        assert page.locator('.score-dial').count()==0
        assert page.get_by_role('combobox').count()==0
        expect(panel.get_by_role('link',name='View my research & publications ↗',exact=True)).to_have_attribute('href','https://portfolio.jcu.edu.au/researchers/mehdi.khatamifar2')
        expect(panel.get_by_role('link',name='Email me ↗',exact=True)).to_have_attribute('href','mailto:mehdi.khatamifar2@jcu.edu.au')
        image=panel.locator('img')
        expect(image).to_be_visible()
        image.evaluate('e=>e.decode()')
        assert image.evaluate('e=>e.naturalWidth>0')
        assert image.get_attribute('src').startswith('data:image/jpeg;base64,')
        assert image.evaluate('e=>e.naturalWidth')==320
        primary=panel.get_by_role('link',name='View my research & publications ↗',exact=True)
        secondary=panel.get_by_role('link',name='Email me ↗',exact=True)
        page.mouse.move(1,1)
        page.wait_for_timeout(250)
        assert primary.evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(245, 84, 46)',primary.evaluate('e=>e.outerHTML')
        assert secondary.evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(0, 103, 173)'
        no_overflow(page)
    def parked_cards_fit(page):
        cards=page.locator('.path-card[data-state="parked"] .card-front')
        assert cards.count()==2
        for i in range(cards.count()):
            assert cards.nth(i).evaluate('e=>e.scrollHeight<=e.clientHeight+2'),'Clipped parked card text'
    def ticket_edges(page,stage):
        panel=page.locator('.st-key-'+stage+'_workspace').bounding_box()
        header=page.locator('.path-card[data-stage="'+stage+'"] .page-header-seam')
        action=page.locator('.st-key-'+stage+'_workspace .page-perforation')
        for seam in (header,action):
            box=seam.bounding_box()
            assert abs(box['x']-panel['x'])<3 and abs(box['width']-panel['width'])<3,{'stage':stage,'panel':panel,'seam':box}
            assert seam.evaluate('e=>getComputedStyle(e).borderTopStyle')=='dotted'
            assert seam.evaluate('e=>getComputedStyle(e,"::before").backgroundColor')=='rgb(23, 25, 27)'
            assert seam.evaluate('e=>getComputedStyle(e,"::before").width')=='18px'
            assert seam.get_attribute('aria-hidden')=='true'
    with tempfile.TemporaryFile(mode='w+t') as log:
        # Reproduce a host whose static route is off and primary theme is red.
        command=[sys.executable,'-m','streamlit','run','streamlit_app.py','--server.headless','true','--server.port',str(args.port),'--server.address','127.0.0.1','--server.enableStaticServing','false','--theme.primaryColor','#BC344C']
        if args.base_path:
            command.extend(['--server.baseUrlPath',args.base_path.strip('/')])
        server=subprocess.Popen(command,cwd=project,stdout=log,stderr=subprocess.STDOUT)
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
                assert page.locator('.path-card').count()==3
                assert page.locator('.st-key-fit_workspace').count()==0
                closed_width=page.locator('[data-stage="fit"]').bounding_box()['width']
                assert closed_width>=380,closed_width
                assert page.locator('.hero,.nav-note,.deck-hint,.st-key-progress_tools,.footer').count()==0
                landing_cards=page.locator('.path-card')
                for i in range(landing_cards.count()):
                    box=landing_cards.nth(i).bounding_box()
                    assert box['y']<180 and box['y']+box['height']<1050,box
                landing_height=page.locator('[data-stage="fit"]').bounding_box()['height']
                readable_cards(page)
                page.locator('.card-portrait').evaluate('e=>e.decode()')
                assert page.locator('.card-portrait').evaluate('e=>e.naturalWidth>0')
                assert page.locator('.card-portrait').get_attribute('src').startswith('data:image/jpeg;base64,')
                assert page.locator('.cfd-symbol [data-icon="cfd-flow"]').count()==1
                campus_background(page)
                capture(page,'desktop_landing_final')
                page.get_by_role('button',name='Meet Dr Khatamifar',exact=True).click()
                profile_check(page)
                page.wait_for_timeout(800)
                parked_cards_fit(page)
                ticket_edges(page,'about')
                capture(page,'desktop_about_final')
                page.get_by_role('button',name='Explore my research fit →',exact=True).click()
                page.locator('.st-key-fit_workspace').wait_for(timeout=20000)
                page.wait_for_timeout(800)  # Let the 700 ms card transition settle.
                open_width=page.locator('[data-stage="fit"]').bounding_box()['width']
                parked_width=page.locator('[data-stage="scholarship"]').bounding_box()['width']
                assert open_width>closed_width and parked_width<closed_width
                parked_cards_fit(page)
                page.locator('.score-dial').wait_for()
                assert page.locator('[data-testid="stAppViewContainer"]').evaluate('e=>getComputedStyle(e).backgroundImage')=='none'
                fit_form_gap=fit_composition(page)
                fit_geometry=dial_geometry(page,'right')
                assert page.locator('.ring-sector[data-answered="false"]').count()==8
                capture(page,'desktop_fit_grey')
                no_overflow(page)
                desktop_type=type_sizes(page)
                ticket_edges(page,'fit')
                assert page.locator('.target-strip').count()==0
                next_button=page.get_by_role('button',name='Next →',exact=True)
                page.mouse.move(1,1)
                page.wait_for_timeout(250)
                assert next_button.evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(245, 84, 46)'
                assert next_button.locator('p').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=18
                assert page.locator('[data-testid="stRadioOption"][data-selected="true"]>div>div:first-child').evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(245, 84, 46)'
                readout_fits(page)
                choose_option(page,'Your qualification and research background',"Research master's")
                expect(page.locator('.centre-score')).to_have_text('1 / 8',timeout=15000)
                expect(page.locator('g[data-area="degree"]')).to_have_attribute('data-colour','rgb(204,59,26)')
                page.get_by_role('button',name='Meet Dr Khatamifar',exact=True).click()
                profile_check(page)
                page.get_by_role('button',name='Open PhD with me',exact=True).click()
                expect(page.locator('.centre-score')).to_have_text('1 / 8',timeout=15000)
                # This segment lies over the dark canvas, outside the white panel.
                page.locator('g[data-area="cfd"] .sector-number').click()
                expect(page.get_by_role('combobox',name='Your experience with CFD')).to_be_visible()
                page.locator('button.area-button[data-area="degree"]').click()
                expect(page.get_by_role('combobox',name='Your qualification and research background')).to_be_visible()
                page.locator('.st-key-fit_overview button[data-area="papers"]').click()
                expect(page.get_by_role('spinbutton',name='Number of published journal papers',exact=True)).to_be_visible()
                page.locator('.st-key-fit_overview button[data-area="degree"]').click()
                expect(page.get_by_role('combobox',name='Your qualification and research background')).to_have_value("Research master's")
                page.get_by_role('button',name='Open scholarship preparation',exact=True).click()
                page.locator('.st-key-scholarship_workspace').wait_for(timeout=20000)
                check_dropdowns(page,capture)
                choose_option(page,'Which recent academic performance band fits your record?','75–84% — assessed or suitable percentage scale')
                expect(page.locator('.centre-score')).not_to_have_text('Start here',timeout=15000)
                score=page.locator('.centre-score').text_content()
                assert page.locator('[data-testid="stProgressBarTrack"]>div').evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(245, 84, 46)'
                page.wait_for_timeout(800)
                scholarship_geometry=dial_geometry(page,'left')
                ticket_edges(page,'scholarship')
                no_overflow(page)
                capture(page,'desktop_scholarship_orange')
                page.locator('g[data-area="team"] .sector-number').click()
                expect(page.get_by_role('heading',name='Advisory team and environment',exact=True)).to_be_visible()
                page.locator('button.area-button[data-area="academic"]').click()
                page.get_by_role('button',name='Open PhD with me',exact=True).click()
                page.locator('.st-key-fit_workspace').wait_for(timeout=20000)
                field=page.get_by_role('combobox',name='Your qualification and research background')
                expect(field).to_have_value("Research master's")
                page.wait_for_timeout(800)
                capture(page,'desktop_fit_final')
                page.get_by_role('button',name='Back to all cards',exact=True).click()
                expect(page.locator('.path-deck')).to_have_attribute('data-active','home')
                campus_background(page)
                page.get_by_role('button',name='Open scholarship preparation',exact=True).focus()
                page.keyboard.press('Enter')
                page.locator('.st-key-scholarship_workspace').wait_for(timeout=20000)
                page.get_by_role('button',name='Back to all cards',exact=True).focus()
                page.keyboard.press('Escape')
                expect(page.locator('.path-deck')).to_have_attribute('data-active','home')
                mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
                mobile.on('pageerror',lambda e:errors.append(str(e)))
                mobile.goto(url)
                mobile.locator('.path-deck').wait_for(timeout=25000)
                campus_background(mobile)
                readable_cards(mobile)
                capture(mobile,'mobile_landing_final')
                mobile.get_by_role('button',name='Meet Dr Khatamifar',exact=True).click()
                profile_check(mobile)
                mobile.wait_for_timeout(800)
                parked_cards_fit(mobile)
                ticket_edges(mobile,'about')
                capture(mobile,'mobile_about_final')
                mobile.get_by_role('button',name='Open scholarship preparation',exact=True).click()
                mobile.locator('.st-key-scholarship_workspace').wait_for(timeout=20000)
                mobile.wait_for_timeout(800)
                ticket_edges(mobile,'scholarship')
                check_dropdowns(mobile,capture,mode='touch')
                capture(mobile,'mobile_scholarship_final')
                no_overflow(mobile)
                mobile_dial=mobile.locator('.score-dial').bounding_box()
                assert mobile_dial['x']>=0 and mobile_dial['x']+mobile_dial['width']<=390
                readout_fits(mobile)
                mobile.get_by_role('button',name='Open PhD with me',exact=True).click()
                mobile.locator('.st-key-fit_workspace').wait_for(timeout=20000)
                mobile.wait_for_timeout(800)
                ticket_edges(mobile,'fit')
                no_overflow(mobile)
                mobile_type=type_sizes(mobile)
                fit_composition(mobile)
                capture(mobile,'mobile_fit_final')
                tablet=browser.new_page(viewport={'width':900,'height':1100})
                tablet.goto(url)
                tablet.get_by_role('button',name='Open scholarship preparation',exact=True).click()
                tablet.locator('.score-dial').wait_for(timeout=20000)
                tablet.wait_for_timeout(800)
                ticket_edges(tablet,'scholarship')
                no_overflow(tablet)
                capture(tablet,'tablet_scholarship_final')
                responsive=[]
                for width in (1100,1099,760,500,320):
                    viewport=browser.new_page(viewport={'width':width,'height':1000})
                    viewport.on('pageerror',lambda e:errors.append(str(e)))
                    viewport.goto(url)
                    viewport.locator('.path-deck').wait_for(timeout=25000)
                    readable_cards(viewport)
                    viewport.get_by_role('button',name='Meet Dr Khatamifar',exact=True).click()
                    profile_check(viewport)
                    viewport.get_by_role('button',name='Explore my research fit →',exact=True).click()
                    viewport.locator('.score-dial').wait_for(timeout=20000)
                    viewport.wait_for_timeout(800)
                    parked_cards_fit(viewport)
                    ticket_edges(viewport,'fit')
                    no_overflow(viewport)
                    readout_fits(viewport)
                    viewport.get_by_role('button',name='Open scholarship preparation',exact=True).click()
                    viewport.locator('.st-key-scholarship_workspace .score-dial').wait_for(timeout=20000)
                    viewport.wait_for_timeout(800)
                    no_overflow(viewport)
                    ticket_edges(viewport,'scholarship')
                    readout_fits(viewport)
                    responsive.append(width)
                    viewport.close()
                enlarged=[]
                for width in (1440,320):
                    large=browser.new_page(viewport={'width':width,'height':1050})
                    large.goto(url)
                    large.locator('.path-deck').wait_for(timeout=25000)
                    large.add_style_tag(content='html{font-size:200%!important}')
                    large.wait_for_timeout(800)
                    readable_cards(large)
                    no_overflow(large)
                    large.get_by_role('button',name='Meet Dr Khatamifar',exact=True).click()
                    profile_check(large)
                    large.wait_for_timeout(800)
                    parked_cards_fit(large)
                    ticket_edges(large,'about')
                    for name,workspace in (('Open PhD with me','fit'),('Open scholarship preparation','scholarship')):
                        large.get_by_role('button',name=name,exact=True).click()
                        large.locator('.st-key-'+workspace+'_workspace .score-dial').wait_for(timeout=20000)
                        large.wait_for_timeout(800)
                        parked_cards_fit(large)
                        ticket_edges(large,workspace)
                        no_overflow(large)
                        readout_fits(large)
                    capture(large,f'text_200_percent_{width}')
                    enlarged.append(width)
                    large.close()
                assert mobile.locator('[data-testid="stException"]').count()==0
                assert page.locator('[data-testid="stException"]').count()==0
                reduced=browser.new_page(viewport={'width':1440,'height':1050},reduced_motion='reduce')
                reduced.goto(url)
                reduced.locator('.path-deck').wait_for(timeout=25000)
                duration=reduced.locator('.card-front').first.evaluate('e=>getComputedStyle(e).transitionDuration')
                assert duration=='0s'
                reduced.get_by_role('button',name='Open scholarship preparation',exact=True).click()
                reduced.locator('.st-key-scholarship_workspace').wait_for(timeout=20000)
                check_dropdowns(reduced,capture,mode='reduced_motion')
                assert not errors,errors
                browser.close()
                print(json.dumps({'landing_cards':3,'minimal_landing':True,'desktop_card_width':round(closed_width),'desktop_card_height':round(landing_height),'profile_links_and_embedded_portrait':True,'static_serving_disabled':True,'different_host_theme':True,'deployment_base_path':args.base_path,'button_palette':'orange and blue','fit_summary_chips':False,'cfd_icon':True,'about_has_no_score':True,'active_width':round(open_width),'parked_width':round(parked_width),'fit_dial':fit_geometry,'scholarship_dial':scholarship_geometry,'desktop_type_px':desktop_type,'mobile_type_px':mobile_type,'text_200_percent_widths':enlarged,'live_scholarship_range':score,'answer_retention':True,'keyboard':True,'mobile_overflow':False,'tablet_overflow':False,'extra_viewport_widths':responsive,'reduced_motion':True,'browser_errors':errors}))
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()

if __name__=='__main__':
    main()
