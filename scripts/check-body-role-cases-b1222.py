"""B1222: compare positions with the explicitly named body, not outcome labels."""
import json

NAMES = '乾兌離震巽坎艮坤'
SIGNS = dict(zip(NAMES, ('111', '110', '101', '100', '011', '010', '001', '000')))
ELEMENT = dict(zip(NAMES, '金金火木木水土土'))
ORDER = '木火土金水'
# name, top, bottom, changed line, stated body, changed moving side
EXAMPLES = [('观梅','兌','離',1,'兌','艮'), ('牡丹','乾','巽',5,'巽','離'),
            ('牛','坤','坎',3,'坤','巽'), ('鸡','巽','乾',4,'乾','乾'),
            ('田宅','坎','巽',5,'巽','坤'), ('王宅','震','離',3,'震','震')]


def relation(body, other):
    offset = (ORDER.index(ELEMENT[other]) - ORDER.index(ELEMENT[body])) % 5
    return ('比和','体生','体克','克体','生体')[offset]


def inspect(name, top, bottom, line, body, after):
    before = SIGNS[bottom] + SIGNS[top]
    changed = ''.join(str(1 - int(x)) if k == line else x for k, x in enumerate(before, 1))
    label = {v:k for k,v in SIGNS.items()}
    assert (top if line <= 3 else bottom) == body
    assert label[changed[:3] if line <= 3 else changed[3:]] == after
    others = (bottom if line <= 3 else top, label[before[2:5]], label[before[1:4]], after)
    return {position: (t, relation(body, t))
            for position,t in zip(('本用','互上','互下','变动侧'), others)}


def verify():
    result = {args[0]: inspect(*args) for args in EXAMPLES}
    assert not any(r['本用'][1] == '比和' for r in result.values())
    assert {n for n,r in result.items() if r['变动侧'][1] == '比和'} == {'鸡','王宅'}
    assert {n for n,r in result.items() if any(t[1] == '生体' for t in r.values())} == {'观梅','田宅'}
    assert relation('巽', '震') == '比和'
    assert relation('兌', '離') == '克体' and relation('離', '兌') == '体克'
    return result


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False))
