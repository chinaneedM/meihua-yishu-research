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
html = ROOT / 'dist/meihua-research-r0.5.html'
counts = {'methods': 0, 'renderedHexagrams': 0, 'candidateChecks': 0,
          'invalidChecks': 0, 'viewportChecks': 0, 'staleChecks': 0, 'calendarChecks': 0, 'strengthChecks': 0}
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
        page.locator('#form button[type=submit]').click()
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
    page.locator('#form button[type=submit]').click()
    assert page.locator('#results article').count() == 0
    counts['invalidChecks'] += 1
    setup('object_count',[9007199254740991,1],'raw')
    page.locator('#form button[type=submit]').click()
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
    def calendar(date, clock, year, day='midnight', leap='unresolved', strength=False, mutual='ordinary', role='standard', residue='six'):
        page.locator('#calDate').fill(date)
        page.locator('#calTime').fill(clock)
        for k,v in [('calOffset','480'),('calYear',year),('calDay',day),('calLeap',leap),('calResidue',residue),('calMutual',mutual),('calRole',role)]:
            select(k,v)
        page.locator('#calStrength').set_checked(strength)
        page.locator('#calendarForm button[type=submit]').click()
        output=json.loads(page.locator('#json').text_content())
        assert page.locator('#calendarTrace').count() == 1
        assert page.locator('#results article').count() == (1 if output['casting'] is None else 1+len(output['casting']['candidates'])) + int(strength)
        counts['calendarChecks'] += 1
        return output
    o=calendar('2025-02-03','22:10','lichun')
    assert o['casting'] is None and len(o['calendar']['yearOptions']) == 2
    o=calendar('2025-02-03','22:10','lunar_new_year')
    assert o['casting'] is not None and len(o['calendar']['minuteReferences']['jieOptions']) == 2
    o=calendar('2025-07-25','12:00','lunar_new_year')
    assert o['casting'] is None and 'LEAP_MONTH_POLICY_UNRESOLVED' in o['calendar']['unresolved']
    o=calendar('2025-07-25','12:00','lunar_new_year',leap='following')
    assert o['calendar']['input'] == [6,7,1,7]
    o=calendar('2025-01-28','23:00','lunar_new_year',day='late_zi')
    assert o['calendar']['input'] == [6,1,1,1]
    assert '2025-01-29' in page.locator('#calendarTrace').inner_text()
    assert o['dayReferences']['actual']['ganzhi'] == '丁酉'
    assert o['dayReferences']['effectiveForCasting']['ganzhi'] == '戊戌'
    assert '丁酉' in page.locator('#calendarTrace').inner_text() and '戊戌' in page.locator('#calendarTrace').inner_text()
    o=calendar('2025-01-28','23:00','lunar_new_year',day='midnight')
    assert o['dayReferences']['actual']['ganzhi'] == o['dayReferences']['effectiveForCasting']['ganzhi'] == '丁酉'
    o=calendar('2027-02-06','12:00','lunar_new_year')
    assert o['calendar']['input'] == [8,1,1,7]
    o=calendar('2027-02-04','09:46','lichun')
    assert o['casting'] is None and len(o['calendar']['yearOptions']) == 2
    o=calendar('2026-12-31','23:00','lunar_new_year',day='late_zi')
    assert o['calendar']['effectiveDate'] == '2027-01-01'
    assert o['calendar']['input'] == [7,11,24,1]
    assert page.locator('#calDate').get_attribute('max') == '2027-12-31'
    assert not page.locator('#calStrength').is_checked()
    assert 'strengthReference' not in o
    def verify_strength(output):
        ref=output['strengthReference']
        cols=ref['columns']
        assert page.locator('#strengthMatrix thead th[data-column-id]').count() == len(cols)
        assert page.locator('#strengthMatrix tbody tr').count() == 8
        for col in cols:
            for state in col['states']:
                cell=page.locator('#strengthMatrix tbody tr[data-trigram="'+state['trigram']+'"] td[data-column-id="'+col['id']+'"]')
                assert cell.inner_text() == state['state']
        for c in ref['chartRows']:
            rs=page.locator('#strengthRoles'+str(c['index'])+' tbody tr')
            assert rs.count() == len(c['rows'])
            for i,row in enumerate(c['rows']):
                assert rs.nth(i).get_attribute('data-role') == row['role']
                assert rs.nth(i).locator('td').all_text_contents() == [s['state'] for s in row['states']]
        assert '未明列不等于平' in page.locator('#strengthTrace').inner_text()
        counts['strengthChecks'] += 1
        return ref
    o=calendar('2027-01-01','12:00','lunar_new_year',strength=True)
    ref=verify_strength(o)
    cols={c['id']:c for c in ref['columns']}
    assert cols['actual_lunar_named_month']['referenceBranch'] == '子'
    assert cols['actual_day_label']['referenceBranch'] == '辰'
    assert [next(s['state'] for s in cols[k]['states'] if s['trigram']=='坎') for k in ('actual_lunar_named_month','actual_day_label')] == ['旺','衰']
    o=calendar('2027-02-04','09:46','lichun',strength=True)
    ref=verify_strength(o)
    assert o['casting'] is None and len(ref['columns']) == 6 and ref['chartRows'] == []
    o=calendar('2025-07-25','12:00','lunar_new_year',leap='following',strength=True)
    ref=verify_strength(o)
    assert o['calendar']['input'][1] == 7 and ref['columns'][0]['referenceBranch'] == '未'
    o=calendar('2026-12-31','23:00','lunar_new_year',day='late_zi',strength=True)
    ref=verify_strength(o)
    assert ref['columns'][0]['date'] == '2026-12-31' and ref['columns'][1]['date'] == '2027-01-01'
    o=calendar('2025-01-29','05:00','lunar_new_year',strength=True,residue='unresolved')
    ref=verify_strength(o)
    assert o['casting']['candidates'][0]['moving'] is None and ref['chartRows'][0]['rows'] == []
    o=calendar('2025-01-29','13:30','lunar_new_year',strength=True,mutual='compare',role='none')
    ref=verify_strength(o)
    assert all(row['role'] not in ('body','use','changed_use','mutual_body','mutual_use') for c in ref['chartRows'] for row in c['rows'])
    page.set_viewport_size({'width':390,'height':850})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    counts['viewportChecks'] += 1
    page.locator('#calStrength').uncheck()
    assert page.locator('#strengthTrace').count() == 0 and page.locator('#json').text_content() == ''
    counts['staleChecks'] += 1
    o=calendar('2027-01-01','12:00','lunar_new_year')
    assert 'strengthReference' not in o and page.locator('#strengthTrace').count() == 0
    counts['strengthChecks'] += 1
    page.locator('#calTime').fill('22:59')
    assert page.locator('#results article').count() == 0 and page.locator('#json').text_content() == ''
    counts['staleChecks'] += 1
    page.set_viewport_size({'width':390,'height':850})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    counts['viewportChecks'] += 1
    assert not errors, errors
    assert not external, external
    print(json.dumps({'browser':browser.version,'mode':'file-navigation' if args.file_navigation else 'set-content',**counts},ensure_ascii=False))
    browser.close()
