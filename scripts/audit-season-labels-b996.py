"""B996. Keep the example's dates, month classifications and inferred hour apart."""
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
build = runpy.run_path(str(HERE / "audit-stroke-inputs-b992.py"))["build"]


def cast(year, month, day, hour):
    a = year + month + day
    return dict(inputs=[year, month, day, hour], upper_total=a,
                **build(a, a + hour, a + hour))


def check():
    examples = {
        'plum': cast(5, 12, 17, 9),
        'peony': cast(6, 3, 16, 4),
    }
    control = {
        'plum_use_ge_month': cast(5, 2, 17, 9),
        'plum_use_gou_month': cast(5, 5, 17, 9),
        'peony_use_gou_month': cast(6, 5, 16, 4),
        'peony_use_noon': cast(6, 3, 16, 7),
    }
    def signature(x):
        return x['original'], x['move'], x['result']
    assert signature(examples['plum']) == ('革', 1, '咸')
    assert signature(examples['peony']) == ('姤', 5, '鼎')
    assert examples['plum']['nuclear'] == examples['peony']['original']
    assert examples['peony']['nuclear'] == '乾'
    fits = {}
    for key, example in examples.items():
        y, m, d, h = example['inputs']
        assert all(signature(x) != signature(example)
                   for k, x in control.items() if k.startswith(key + '_'))
        fits[key] = [[month, hour] for month in range(1, 13) for hour in range(1, 13)
                     if signature(cast(y, month, d, hour)) == signature(example)]
        assert fits[key] == [[m, h]]
        # Losing the day erases this identification, even for the same hour.
        assert cast(y, m-1, d+1, h)['upper_total'] == example['upper_total']
    return dict(examples=examples, controls=control, fixed_year_day_solutions=fits)


if __name__ == '__main__':
    print(json.dumps(check(), ensure_ascii=False, indent=2))
