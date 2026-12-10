"""Exercise the built offline page in a real Chromium DOM; no live site requests."""
import argparse
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--file-navigation', action='store_true')
args = parser.parse_args()
html = ROOT / 'dist/meihua-research-r0.4.html'
counts = {'methods': 0, 'renderedHexagrams': 0, 'candidateChecks': 0,
          'invalidChecks': 0, 'viewportChecks': 0, 'staleChecks': 0}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv('MEIHUA_CHROMIUM') or None, headless=True)
    page = browser.new_page(viewport={'width': 1200, 'height': 900})
    errors, external = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda request: external.append(request.url) if request.url.startswith(('http:', 'https:')) else None)
    if args.file_navigation:
        page.goto(html.as_uri())
    else:
        page.set_content(html.read_text(encoding='utf-8'))
    page.wait_for_function('document.querySelector("#method").options.length === 12')
    def select(id_, value):
        page.locator('#' + id_).select_option(value)
    def submit():
        page.locator('button[type=submit]').click()
        return json.loads(page.locator('#json').text_content())
    def setup(method, numbers=None, policy=None, residue='six', mutual='ordinary', role='standard'):
        select('method', method)
        inputs = page.locator('#fields input')
        for i in range(inputs.count()):
            inputs.nth(i).fill(str(numbers[i] if numbers else inputs.nth(i).get_attribute('min')))
        if policy is not None:
            select('methodPolicy', policy)
        elif not page.locator('#methodPolicy').input_value():
            select('methodPolicy', page.locator('#methodPolicy option').nth(1).get_attribute('value'))
        select('residuePolicy', residue)
        select('mutualPolicy', mutual)
        select('rolePolicy', role)
    def verify_dom(output):
        cards = page.locator('#results article')
        assert cards.count() == len(output['candidates'])
        for i, c in enumerate(output['candidates']):
            card = cards.nth(i)
            assert c['mainIdentity']['fullName'] in card.inner_text()
            s = c['structure']
            if s is None:
                assert card.locator('.hex').count() == 0
                assert '动爻未决' in card.inner_text()
                continue
            expected = [s['main'], *(m['hexagram'] for m in s['mutuals']), s['changed']]
            hexes = card.locator('.hex')
            assert hexes.count() == len(expected)
            for j, h in enumerate(expected):
                x = hexes.nth(j)
                assert x.locator('h3').inner_text() == h['identity']['fullName']
                rows = x.locator('.yao')
                assert rows.count() == 6
                for k, bit in enumerate(reversed(h['linesBottomToTop'])):
                    assert rows.nth(k).locator('i').count() == (1 if bit else 2)
                    marked = 'moving' in rows.nth(k).get_attribute('class').split()
                    assert marked == (j in (0, len(expected)-1) and k == 6-s['moving'])
                counts['renderedHexagrams'] += 1
            if s['roles'] is None:
                assert card.locator('.roles').inner_text() == '不分体用'
            else:
                assert s['roles']['relation'] in card.locator('.roles').inner_text()
    methods = page.locator('#method option').evaluate_all('(xs)=>xs.map(x=>x.value).filter(Boolean)')
    assert len(methods) == 11
    for method in methods:
        setup(method)
        verify_dom(submit())
        counts['methods'] += 1
    for method, numbers, moves in [('object_count',[9,3],[6,4]),('single_sound',[9,3],[6,4]),('two_sound_groups',[1,5,10],[4,4]),('chi_cun',[2,3,4],[3,5])]:
        setup(method, numbers, 'compare')
        output = submit()
        assert [c['moving'] for c in output['candidates']] == moves
        verify_dom(output)
        counts['candidateChecks'] += 1
    setup('object_count',[9,3],'compare','unresolved')
    output = submit()
    assert [c['moving'] for c in output['candidates']] == [None,4]
    verify_dom(output)
    counts['candidateChecks'] += 1
    setup('stroke_groups',[8,8],mutual='compare',role='none')
    output = submit()
    assert [x['basis'] for x in output['candidates'][0]['structure']['mutuals']] == ['main','changed']
    verify_dom(output)
    counts['candidateChecks'] += 1
    page.locator('#fields input').first.fill('7')
    assert page.locator('#results article').count() == 0 and page.locator('#json').text_content() == ''
    counts['staleChecks'] += 1
    setup('object_count',[0,3],'raw')
    assert not page.locator('#form').evaluate('(f)=>f.checkValidity()')
    page.locator('button[type=submit]').click()
    assert page.locator('#results article').count() == 0
    counts['invalidChecks'] += 1
    setup('object_count',[9007199254740991,1],'raw')
    page.locator('button[type=submit]').click()
    assert 'SUM_OVERFLOW' in page.locator('#status').inner_text() and page.locator('#results article').count() == 0
    counts['invalidChecks'] += 1
    for width in (390,1200):
        page.set_viewport_size({'width':width,'height':850})
        page.locator('#example').click()
        output = submit()
        assert [c['moving'] for c in output['candidates']] == [6,4]
        verify_dom(output)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        counts['viewportChecks'] += 1
    assert not errors, errors
    assert not external, external
    print(json.dumps({'browser':browser.version,'mode':'file-navigation' if args.file_navigation else 'set-content',**counts},ensure_ascii=False))
    browser.close()
