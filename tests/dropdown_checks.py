"""Real-browser checks for long native answer labels.

Called by browser_checks.py; uses the actual Streamlit controls and layout.
"""
import re

LONG_ANSWER="Honours I, research master's, or comparable outstanding preparation"
QUESTION='How clear is your research qualification pathway?'
UNKNOWN='Choose an option / not sure yet'


def check_dropdowns(page, capture, mode='pointer'):
    from playwright.sync_api import expect
    page.wait_for_timeout(800)
    field=page.get_by_role('combobox',name=QUESTION,exact=True)
    field.scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    field.locator('..').get_by_role('button',name='Open',exact=True).click()
    choice=page.get_by_role('option',name=LONG_ANSWER,exact=True)
    choice.wait_for()
    label=choice.locator('[data-item-hl]')
    expect(page.get_by_role('listbox')).to_have_class(re.compile('compass-answer-options'))
    assert page.get_by_role('listbox').evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(255, 253, 248)'
    if mode=='pointer':
        assert label.evaluate('e=>e.scrollWidth>e.clientWidth+20'),'Test needs an overflowing label'
        choice.hover()
        page.wait_for_function('''() => {
            const e=document.querySelector('.compass-answer-options [role="option"]:last-child [data-item-hl]');
            return e && e.scrollLeft>=e.scrollWidth-e.clientWidth-2;
        }''',timeout=12000)
        capture(page,'dropdown_hover_reveals_end')
        page.mouse.move(1,1)
        expect(label).to_have_js_property('scrollLeft',0)
        short=page.get_by_role('option',name=UNKNOWN,exact=True).locator('[data-item-hl]')
        short.hover()
        page.wait_for_timeout(900)
        assert short.evaluate('e=>e.scrollLeft')==0
    else:
        assert_wrapped(page)
        before=label.evaluate('e=>e.scrollLeft')
        choice.hover()
        page.wait_for_timeout(900)
        assert label.evaluate('e=>e.scrollLeft')==before==0
        capture(page,'dropdown_'+mode+'_full_text')
    choice.click()
    expect(field).to_have_value(LONG_ANSWER)
    expect(page.locator('.centre-score')).not_to_have_text('Start here',timeout=15000)
    if mode=='pointer':
        field.hover()
        page.wait_for_function('''() => {
            const e=document.querySelector('[data-testid="stSelectbox"] input');
            return e && e.scrollLeft>20;
        }''')
        page.mouse.move(1,1)
        expect(field).to_have_js_property('scrollLeft',0)
        # Tab away/back uses ordinary keyboard focus; no value is rewritten.
        field.press('Tab')
        page.keyboard.press('Shift+Tab')
        expect(field).to_be_focused()
        preview=page.locator('.compass-full-answer')
        expect(preview).to_be_visible()
        expect(preview).to_have_text(LONG_ANSWER)
        assert 'compass-full-answer' in field.get_attribute('aria-describedby').split()
        box=preview.bounding_box()
        viewport=page.viewport_size
        assert box['x']>=0 and box['x']+box['width']<=viewport['width']
        assert box['y']>=0 and box['y']+box['height']<=viewport['height']
        capture(page,'dropdown_selected_keyboard_preview')
        field.press('ArrowDown')
        expect(page.get_by_role('listbox')).to_have_class(re.compile('compass-keyboard-options'))
        assert_wrapped(page)
        capture(page,'dropdown_keyboard_full_text')
        field.press('Escape')
        expect(preview).to_be_hidden()
    # Restore the original unanswered state for the remaining app checks.
    field.locator('..').get_by_role('button',name='Open',exact=True).click()
    page.get_by_role('option',name=UNKNOWN,exact=True).click()
    expect(field).to_have_value(UNKNOWN)
    assert page.locator('.compass-full-answer').count()==1,'Duplicate enhancement after rerun'


def assert_wrapped(page):
    options=page.get_by_role('option')
    for i in range(options.count()):
        geometry=options.nth(i).evaluate('''e => {
            const label=e.querySelector('[data-item-hl]');
            return {row:e.clientHeight,height:label.clientHeight,scroll:label.scrollHeight,
                width:label.clientWidth,fullWidth:label.scrollWidth,wrap:getComputedStyle(label).whiteSpace};
        }''')
        assert geometry['wrap']=='normal',geometry
        assert geometry['height']>=geometry['scroll']-1,geometry
        assert geometry['row']>=geometry['height'],geometry
        assert geometry['width']>=geometry['fullWidth']-1,geometry
    last=page.get_by_role('option',name=LONG_ANSWER,exact=True).locator('[data-item-hl]')
    assert last.evaluate('e=>e.clientHeight>parseFloat(getComputedStyle(e).lineHeight)*1.5')
