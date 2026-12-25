# -*- coding: utf-8 -*-
"""题库生成引擎：去重、选项打乱、按难度配额填充。"""
import json
import random
from fractions import Fraction

SEED = 20261221
SUBJECTS = ("math", "chinese", "english", "science")
# 每个年级、每个科目、每个难度的题目数量。四年级每级 1000 题；五六年级每科共 500 题。
TARGET_BY_GRADE = {
    4: {1: 1000, 2: 1000, 3: 1000},
    5: {1: 170, 2: 165, 3: 165},
    6: {1: 170, 2: 165, 3: 165},
}


def target(grade, level):
    return TARGET_BY_GRADE[grade][level]


# 兼容旧引用：五六年级的配额
TARGET = TARGET_BY_GRADE[5]


class Bank:
    def __init__(self):
        self.d = {s: {str(g): {str(l): [] for l in (1, 2, 3)} for g in (4, 5, 6)} for s in SUBJECTS}
        self.seen = set()
        self.random = random.Random(SEED)

    def add(self, subject, grade, level, q, correct, wrongs, exp=""):
        correct = fmt(correct)
        opts = uniq([fmt(w) for w in wrongs])
        # 旧题型偶尔算出负数干扰项（如 0.72 ÷ 0.9 的选项 -0.2），这类直接丢弃；负数题用全角负号 −
        opts = [o for o in opts if o != correct and not o.startswith("-")]
        if len(opts) < 3:
            base = to_num(correct)
            if base is None:
                return False
            opts = uniq(opts + [fmt(v) for v in near(base) if fmt(v) != correct])
        if len(opts) < 3:
            return False
        opts = [correct] + opts[:3]
        key = (subject, grade, level, q, tuple(sorted(opts)))
        if key in self.seen:
            return False
        self.random.shuffle(opts)
        self.seen.add(key)
        item = {"q": q, "options": opts, "answer": opts.index(correct), "exp": exp}
        self.d[subject][str(grade)][str(level)].append(item)
        return True

    def fill(self, subject, grade, level, generators):
        rnd = self.random
        bucket = self.d[subject][str(grade)][str(level)]
        tries = 0
        while len(bucket) < target(grade, level) and tries < 400 * target(grade, level):
            tries += 1
            try:
                item = rnd.choice(generators)()
            except Exception:
                continue
            if not item:
                continue
            self.add(subject, grade, level, *item)
        return len(bucket)


def uniq(seq):
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


def to_num(s):
    try:
        return float(s)
    except Exception:
        return None


def near(v):
    for d in (1, -1, 2, 10, -2, 5, 100, -10, 3, 20, 0.1, -0.1, 0.5):
        n = v + d
        if n > 0:
            yield n


def fmt(x):
    if isinstance(x, Fraction):
        return "%d/%d" % (x.numerator, x.denominator)
    if isinstance(x, float):
        s = ("%.4f" % x).rstrip("0").rstrip(".")
        return s
    return str(x)


def pct(x):
    """0.375 -> '37.5%'"""
    v = Fraction(x).limit_denominator(1000) * 100
    if v.denominator == 1:
        return "%d%%" % v.numerator
    return "%s%%" % fmt(float(v))


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def to_json(bank):
    return json.dumps({"version": 1, "bank": bank.d}, ensure_ascii=False, indent=1)
