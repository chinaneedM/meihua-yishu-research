"""B1223: infer possible base layouts from stated constraints, retaining graphic doubt."""
from itertools import product

N = '乾兌離震巽坎艮坤'
B = dict(zip(N, ('111','110','101','100','011','010','001','000')))
T = {v:k for k,v in B.items()}


def layout(top, bottom, m):
    b = B[bottom] + B[top]
    c = ''.join(str(1 - int(x)) if i == m else x for i,x in enumerate(b,1))
    return {'base':top + bottom, 'moving':m, 'change':T[c[3:]] + T[c[:3]],
            'mutual':T[b[2:5]] + T[b[1:4]], 'body':top if m <= 3 else bottom,
            'use':bottom if m <= 3 else top}


def surname(extra):
    a = 3 + 12 + 1 + extra
    b = a + 7
    return layout(N[(a-1)%8], N[(b-1)%8], (b-1)%6+1)


def verify():
    all_rows = [layout(*x) for x in product(N,N,range(1,7))]
    changed = [x for x in all_rows if x['change'] == '巽兌']
    body = [x for x in changed if x['body'] == '巽']
    mutual = [x for x in body if set(x['mutual']) == set('艮坤')]
    assert [len(x) for x in (all_rows,changed,body,mutual)] == [384,6,3,1]
    row, = mutual
    assert row == surname(21)
    assert (row['base'],row['moving'],row['use']) == ('巽震',2,'震')
    assert (surname(31)['base'],surname(31)['moving'],surname(31)['change']) == ('艮坎',6,'坤坎')
    assert sum(N.index(t)+1 for t in row['base']+row['mutual']+row['change']) == 31
    return [x['base'] for x in body], row, surname(31)


if __name__ == '__main__':
    print(verify())
