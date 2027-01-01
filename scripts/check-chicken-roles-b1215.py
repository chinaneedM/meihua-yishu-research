"""Reproduce B1215's single received Xiao Xu example. Bottom line first."""
from collections import Counter

NAMES = ('乾','兌','離','震','巽','坎','艮','坤')
LINES = ('111','110','101','100','011','010','001','000')
ELEMENT = dict(zip(NAMES, '金金火木木水土土'))


def verify():
    total = NAMES.index('巽') + 1 + NAMES.index('乾') + 1 + '子丑寅卯辰巳午未申酉戌亥'.index('卯') + 1
    moving = (total - 1) % 6 + 1
    assert (total, moving) == (10, 4)
    bits = dict(zip(NAMES, LINES))
    name = dict(zip(LINES, NAMES))
    base = bits['乾'] + bits['巽']
    changed = ''.join(str(1 - int(bit)) if i == moving else bit
                      for i, bit in enumerate(base, 1))
    slots = [base[3:], base[:3], base[2:5], base[1:4], changed[3:], changed[:3]]
    trigrams = [name[s] for s in slots]
    assert trigrams == ['巽', '乾', '離', '兌', '乾', '乾']
    assert Counter(ELEMENT[t] for t in trigrams) == {'金': 4, '火': 1, '木': 1}
    # Layout counts do not make the unchanged lower trigram a separate witness.
    assert [i for i,t in enumerate(trigrams) if ELEMENT[t] == '火'] == [2]
    return ' '.join(trigrams)


if __name__ == '__main__':
    print(verify())
