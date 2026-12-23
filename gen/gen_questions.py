# -*- coding: utf-8 -*-
"""生成题库：每个年级、每个科目各 500 题。运行：python gen/gen_questions.py"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_core import Bank, TARGET, SUBJECTS  # noqa: E402
import gen_math  # noqa: E402
import gen_english  # noqa: E402
import gen_chinese  # noqa: E402
import gen_science  # noqa: E402
import gen_math_plus  # noqa: E402
import gen_english_plus  # noqa: E402
from gen_english import w as parse_words  # noqa: E402

random.seed(20261221)


def fill_math(bank):
    gens = {4: gen_math.g4(), 5: gen_math.g5(), 6: gen_math.g6()}
    plus = {4: gen_math_plus.g4(), 5: gen_math_plus.g5(), 6: gen_math_plus.g6()}
    for grade in (4, 5, 6):
        for level in (1, 2, 3):
            # 中级、高级题目里，有区分度的多步推理题占一半左右
            pool = gens[grade] + plus[grade] * (3 if level > 1 else 1)
            n = 0
            tries = 0
            bucket = bank.d["math"][str(grade)][str(level)]
            while len(bucket) < TARGET[level] and tries < 60000:
                tries += 1
                g = random.choice(pool)
                try:
                    item = g()
                except Exception:
                    continue
                if not item or item[3] != level:
                    continue
                if bank.add("math", grade, level, item[0], item[1], item[2], item[4]):
                    n += 1
            print("math", grade, level, len(bucket))


def _level(g):
    try:
        item = g()
    except Exception:
        return 0
    return item[3] if item else 0


if __name__ == "__main__":
    bank = Bank()
    fill_math(bank)
    for subject, mod, data_key in (("english", gen_english, "DATA"), ("chinese", gen_chinese, "G"), ("science", gen_science, "G")):
        for grade in (4, 5, 6):
            data = mod.DATA[grade] if data_key == "DATA" else getattr(mod, "G%d" % grade)
            if subject == "english":
                # 补充词汇、例句、动词，并加入难度更高的题型
                extra = gen_english_plus.EXTRA[grade]
                data["words"] = data["words"] + parse_words(extra["words"])
                data["sentences"] = data["sentences"] + [tuple(x) for x in extra["sentences"]]
                data["verbs"] = data["verbs"] + [tuple(x) for x in extra["verbs"]]
            gens = mod.make(data)
            if subject == "english":
                extra_gens = gen_english_plus.make(data)
                for lv in ("2", "3"):
                    gens[lv] = gens[lv] + extra_gens[lv] * 2
            for level in (1, 2, 3):
                bucket = bank.d[subject][str(grade)][str(level)]
                tries = 0
                while len(bucket) < TARGET[level] and tries < 300000:
                    tries += 1
                    item = None
                    try:
                        item = random.choice(gens[str(level)])()
                    except Exception:
                        continue
                    if not item or item[3] != level:
                        continue
                    bank.add(subject, grade, level, item[0], item[1], item[2], item[4])
                print(subject, grade, level, len(bucket))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "questions.json")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"version": 1, "bank": bank.d}, ensure_ascii=False, indent=0))
    print("total", sum(len(v) for s in bank.d.values() for g in s.values() for v in g.values()))
