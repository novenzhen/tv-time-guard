# -*- coding: utf-8 -*-
"""自检：逐个调用四年级生成函数，检查返回格式、选项数量与去重后的可用题量，并打印样例。"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_math_g4 as m  # noqa: E402
from gen_core import Bank  # noqa: E402

random.seed(7)
skip = set(sys.argv[1:])
total = 0
for name in dir(m):
    f = getattr(m, name)
    if not callable(f) or name.startswith("_") or name in ("ds", "wr", "num_opts", "C", "R", "S", "big_num", "dec_name", "moved_zero_readings", "permutations", "read_num", "make") or name in skip:
        continue
    ok = none = fail = 0
    bank = Bank()
    sample = None
    err = ""
    for i in range(400):
        try:
            item = f()
        except Exception as e:
            fail += 1
            err = repr(e)
            continue
        if item is None:
            none += 1
            continue
        if not isinstance(item, tuple) or len(item) != 5:
            err = "shape %r" % (item,)
            fail += 1
            continue
        if bank.add("math", 4, item[3], item[0], item[1], item[2], item[4]):
            ok += 1
            sample = sample or item
    total += ok
    print("%-18s ok=%3d none=%3d fail=%3d %s" % (name, ok, none, fail, err))
    if sample and "-q" not in sys.argv:
        print("    ", sample[0], "|", sample[1], "|", sample[2])
print("TOTAL", total)
