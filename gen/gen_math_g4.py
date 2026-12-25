# -*- coding: utf-8 -*-
"""四年级数学题库：青岛版（六三制）四年级上册七个知识点。
  一 小数的初步认识       二 长方形、正方形的面积（含周长、公顷与平方千米）
  三 万以上数的认识       四 相交与平行        五 三位数乘两位数
  主题活动 一亿有多大     六 条形统计图
初级侧重计算与基本概念；中级、高级侧重思维与逻辑。
每个生成函数返回 (题干, 正确答案, 干扰项, 难度, 解析)。"""
import random
import sys
from itertools import permutations

R = random.randint
C = random.choice
S = random.sample


def ds(x):
    """小数转字符串：1.5 -> '1.5'，4.0 -> '4'。"""
    return ("%.3f" % x).rstrip("0").rstrip(".")


def wr(ans, pool, n=3):
    """文本型干扰项：去掉与答案相同的项后取 n 个；候选不足时返回 None（调用方放弃本题）。"""
    pool = [p for p in dict.fromkeys(pool) if p != ans]
    return S(pool, n) if len(pool) >= n else None


# ==================== 整数读法 ====================

_DG = "零一二三四五六七八九"
_U = ["", "十", "百", "千"]


def _grp(g, top):
    out, zero = "", False
    for i, ch in enumerate(g):
        d = int(ch)
        if d == 0:
            if out:
                zero = True
            continue
        if zero:
            out += "零"
            zero = False
        if not (top and not out and len(g) == 2 and d == 1):  # 十几省略「一」
            out += _DG[d]
        out += _U[len(g) - 1 - i]
    return out


def read_num(n):
    """整数读法：50000 -> 五万；10050 -> 一万零五十；110000 -> 十一万。"""
    s = str(n)
    if len(s) <= 4:
        return _grp(s, True)
    if len(s) > 8:
        h, rest = s[:-8], s[-8:]
        return _grp(h, True) + "亿" + ("零" + read_num(int(rest)) if rest[0] == "0" and int(rest) else read_num(int(rest)))
    high, low = s[:-4], s[-4:]
    h, l = _grp(high, True), _grp(low, False)
    if not l:
        return h + "万"
    return h + "万" + "零" + l if low[0] == "0" else h + "万" + l


def big_num(min_d=5, max_d=8, zeros=1):
    """生成 min_d~max_d 位、含 zeros 个 0 的整数，最高位不为 0。"""
    lo, hi = 10 ** (min_d - 1), 10 ** max_d - 1
    for _ in range(300):
        n = R(lo, hi)
        if str(n).count("0") == zeros:
            return n
    return n


def moved_zero_readings(n):
    """把 n 中的一个 0 挪到别的位置后的读法，作为「读数」题的干扰项。"""
    s = str(n)
    out = []
    for p, ch in enumerate(s):
        if ch != "0" or p == len(s) - 1:
            continue
        t = s[:p] + s[p + 1:]
        for k in range(1, len(t) + 1):
            if k == len(t) or t[k] != "0":
                m = t[:k] + "0" + t[k:]
                if m[0] != "0" and m != s:
                    out.append(read_num(int(m)))
    return out


def num_opts(ans, *cands):
    """数值型干扰项：候选去重、去掉答案后取 3 个，不足时用相邻数补。"""
    pool = [c for c in dict.fromkeys(cands) if c is not None and c != ans]
    i = 1
    while len(pool) < 3:
        for c in (ans + i, ans - i):
            if c > 0 and c != ans and c not in pool:
                pool.append(c)
        i += 1
    return S(pool, 3)


# ==================== 一、小数的初步认识 ====================

def dec_name(a, f):
    """a 为整数部分，f 为小数数字串。"""
    return ("零" if a == 0 else read_num(a)) + "点" + "".join(_DG[int(c)] for c in f)


def _dec_pair():
    """返回 (整数部分, 小数数字串, 小数字符串)。"""
    a = R(0, 15)
    f = "".join(S("0123456789", 2)) if random.random() < 0.6 else str(R(1, 9))
    if random.random() < 0.35:
        f = C(["05", "50", "30", "60", "08", "80", "07", "70", "00"]) + ""
    return a, f, "%d.%s" % (a, f)


def dec_read():
    """小数读法。"""
    a, f, s = _dec_pair()
    ans = dec_name(a, f)
    c = []
    if "0" in f:
        t = f.replace("0", "")
        if t and int(t) != int(f):
            c.append(dec_name(a, t))
    if f[0] != "0" and int(f) > 0 and int(f) != int(f[0]) * 10 and set(f) != {"0"}:
        c.append(("零" if a == 0 else read_num(a)) + "点" + read_num(int(f)))
    if f[::-1] != f:
        c.append(dec_name(a, f[::-1]))
    if a > 0 and len(str(a)) == 1:
        c.append(("零" if a == 0 else read_num(a)) + "点" + "".join(_DG[int(x)] for x in f) + "五")
    w = wr(ans, c)
    if not w:
        return None
    return "%s 读作（　）" % s, ans, w, 1, "整数部分按整数读，小数部分依次读出每个数字：%s 读作%s。" % (s, ans)


def dec_write():
    """由读法写小数。"""
    a, f, s = _dec_pair()
    name = dec_name(a, f)
    if random.random() < 0.4 and a > 0:
        # 写出小数
        w = [s]
        if "0" in f:
            t = f.replace("0", "")
            w.append("%d.%s" % (a, t) if t else s)
        w.append("%s.%s" % (f[0], str(a) + f[1:]))
        if a > 0 and len(f) == 2:
            w.append("%d%s.%s" % (a, f[0], f[1]))
        w = [x for x in dict.fromkeys(w) if x != s]
        if len(w) >= 3:
            return "%s 写作（　）" % name, s, S(w, 3), 1, "小数点前是%s，小数点后依次写%s。" % (("零" if a == 0 else read_num(a)), "".join(_DG[int(x)] for x in f))
    c = [ds(float(s) + 0.5), ds(float(s) - 0.3 if float(s) > 0.3 else float(s) + 0.3), ds(float(s) * 10)]
    return "%s 写作（　）" % name, s, c, 1, "小数点前写整数部分，小数点后依次写出每个数字。"


def dec_frac():
    """十分之几、百分之几写成小数。"""
    if random.random() < 0.5:
        d = R(1, 9)
        return "十分之 %d 写成小数是（　）" % d, "0.%d" % d, [str(d), ds(d / 100), ds(d / 1000)], 1, "十分之几写成一位小数：%d/10 = 0.%d。" % (d, d)
    d = R(1, 99)
    ans = "0.%02d" % d
    return "百分之 %d 写成小数是（　）" % d, ans, [ds(d / 10), str(d), ds(d / 1000)], 1, "百分之几写成两位小数：%d/100 = %s。" % (d, ans)


def dec_len():
    """分米、厘米用米作单位写成小数。"""
    n, u, v = C([(R(1, 9), "分米", 10), (R(1, 99), "厘米", 100)])
    ans = ds(n / v)
    w = [str(n), ds(n / (v * 10)), ds(n / (v * 100))]
    return "%d%s用小数表示是（　）米" % (n, u), ans, w, 1, "1 米 = 10 分米 = 100 厘米，%d%s = %s 米。" % (n, u, ans)


def dec_money():
    """元、角、分用元作单位写成小数。"""
    y, j = R(1, 20), R(1, 9)
    if random.random() < 0.6:
        ans = ds(y + j / 10.0)
        return "%d 元 %d 角用小数表示是（　）元" % (y, j), ans, ["%d.0%d" % (y, j), "%d" % (y + j), ds(y + j / 100.0)], 1, "1 元 = 10 角，%d 角是 0.%d 元。" % (j, j)
    f = R(1, 19) * 5
    if f >= 100:
        f = 95
    ans = ds(y + f / 100.0)
    return "%d 元 %d 分用小数表示是（　）元" % (y, f), ans, ["%d.%d" % (y, f) if f >= 10 else "%d.%02d" % (y, f), "%d" % (y + 1), ds(y + f / 10.0)], 1, "1 元 = 100 分，%d 分是 0.%02d 元。" % (f, f)


def _tenth(a, b):
    """整数「十分位」相加减（a、b 为十分之几的整数），返回 (和/差, 对位相加错误值, 进位错误值)。"""
    u = (a % 10 + b % 10) % 10
    t = a // 10 + b // 10
    return a + b, t * 10 + u, (t + 1) * 10 + u if (a % 10 + b % 10) < 10 else (t - 1) * 10 + u


def _dig(a, b, op):
    """按位计算（不进位、不退位）得到的错误结果。"""
    n = max(len(str(a)), len(str(b)))
    sa, sb = ("%%0%dd" % n) % a, ("%%0%dd" % n) % b
    out = ""
    for x, y in zip(sa, sb):
        out += str((int(x) + int(y)) % 10) if op == "+" else str(abs(int(x) - int(y)))
    return int(out)


def dec_calc():
    """一、两位小数加、减法。"""
    u = C([10, 10, 100])
    hi = 99 if u == 10 else 999
    a, b = R(11 * u // 10, hi), R(11 * u // 10, hi)
    op = "+"
    if random.random() < 0.5:
        op = "-"
        a, b = max(a, b), min(a, b)
        if a == b:
            return None
    ans = a + b if op == "+" else a - b
    show = lambda v: ds(v / float(u))  # noqa: E731
    w = [_dig(a, b, op), ans + u, ans - u if ans > u else ans + 2 * u, ans + 10 * u]
    return "%s %s %s = ?" % (show(a), op, show(b)), show(ans), [show(x) for x in w], 1, "小数点对齐，相同数位上的数相%s，满十向前一位进一。" % ("加" if op == "+" else "减")


def dec_cmp():
    """比大小。"""
    a = R(1, 9)
    k = R(1, 9)
    right = "%d.%d" % (a, k)
    pool = ["%d.0%d" % (a, k), "%d.%d0" % (a, k), "%d%d" % (a, k), "%d.%d" % (a + 1, k), "0.%d%d" % (a, k), "%d.0%d" % (a, k if k < 9 else k - 1)]
    if random.random() < 0.5:
        ans = pool[1]
        return "与 %s 大小相等的数是（　）" % right, ans, pool[:1] + pool[3:], 1, "小数末尾添上 0 或去掉 0，大小不变。"
    nums = S([p for p in dict.fromkeys(pool) if float(p) != float(pool[1])], 4)
    big = max(nums, key=lambda p: float(p))
    small = min(nums, key=lambda p: float(p))
    if float(big) == float(small):
        return None
    if random.random() < 0.5:
        return "%s 中最大的数是（　）" % "、".join(nums), big, [n for n in nums if n != big], 1, "先比整数部分，再依次比十分位、百分位。"
    return "%s 中最小的数是（　）" % "、".join(nums), small, [n for n in nums if n != small], 1, "先比整数部分，再依次比十分位、百分位。"


def dec_order():
    """按要求排列大小。"""
    nums = S(["%d.%d" % (R(0, 9), R(1, 9)) for _ in range(4)] + ["%d" % R(1, 9), "%d.0%d" % (R(1, 9), R(1, 9))], 3)
    vals = sorted(nums, key=float)
    if len(set(float(x) for x in vals)) < 3:
        return None
    asc = random.random() < 0.5
    seq = vals if asc else vals[::-1]
    others = [list(p) for p in permutations(nums) if list(p) != seq]
    w = ["、".join(p) for p in S(others, 3)]
    return "把 %s 按%s排列，正确的是（　）" % ("、".join(nums), "从大到小" if not asc else "从小到大"), "、".join(seq), w, 1, "先比整数部分，整数部分相同再比十分位。"


def dec_between():
    """比 0.x 大又比 0.(x+1) 小的数。"""
    a = R(1, 8)
    ans = "0.%d%d" % (a, R(1, 9))
    w = ["0.%d" % a, "0.%d" % (a + 1), "0.%d%d" % (a - 1 if a > 1 else a + 1, R(1, 9))]
    return "下面各数中，比 0.%d 大且比 0.%d 小的数是（　）" % (a, a + 1), ans, w, 2, "0.%d < 0.%d□ < 0.%d，十分位相同再看百分位。" % (a, a, a + 1)


def dec_pattern():
    """小数找规律。"""
    u = C([10, 10, 100])
    start = R(1, 20) * u // 10
    step = R(1, 9) * u // 10
    n = R(3, 5)
    seq = [ds((start + step * i) / float(u)) for i in range(n)]
    ans = ds((start + step * n) / float(u))
    w = [ds((start + step * (n - 1)) / float(u)), ds((start + step * n + step // 2) / float(u)), ds((start + step * (n + 1)) / float(u))]
    return "找规律：%s，（　）" % "，".join(seq), ans, w, 2, "每次增加 %s。" % ds(step / float(u))


def dec_fill():
    """□里最大/最小填几（小数比较）。"""
    a, k = R(1, 9), R(1, 9)
    if random.random() < 0.5:
        # a.k□ < a.k5 → □ 最大填 4
        if random.random() < 0.5:
            q, ans, why = "%d.%d□ < %d.%d5，□里最大填（　）" % (a, k, a, k), 4, "整数部分和十分位相同，百分位上的数要小于 5，最大是 4。"
            return q, "4", ["5", "3", "9"], 2, why
        k = R(1, 4)
        q, ans, why = "%d.□%d > %d.%d5，□里最小填（　）" % (a, k, a, k), k + 1, "百分位相同，十分位上的数要大于 %d，最小是 %d。" % (k, k + 1)
        return q, str(k + 1), [str(k), str(k + 2 if k < 8 else k - 1), "0"], 2, why
    b = R(1, 4)
    q = "%d.5□ > %d.%d，□里最小填（　）" % (a, a, b)
    return q, "0", ["1", "5", "9"], 2, "十分位上 5 大于 %d，百分位上最小填 0。" % b


def dec_word():
    """小数应用题。"""
    u = 10
    kind = R(1, 3)
    if kind == 1:
        total, x, y = R(15, 99), R(3, 9) * 10 + R(1, 9), R(3, 9) * 10 + R(1, 9)
        if x + y >= total:
            x = total // 3
            y = total // 4
        ans = total - x - y
        return "一根绳子长 %s 米，第一次用去 %s 米，第二次用去 %s 米，还剩（　）米" % (ds(total / 10.0), ds(x / 10.0), ds(y / 10.0)), ds(ans / 10.0), [ds((ans + 1) / 10.0), ds((total - x) / 10.0), ds((ans - 1) / 10.0)], 2, "总长 − 第一次 − 第二次 = 剩下的长度。"
    if kind == 2:
        pay = R(5, 20)
        cost = R(11, pay * 10 - 5)
        ans = pay * 10 - cost
        return "小红买一本书用了 %s 元，付了 %d 元，应找回（　）元" % (ds(cost / 10.0), pay), ds(ans / 10.0), [ds((cost + 10) / 10.0), ds((ans + 1) / 10.0), ds((pay * 10 - cost + 5) / 10.0)], 2, "付的钱 − 用去的钱 = 找回的钱。"
    a, b = R(2, 9) * 10 + R(1, 9), R(1, 5) * 10 + R(1, 9)
    if random.random() < 0.5:
        ans = a + b
        return "比 %s 多 %s 的数是（　）" % (ds(a / 10.0), ds(b / 10.0)), ds(ans / 10.0), [ds((a - b) / 10.0), ds((ans + 1) / 10.0), ds((ans - 2) / 10.0)], 2, "求比一个数多几的数，用加法。"
    ans = a - b
    return "比 %s 少 %s 的数是（　）" % (ds(a / 10.0), ds(b / 10.0)), ds(ans / 10.0), [ds((a + b) / 10.0), ds((ans + 1) / 10.0), ds((ans - 2) / 10.0)], 2, "求比一个数少几的数，用减法。"


def dec_compose():
    """用数字组成两位小数（最大/最小）。"""
    digs = [d for d in dict.fromkeys(S("123456789", 3) + [C("0123456789")])]
    if len(digs) < 4:
        return None
    s = "".join(sorted(digs))
    big = s[::-1]
    small = s[1] + s[0] + s[2:] if s[0] == "0" else s
    b, sm = "%s.%s" % (big[:2], big[2:]), "%s.%s" % (small[:2], small[2:])
    if random.random() < 0.5:
        w = [sm, "%s.%s" % (big[2:], big[:2]), "%s.%s" % (big[0], big[1:])]
        return "用 %s 和小数点组成两位小数（每个数字只用一次），最大的是（　）" % "、".join(digs), b, [x for x in dict.fromkeys(w) if x != b], 3, "整数部分尽量大，小数部分再尽量大。"
    w = [b, "%s.%s" % (small[2:], small[:2]), "%s.%s" % (small[0], small[1:])]
    return "用 %s 和小数点组成两位小数（每个数字只用一次），最小的是（　）" % "、".join(digs), sm, [x for x in dict.fromkeys(w) if x != sm], 3, "整数部分尽量小（0 不能放在整数部分最高位），小数部分再尽量小。"


def dec_change():
    """买东西找回（两步）。"""
    p1, p2, p3 = R(1, 5) * 10 + R(1, 9), R(1, 4) * 10 + R(1, 9), R(1, 3) * 10 + R(1, 9)
    total = p1 + p2 + p3
    pay = (total // 10 + R(2, 4)) * 10
    ans = pay - total
    return "小明买了一支铅笔 %s 元、一块橡皮 %s 元、一把尺子 %s 元，付给售货员 %s 元，应找回（　）元" % (ds(p1 / 10.0), ds(p2 / 10.0), ds(p3 / 10.0), ds(pay / 10.0)), ds(ans / 10.0), [ds((ans + 10) / 10.0), ds((pay - p1 - p2) / 10.0), ds((ans - 10) / 10.0)], 3, "先把三样文具的价钱相加得 %s 元，再用 %s 元减去它。" % (ds(total / 10.0), ds(pay / 10.0))


def dec_restore():
    """倒推还原。"""
    x = R(11, 89)
    add, sub = R(1, 9), R(1, 9)
    res = x + add - sub
    return "一个数加上 %s，再减去 %s，结果是 %s。这个数原来是（　）" % (ds(add / 10.0), ds(sub / 10.0), ds(res / 10.0)), ds(x / 10.0), [ds((res + add - sub) / 10.0), ds((res + sub - add) / 10.0), ds((x + 2) / 10.0)], 3, "倒推：先加回 %s，再减去 %s。" % (ds(sub / 10.0), ds(add / 10.0))


# ==================== 三、万以上数的认识 ====================

def big_read():
    """读法。"""
    n = big_num(5, 8, R(1, 3))
    ans = read_num(n)
    w = wr(ans, moved_zero_readings(n) + [read_num(n * 10), read_num(n // 10) if n % 10 == 0 else None])
    if not w:
        return None
    return "%d 读作（　）" % n, ans, w, 1, "从高位起一级一级地读，每级末尾的 0 都不读，中间有一个或几个 0 都只读一个零。"


def big_write():
    """由读法写数。"""
    n = big_num(5, 8, R(1, 2))
    ans = str(n)
    w = [str(n * 10), str(n // 10 * 10)]
    s = ans
    if "0" in s[:-1]:
        w.append(s.replace("0", "", 1))
    w = [x for x in dict.fromkeys(w) if x != ans]
    if len(w) < 3:
        w.append(str(n + 10 ** R(0, 3)))
    return "%s 写作（　）" % read_num(n), ans, w[:3], 1, "从高位起一级一级地写，哪一位上一个单位也没有就写 0。"


def big_compose():
    """数的组成。"""
    if random.random() < 0.5:
        a, b = R(1, 9), R(1, 9)
        n = a * 10000 + b * 100
        return "由 %d 个万和 %d 个百组成的数是（　）" % (a, b), str(n), [str(a * 1000 + b * 100), str(a * 10000 + b * 1000), str(a * 1000 + b)], 1, "%d 个万是 %d，%d 个百是 %d，合起来是 %d。" % (a, a * 10000, b, b * 100, n)
    a, b, c = R(1, 9), R(1, 9), R(1, 9)
    n = a * 1000000 + b * 10000 + c * 10
    return "由 %d 个百万、%d 个万和 %d 个十组成的数是（　）" % (a, b, c), str(n), [str(a * 100000 + b * 10000 + c * 10), str(a * 1000000 + b * 1000 + c * 10), str(a * 1000000 + b * 10000 + c)], 2, "各数位上的数字表示几个相应的计数单位，分别写出再合起来。"


def big_approx():
    """省略万位后面的尾数（四舍五入）。"""
    n = big_num(5, 7, 0)
    w = (n + 5000) // 10000
    return "%d 省略万位后面的尾数约是（　）" % n, "%d 万" % w, ["%d 万" % (w + 1), "%d 万" % (w - 1), "%d 万" % (w + 2 if w < 3 else w - 2)], 1, "看千位上的数字：%s，所以约是 %d 万。" % ("千位上小于 5，舍去尾数" if n % 10000 < 5000 else "千位上不小于 5，向前一位进一", w)


def big_to_wan():
    """整万数改写成用「万」作单位。"""
    a = R(2, 99)
    n = a * 10000
    return "把 %d 改写成用「万」作单位的数是（　）" % n, "%d 万" % a, ["%d 万" % (a * 10), "%d 万" % (a + 1), "%d" % (a * 1000)], 1, "去掉末尾的 4 个 0，再加上「万」字。"


def big_place():
    """某位上的数字表示什么。"""
    n = big_num(5, 7, 0)
    places = {5: "万位", 6: "十万位", 7: "百万位", 8: "千万位", 4: "千位", 3: "百位", 2: "十位", 1: "个位"}
    pos = R(1, len(str(n)))
    d = int(str(n)[-pos])
    unit = {1: "一", 2: "十", 3: "百", 4: "千", 5: "万", 6: "十万", 7: "百万", 8: "千万"}[pos]
    ans = "%d 个%s" % (d, unit)
    others = ["%d 个%s" % (d, u) for u in ("一", "十", "百", "千", "万") if u != unit]
    return "%d 中数字 %d 在（　）" % (n, d), "%s，表示 %s" % (places[pos], ans), ["%s，表示 %d 个%s" % (places[pos], d, u) for u in ("一", "十", "百", "千", "万") if u != unit], 1, "数字在什么数位上就表示几个相应的计数单位。"


def big_count():
    """计数单位之间的关系。"""
    names = ["一", "十", "百", "千", "万", "十万", "百万", "千万"]
    k = R(1, 7)
    big, small = names[k], names[k - 1]
    ups = [u for u in names if u != big and u != small]
    return "10 个%s是（　）" % small, big, S(ups, 3), 1, "相邻两个计数单位之间的进率是 10：10 个%s是一个%s。" % (small, big)


def big_too_many():
    """一亿以内的计数：几个一百万是一亿等。"""
    k = R(1, 3)
    if k == 1:
        return "（　）个一百万是一亿", "100", ["10", "1000", "10000"], 1, "一亿 = 10000 万 = 100 个一百万。"
    if k == 2:
        return "一亿里面有（　）个万", "10000", ["1000", "100", "100000"], 1, "一亿 = 10000 个万。"
    n = R(2, 9)
    return "一亿里面有（　）个一千万" if n == 2 else "%d 个一千万是（　）" % n, "10" if n == 2 else "%d 千万" % n, ["10", "100", "100000"] if n == 2 else ["%d 万" % n, "%d 亿" % n, "%d 千万" % (n + 1)], 1, "10 个一千万是一亿。" if n == 2 else "一千万、一千万地数，%d 个一千万是 %d 千万。" % (n, n)



def big_cmp():
    """比较大小。"""
    nums = [n for n in dict.fromkeys(big_num(5, 8, R(0, 2)) for _ in range(5))]
    if len(nums) < 4:
        return None
    big, small = max(nums), min(nums)
    if random.random() < 0.5:
        return "在 %s 中，最大的数是（　）" % "、".join(str(n) for n in nums), str(big), [str(n) for n in nums if n != big], 1, "位数多的数大，位数相同从最高位比起。"
    return "在 %s 中，最小的数是（　）" % "、".join(str(n) for n in nums), str(small), [str(n) for n in nums if n != small], 1, "位数多的数大，位数相同从最高位比起。"


def big_approx_range():
    """近似数范围：最大/最小。"""
    w = R(2, 9)
    if random.random() < 0.5:
        return "一个数省略万位后面的尾数约是 %d 万，这个数最大是（　）" % w, "%d" % (w * 10000 + 9999), ["%d" % (w * 10000 + 5000), "%d" % (w * 10000 + 9990), "%d" % ((w + 1) * 10000 - 1)], 2, "要最大，千位上最大填 4，其余各位都是 9。"
    return "一个数省略万位后面的尾数约是 %d 万，这个数最小是（　）" % w, "%d" % ((w - 1) * 10000 + 5000), ["%d" % (w * 10000), "%d" % ((w - 1) * 10000 + 4000), "%d" % (w * 10000 + 5000)], 2, "要最小，万位上应是 %d − 1，千位上最小填 5，其余各位都是 0。" % w


def big_zero_perm():
    """用数字卡片组数：只读一个零 / 不读零。"""
    digs = S("123456789", 3) + ["0", "0"] if random.random() < 0.6 else S("123456789", 4) + ["0"]
    perms = sorted(set(int("".join(p)) for p in permutations(digs) if p[0] != "0"))
    zero_cnt = {p: read_num(p).count("零") for p in perms}
    want = R(0, 1)
    cands = [p for p in perms if zero_cnt[p] == want]
    if len(cands) < 1:
        return None
    ans = C(cands)
    others = [p for p in perms if zero_cnt[p] != want]
    if len(others) < 3:
        return None
    label = "不读零" if want == 0 else "只读一个零"
    return "用 %s 这几张数字卡片组成一个五位数，%s的数是（　）" % ("、".join(digs), label) if len(digs) == 5 else "用 %s 组成一个四位数，%s的数是（　）" % ("、".join(digs), label), str(ans), [str(p) for p in S(others, 3)], 2, "每级末尾的 0 不读，其他位置有一个或几个 0 都只读一个零。"


def big_sum_digits():
    """数字和/位数的推理。"""
    k = R(1, 2)
    if k == 1:
        a, b = R(1, 9), R(2, 9)
        n = a * 10000000 + b * 10000 + a * 100 + b
        return "一个数的千万位和百位上都是 %d，万位和个位上都是 %d，其余各位都是 0，这个数是（　）" % (a, b), str(n), [str(a * 10000000 + b * 10000 + b * 100 + a), str(a * 10000000 + b * 1000 + a * 100 + b), str(a * 1000000 + b * 10000 + a * 100 + b)], 2, "千万位上 %d 表示 %d 千万，万位上 %d 表示 %d 万，百位上 %d 表示 %d 百，个位上 %d。" % (a, a, b, b, a, a, b)
    # 比 9999999 多 1 / 比 10000000 少 1
    if random.random() < 0.5:
        return "比最大的七位数多 1 的数是（　）", "10000000", ["9999999", "10000001", "9999998"], 1, "最大的七位数是 9999999，多 1 就是 10000000。"
    return "比一千万少 1 的数是（　）", "9999999", ["10000000", "9999998", "9000000"], 1, "一千万少 1，前面的 0 都变成 9。"


def big_digit_puzzle():
    """按要求组数：最大的、最小的。"""
    digs = sorted(S("123456789", 3) + [C("0123456789")])
    digs = [d for d in dict.fromkeys(digs)]
    if len(digs) < 4:
        return None
    s = "".join(digs)
    big = s[::-1]
    small = (s[1] + s[0] + s[2:]) if s[0] == "0" else s
    if random.random() < 0.5:
        others = ["".join(p) for p in permutations(digs) if "".join(p) not in (big, small)]
        return "用 %s 组成最大的四位数是（　）" % "、".join(digs), big, S(others, 3), 2, "把大的数字放在高位，依次排列。"
    others = ["".join(p) for p in permutations(digs) if "".join(p) not in (big, small) and p[0] != "0"]
    return "用 %s 组成最小的四位数是（　）" % "、".join(digs), small, S(others, 3), 2, "把小的数字放在高位，0 不能放在最高位。"


def big_round_count():
    """约等于 x 万的数有几个（枚举）。"""
    digs = sorted(S("123456789", 3) + ["0", "0"])
    perms = sorted(set(int("".join(p)) for p in permutations(digs) if p[0] != "0"))
    w = C(perms) // 10000
    if w < 1:
        return None
    cands = [p for p in perms if (p + 5000) // 10000 == w]
    if len(cands) < 1:
        return None
    ans = len(cands)
    return "用 %s 组成五位数（数字不能重复），其中省略万位后面的尾数约等于 %d 万的数有（　）个" % ("、".join(digs), w), str(ans), [str(ans + 1), str(ans - 1) if ans > 1 else str(ans + 2), str(ans + 2)], 3, "把所有满足条件的数都列出来再数一数，共有 %d 个。" % ans


def big_rule():
    """近似数的理解。"""
    k = R(1, 4)
    if k == 1:
        w = R(3, 9)
        mx, mn = w * 10000 + 9999, (w - 1) * 10000 + 5000
        wrongs = [(w * 10000 + 5000, w * 10000), ((w + 1) * 10000 - 1, w * 10000 + 5000), (mx, w * 10000)]
        return "一个数省略万位后面的尾数约是 %d 万，这个数（　）" % w, "最大是 %d，最小是 %d" % (mx, mn), ["最大是 %d，最小是 %d" % p for p in wrongs], 2, "千位上「五入」得到的近似数中，最小的是 %d；「四舍」得到的近似数中，最大的是 %d。" % (mn, mx)
    if k == 2:
        n = R(2, 9) * 10000
        d = C([1, 2, 11, 100, 101])
        return "下面的数中，（　）最接近 %d 万" % (n // 10000), str(n + 1), [str(n - 1), str(n + d + 10), str(n - d * 10 - 10)], 2, "%d 与 %d 万只差 1，最接近。" % (n + 1, n // 10000)
    if k == 3:
        return "把一个数改写成用「万」作单位的数，这个数与原数相比（　）", "大小不变", ["变大了", "变小了", "无法比较"], 1, "改写只是改变了计数单位，大小不变。"
    a = R(2, 99)
    return "一个数改写成用「万」作单位后是 %d 万，原数是（　）" % a, str(a * 10000), [str(a * 1000), str(a * 100000), str(a * 100)], 1, "%d 万 = %d。" % (a, a * 10000)



# ==================== 五、三位数乘两位数 ====================

def _zeros(*nums):
    return sum(len(str(n)) - len(str(n).rstrip("0")) for n in nums)


def mul_oral():
    """整十、整百数乘法。"""
    a = R(1, 9) * C([10, 100])
    b = R(1, 9) * C([10, 100])
    p = a * b
    w = num_opts(p, (a // 10) * b, a * (b // 10), p * 10, p // 10)
    ca, cb = int(str(a).rstrip("0")), int(str(b).rstrip("0"))
    return "%d × %d = ?" % (a, b), str(p), [str(x) for x in w], 1, "先算 %d × %d = %d，两个因数末尾一共有 %d 个 0，再在积的末尾添上这些 0。" % (ca, cb, ca * cb, _zeros(a, b))


def mul_calc():
    """三位数乘两位数。"""
    a, b = R(102, 999), R(11, 99)
    if random.random() < 0.3:
        a, b = b, a
    p = a * b
    w = num_opts(p, a * (b + 10), a * (b - 10), (a + 10) * b, p + 1000, p - 100)
    return "%d × %d = ?" % (a, b), str(p), [str(x) for x in w], 1, "先用两位数个位上的数去乘三位数，再用十位上的数去乘，最后把两次的积相加。"


def mul_est():
    """估算。"""
    a, b = R(11, 99) * 10 + R(1, 9), R(2, 9) * 10 + R(1, 9)
    est, b2 = (a + 5) // 10 * 10, (b + 5) // 10 * 10
    ans = est * b2
    if ans == a * b:
        return None
    return "估算 %d × %d 时，把 %d 看作 %d，%d 看作 %d，积大约是（　）" % (a, b, a, est, b, b2), str(ans), [str(a * b), str(est * b), str(a * b2), str(ans + 1000)], 1, "把两个因数分别看作与它接近的整十数，再口算。"


def mul_zero():
    """积末尾 0 的个数。"""
    a = R(1, 9) * C([10, 20, 50])
    b = R(1, 9) * C([10, 20, 50])
    p = a * b
    n = _zeros(p)
    return "%d × %d 的积的末尾有（　）个 0" % (a, b), str(n), [str(x) for x in num_opts(n, n + 1, n + 2, n - 1)], 2, "先算出积是 %d，再数末尾 0 的个数；注意 5 × 2 = 10 会多出一个 0。" % p


def mul_word():
    """单价×数量、速度×时间。"""
    if random.random() < 0.5:
        p, n = R(11, 99), R(11, 99)
        return "每盒彩笔 %d 元，买 %d 盒一共需要（　）元" % (p, n), str(p * n), [str(x) for x in num_opts(p * n, p * (n + 1), p * n + 100, p * n - 10)], 1, "单价 × 数量 = 总价。"
    v, t = R(60, 130), R(4, 15)
    return "一辆汽车每小时行驶 %d 千米，%d 小时行驶（　）千米" % (v, t), str(v * t), [str(x) for x in num_opts(v * t, v * (t + 1), (v + 10) * t, v * t + 100)], 1, "速度 × 时间 = 路程。"


def mul_fill_zero():
    """末尾添 0 的个数。"""
    a = R(1, 9) * C([10, 20, 50, 100])
    b = R(1, 9) * C([10, 20, 50])
    n = _zeros(a, b)
    return "计算 %d × %d 时，可以先算 %d × %d，再在积的末尾添（　）个 0" % (a, b, int(str(a).rstrip("0")), int(str(b).rstrip("0"))), str(n), [str(x) for x in num_opts(n, n + 1, n + 2, n - 1)], 1, "两个因数末尾一共有 %d 个 0，积的末尾就至少有 %d 个 0。" % (n, n)


def mul_rule():
    """积的变化规律。"""
    n = R(2, 9)
    if random.random() < 0.3:
        return "两个数相乘，一个因数扩大到原来的 %d 倍，另一个因数不变，积（　）" % n, "扩大到原来的 %d 倍" % n, ["不变", "缩小到原来的 1/%d" % n, "扩大到原来的 %d 倍" % (n + 1)], 1, "一个因数不变，另一个因数扩大到原来的几倍，积就扩大到原来的几倍。"
    if random.random() < 0.3:
        return "两个数相乘，一个因数扩大到原来的 %d 倍，另一个因数缩小到原来的 1/%d，积（　）" % (n, n), "不变", ["扩大到原来的 %d 倍" % n, "缩小到原来的 1/%d" % n, "扩大到原来的 2 倍"], 2, "一个因数扩大、另一个因数缩小相同的倍数，积不变。"
    p = R(2, 9) * 100
    m = R(2, 5)
    if random.random() < 0.5:
        return "已知 A × B = %d，那么 (A × %d) × B =（　）" % (p, m), str(p * m), [str(p), str(p * (m + 1)), str(p + m * 100)], 2, "B 不变，A 扩大到原来的 %d 倍，积也扩大到原来的 %d 倍。" % (m, m)
    return "已知 A × B = %d，那么 (A × %d) × (B × %d) =（　）" % (p, m, m), str(p * m * m), [str(p * m), str(p), str(p * m * m * m)], 3, "两个因数分别扩大到原来的 %d 倍，积就扩大到原来的 %d 倍。" % (m, m * m)


def mul_wrong():
    """错中求解。"""
    x, (ok, bad) = R(11, 99), C([(32, 23), (36, 63), (48, 84), (19, 91), (27, 72), (26, 62), (35, 53)])
    wrong, correct = x * bad, x * ok
    return "小明计算一道乘法题时，把因数 %d 看成了 %d，得到的积是 %d。正确的积应该是（　）" % (ok, bad, wrong), str(correct), [str(wrong), str(correct + 100), str(correct - ok * 10)], 2, "先求出另一个因数：%d ÷ %d = %d，再乘 %d。" % (wrong, bad, x, ok)


def mul_wrong2():
    """错中求解（已知相差多少）。"""
    x, (ok, bad) = R(11, 60), C([(36, 39), (32, 35), (48, 42), (25, 29), (30, 36), (15, 19)])
    wrong, correct = x * bad, x * ok
    d = abs(wrong - correct)
    return "小华计算一个数乘 %d 时，把 %d 看成了 %d，结果比正确的积%s %d。正确的积是（　）" % (ok, ok, bad, "多" if wrong > correct else "少", d), str(correct), [str(wrong), str(correct + 100), str(d * 10)], 2, "相差的 %d 是另一个因数的 %d 倍，另一个因数是 %d ÷ %d = %d，正确积是 %d × %d。" % (d, abs(ok - bad), d, abs(ok - bad), x, x, ok)


def mul_est_judge():
    """估算判断积的范围。"""
    lo = C([1000, 2000, 3000, 4000, 5000])
    hi = lo * 2
    used = []

    def pick(cond):
        while True:
            a, b = R(11, 99), R(11, 99)
            if cond(a * b) and (a, b) not in used:
                used.append((a, b))
                return a, b
    a, b = pick(lambda p: lo < p < hi)
    others = [pick(lambda p: not lo < p < hi) for _ in range(3)]
    return "下面的算式中，积比 %d 大、比 %d 小的是（　）" % (lo, hi), "%d × %d" % (a, b), ["%d × %d" % x for x in others], 2, "先估算每个算式的积，再看是否在 %d 和 %d 之间。" % (lo, hi)


def mul_place_fill():
    """□里最大/最小填几（积的位数）。"""
    b = R(12, 60)
    if random.random() < 0.5:
        c = [k for k in range(1, 10) if (k * 10 + 2) * b < 1000]
        if not c:
            return None
        return "□2 × %d 的积是三位数，□里最大填（　）" % b, str(max(c)), [str(max(c) + 1), str(max(c) + 2), str(max(c) - 1 if max(c) > 1 else max(c) + 3)], 2, "要使积是三位数，逐个试一试，最大填 %d。" % max(c)
    c = [k for k in range(1, 10) if (k * 10 + 2) * b >= 1000]
    if not c:
        return None
    return "□2 × %d 的积是四位数，□里最小填（　）" % b, str(min(c)), [str(min(c) + 1), str(min(c) - 1 if min(c) > 1 else 2), str(min(c) + 2)], 2, "要使积是四位数，□里最小填 %d。" % min(c)


def mul_apply():
    """行程、工作问题。"""
    v, t = R(70, 130), R(4, 15)
    if random.random() < 0.5:
        return "一辆汽车每小时行驶 %d 千米，从甲地到乙地用了 %d 小时。甲、乙两地相距（　）千米" % (v, t), str(v * t), [str(x) for x in num_opts(v * t, v * (t + 1), (v + 10) * t, v * t + 100)], 2, "速度 × 时间 = 路程。"
    k, each = R(2, 6), R(20, 60)
    return "%d 台同样的机器 %d 小时一共加工 %d 个零件，每台机器每小时加工（　）个零件" % (k, t, k * each * t), str(each), [str(each * k), str(each * t), str(k * each)], 2, "先求出 %d 台机器每小时加工多少个，再除以 %d。" % (k, k)


def _all_prod(digs, na):
    """所有不重复的因数组合及其乘积（交换律视为同一个）。"""
    seen, out = set(), []
    for perm in permutations(digs):
        a, b = int("".join(perm[:na])), int("".join(perm[na:]))
        if (min(a, b), max(a, b)) in seen:
            continue
        seen.add((min(a, b), max(a, b)))
        out.append((a * b, a, b))
    return out


def _best_prod(digs, na):
    ps = _all_prod(digs, na)
    return max(ps), min(ps)


def _pair_opts(pairs, ans, extreme):
    """pairs: [(p, a, b)]；排除与答案乘积相同的式子后，取极端值和另外两个。"""
    others = [x for x in pairs if x[0] != ans[0] and x != extreme]
    random.shuffle(others)
    rest = [x for x in pairs if x[0] != ans[0] and x == extreme]
    chosen = (rest + others)[:3]
    return ["%d × %d" % x[1:] for x in chosen]


def mul_max():
    """用数字组成两位数乘两位数的算式，使积最大或最小。"""
    digs = S("123456789", 4)
    best, worst = _best_prod(digs, 2)
    if random.random() < 0.5:
        return "用 %s 组成两位数乘两位数的算式，积最大的是（　）" % "、".join(digs), "%d × %d" % best[1:], _pair_opts(_all_prod(digs, 2), best, worst), 3, "把较大的数字放在两个因数的最高位上，再比较：积最大是 %d。" % best[0]
    return "用 %s 组成两位数乘两位数的算式，积最小的是（　）" % "、".join(digs), "%d × %d" % worst[1:], _pair_opts(_all_prod(digs, 2), worst, best), 3, "把较小的数字放在两个因数的最高位上，再比较：积最小是 %d。" % worst[0]


def mul_max5():
    """三位数乘两位数，积最大/最小。"""
    digs = S("123456789", 5)
    best, worst = _best_prod(digs, 3)
    if random.random() < 0.5:
        return "用 %s 组成三位数乘两位数的算式（每个数字只用一次），积最大的是（　）" % "、".join(digs), "%d × %d" % best[1:], _pair_opts(_all_prod(digs, 3), best, worst), 3, "把较大的数字放在两个因数的最高位上，再比较：积最大是 %d。" % best[0]
    return "用 %s 组成三位数乘两位数的算式（每个数字只用一次），积最小的是（　）" % "、".join(digs), "%d × %d" % worst[1:], _pair_opts(_all_prod(digs, 3), worst, best), 3, "把较小的数字放在两个因数的最高位上，再比较：积最小是 %d。" % worst[0]


def mul_cost():
    """连乘问题。"""
    n, m, p = R(12, 99), R(15, 60), R(3, 9)
    return "商店运来 %d 箱苹果，每箱 %d 千克，每千克卖 %d 元。这些苹果一共可以卖（　）元" % (n, m, p), str(n * m * p), [str(n * m * (p + 1)), str(n * (m + 1) * p), str((n + 1) * m * p)], 3, "先求一共有多少千克，再求一共卖多少元。"


def mul_ten_rule():
    """因数末尾 0 与积末尾 0。"""
    a = R(1, 9) * C([10, 100])
    b = R(1, 9) * C([10, 100])
    n = _zeros(a, b)
    return "%d × %d 的积的末尾至少有（　）个 0" % (a, b), str(n), [str(x) for x in num_opts(n, n + 1, n + 2, n - 1)], 2, "两个因数末尾 0 的个数之和，就是积末尾至少有的 0 的个数。"


def mul_wrong3():
    """看错十位（三位数 × 两位数）。"""
    a = R(101, 299)
    b = 30 + R(0, 9)
    diff = 50 * a
    correct = a * b
    return "计算一道三位数乘两位数的算式时，小明把两位数十位上的 3 看成了 8，得到的积比正确的积多了 %d。正确的积是（　）" % diff, str(correct), [str(correct + diff), str(diff), str(correct - 50)], 3, "两位数看大了 50，积就多了 50 个三位数，所以三位数是 %d ÷ 50 = %d，正确积是 %d × %d。" % (diff, a, a, b)


# ==================== 二、长方形、正方形的面积（含周长、公顷） ====================

def _unit_sq():
    return C([("厘米", "平方厘米"), ("分米", "平方分米"), ("米", "平方米")])


def rect_area():
    """长方形、正方形面积。"""
    u, su = _unit_sq()
    if random.random() < 0.5:
        a = R(2, 20)
        return "一个正方形的边长是 %d %s，面积是（　）%s" % (a, u, su), "%d %s" % (a * a, su), ["%d %s" % (a * 4, su), "%d %s" % (a * (a + 1), su), "%d %s" % (a * (a - 1) if a > 1 else a * 2, su)], 1, "正方形面积 = 边长 × 边长。"
    a, b = R(2, 30), R(2, 20)
    return "一个长方形的长是 %d %s，宽是 %d %s，面积是（　）%s" % (a, u, b, u, su), "%d %s" % (a * b, su), ["%d %s" % ((a + b) * 2, su), "%d %s" % (a * (b + 1), su), "%d %s" % ((a + 1) * (b + 1), su)], 1, "长方形面积 = 长 × 宽。"


def rect_perim():
    """周长。"""
    u = C(["厘米", "分米", "米"])
    if random.random() < 0.5:
        a = R(2, 25)
        return "一个正方形的边长是 %d %s，周长是（　）%s" % (a, u, u), "%d %s" % (a * 4, u), ["%d %s" % (a * a, u), "%d %s" % (a * 2, u), "%d %s" % (a * 4 + 4, u)], 1, "正方形周长 = 边长 × 4。"
    a, b = R(2, 30), R(2, 20)
    return "一个长方形的长是 %d %s，宽是 %d %s，周长是（　）%s" % (a, u, b, u, u), "%d %s" % ((a + b) * 2, u), ["%d %s" % (a * b, u), "%d %s" % (a + b, u), "%d %s" % ((a + b) * 2 + 2, u)], 1, "长方形周长 =（长 + 宽）× 2。"


def rect_from_perim():
    """已知周长求面积（正方形）。"""
    a = R(2, 15)
    return "一个正方形的周长是 %d 厘米，面积是（　）平方厘米" % (a * 4), str(a * a), [str(a * 4), str(a * (a + 2)), str(a * 2)], 2, "先求边长：周长 ÷ 4 = %d 厘米，再求面积。" % a


def rect_from_area():
    """已知面积求边长/长。"""
    a = R(2, 12)
    if random.random() < 0.5:
        return "一个正方形的面积是 %d 平方分米，边长是（　）分米" % (a * a), str(a), [str(a * a), str(a * 4), str(a + 1)], 2, "因为 %d × %d = %d，所以边长是 %d 分米。" % (a, a, a * a, a)
    b = R(2, 9)
    l = R(2, 12)
    return "一个长方形的面积是 %d 平方厘米，宽是 %d 厘米，长是（　）厘米" % (l * b, b), str(l), [str(l * b), str(l + b), str(b * 2)], 2, "长 = 面积 ÷ 宽：%d ÷ %d = %d。" % (l * b, b, l)


def area_unit():
    """面积单位换算。"""
    k = R(1, 3)
    if k == 1:
        n = R(2, 20)
        return "%d 平方米 =（　）平方分米" % n, str(n * 100), [str(n * 10), str(n * 1000), str(n)], 1, "1 平方米 = 100 平方分米。"
    if k == 2:
        n = R(2, 9) * 100
        return "%d 平方厘米 =（　）平方分米" % n, str(n // 100), [str(n // 10), str(n * 100), str(n * 10)], 1, "100 平方厘米 = 1 平方分米。"
    n = R(1, 9)
    return "%d 公顷 =（　）平方米" % n, str(n * 10000), [str(n * 1000), str(n * 100), str(n * 100000)], 1, "1 公顷 = 10000 平方米。"


def area_unit_pick():
    """选择合适的面积单位。"""
    k = R(1, 3)
    if k == 1:
        return "一间教室的面积大约是 60（　）", "平方米", ["平方分米", "公顷", "平方厘米"], 1, "边长 1 米的正方形面积是 1 平方米，教室的面积用平方米比较合适。"
    if k == 2:
        return "一张邮票的面积大约是 6（　）", "平方厘米", ["平方米", "平方分米", "公顷"], 1, "边长 1 厘米的正方形面积是 1 平方厘米。"
    k = R(3, 5)
    if k == 3:
        return "北京天安门广场的占地面积大约是 44（　）", "公顷", ["平方米", "平方分米", "平方厘米"], 1, "天安门广场很大，占地约 44 公顷。"
    if k == 4:
        return "我国陆地面积约是 960 万（　）", "平方千米", ["平方米", "公顷", "平方分米"], 1, "很大的土地面积用平方千米作单位。"
    return "教室黑板的面积大约是 4（　）", "平方米", ["平方厘米", "公顷", "平方千米"], 1, "边长 1 米的正方形面积是 1 平方米，黑板面积用平方米比较合适。"


def area_change():
    """长（宽）增加/减少后面积的变化。"""
    a, b, d = R(6, 20), R(4, 15), R(1, 5)
    if random.random() < 0.5:
        return "一个长方形长 %d 厘米、宽 %d 厘米，如果长增加 %d 厘米，宽不变，面积增加（　）平方厘米" % (a, b, d), str(b * d), [str(a * d), str((a + d) * b), str(d)], 2, "增加的部分是一个长 %d 厘米、宽 %d 厘米的长方形。" % (d, b)
    return "一个长方形长 %d 厘米、宽 %d 厘米，如果宽增加 %d 厘米，长不变，面积增加（　）平方厘米" % (a, b, d), str(a * d), [str(b * d), str(a * (b + d)), str(d)], 2, "增加的部分是一个长 %d 厘米、宽 %d 厘米的长方形。" % (a, d)


def area_scale():
    """边长扩大后面积的变化。"""
    k = R(2, 4)
    if random.random() < 0.5:
        return "一个正方形的边长扩大到原来的 %d 倍，面积扩大到原来的（　）倍" % k, str(k * k), [str(k), str(k * 2), str(k * k * k)], 2, "边长扩大到原来的 %d 倍，面积就扩大到原来的 %d × %d = %d 倍。" % (k, k, k, k * k)
    return "一个长方形的长扩大到原来的 %d 倍，宽不变，面积扩大到原来的（　）倍" % k, str(k), [str(k * k), str(k * 2), "1"], 2, "长扩大到原来的几倍，宽不变，面积就扩大到原来的几倍。"


def area_wall():
    """靠墙围菜地。"""
    w = R(2, 10)
    l = R(w + 1, w + 12)
    fence = l + w * 2
    return "王爷爷用 %d 米长的篱笆靠一面墙围成一个长方形菜地，已知菜地的宽是 %d 米，菜地的面积是（　）平方米" % (fence, w), str(l * w), [str((fence - w) * w), str(l * (w + 1)), str(fence * w)], 2, "篱笆只有一条长和两条宽，长 = %d − %d × 2 = %d 米，面积 = %d × %d。" % (fence, w, l, l, w)


def area_tile():
    """铺地砖。"""
    side = C([1, 2, 5])
    n, m = R(2, 6) * 10 // side * side // 10 + 1, 0
    L = C([2, 3, 4, 5])
    W = C([1, 2, 3])
    Lcm, Wcm = L * 100, W * 100
    if Lcm % (side * 10) or Wcm % (side * 10):
        return None
    cnt = (Lcm // (side * 10)) * (Wcm // (side * 10))
    return "一间教室长 %d 米、宽 %d 米，用边长 %d 分米的正方形地砖铺地，一共需要（　）块" % (L, W, side), str(cnt), [str(cnt + L * W), str(cnt * 10), str(cnt * 2)], 2, "教室面积 %d × %d = %d 平方米 = %d 平方分米，每块地砖面积 %d 平方分米，需要 %d 块。" % (L, W, L * W, L * W * 100, side * side, cnt)


def area_cut():
    """剪下最大的正方形。"""
    l, w = R(6, 20), R(3, 5)
    if w >= l:
        return None
    return "一张长方形纸长 %d 厘米、宽 %d 厘米，从这张纸上剪下一个最大的正方形，剩下部分的面积是（　）平方厘米" % (l, w), str((l - w) * w), [str(l * w), str(w * w), str((l - w) * (l - w))], 2, "最大的正方形边长等于宽 %d 厘米，剩下部分是长 %d 厘米、宽 %d 厘米的长方形。" % (w, l - w, w)


def area_max_fence():
    """周长一定时面积最大。"""
    half = R(7, 20)
    best = (half // 2) * (half - half // 2)
    return "用一根长 %d 米的绳子围成一个长方形（长和宽都是整米数），要使面积最大，面积是（　）平方米" % (half * 2), str(best), [str((half - 2) * 2), str((half - 3) * 3), str(half * half)], 3, "周长一定时，长和宽越接近，面积越大；%d = %d + %d 时面积最大，是 %d 平方米。" % (half * 2, half // 2, half - half // 2, best)


def area_frame():
    """边长增加，面积增加。"""
    s = R(3, 12)
    d = R(1, 3)
    return "一个正方形的边长增加 %d 厘米后，面积增加 %d 平方厘米，原来正方形的面积是（　）平方厘米" % (d, (s + d) ** 2 - s * s), str(s * s), [str((s + d) ** 2), str(((s + d) ** 2 - s * s)), str(s * d * 2)], 3, "增加的面积 = 原边长 × %d × %d + %d × %d，所以原边长 = (%d − %d) ÷ %d = %d 厘米，原面积是 %d 平方厘米。" % (2, d, d, d, (s + d) ** 2 - s * s, d * d, 2 * d, s, s * s)


def area_path():
    """中间修一条路。"""
    l, w = R(9, 20), R(4, 8)
    road = C([1, 2])
    return "一块长方形草地长 %d 米、宽 %d 米，中间修一条宽 %d 米、平行于宽的小路，剩下草地的面积是（　）平方米" % (l, w, road), str((l - road) * w), [str(l * w), str((w - road) * l), str(l * w - road)], 2, "把路去掉，两块草地拼成一个长 %d 米、宽 %d 米的长方形。" % (l - road, w)


def area_hectare():
    """公顷应用。"""
    l, w = R(1, 4) * 100, C([100, 200, 300])
    total = (l * w // 10000) * R(5000, 9000) // 100 * 100
    per = total // (l * w // 10000)
    return "一块长方形麦田长 %d 米、宽 %d 米，共收小麦 %d 千克，平均每公顷收小麦（　）千克" % (l, w, total), str(per), [str(per * 10), str(per // 10), str(total // (l * w // 1000))], 3, "麦田面积 %d × %d = %d 平方米 = %d 公顷，平均每公顷收 %d ÷ %d = %d 千克。" % (l, w, l * w, l * w // 10000, total, l * w // 10000, per)


def area_border():
    """长和宽各增加。"""
    a, b, d = R(6, 20), R(4, 15), R(1, 4)
    return "一个长方形长 %d 厘米、宽 %d 厘米，如果长和宽各增加 %d 厘米，面积增加（　）平方厘米" % (a, b, d), str((a + d) * (b + d) - a * b), [str(a * d + b * d), str(a * b + d * d), str(d * d)], 3, "增加的面积 = 新长方形面积 − 原面积 = %d × %d − %d × %d = %d 平方厘米。" % (a + d, b + d, a, b, (a + d) * (b + d) - a * b)


def area_square_join():
    """两个正方形拼成长方形，周长变化。"""
    a = R(2, 12)
    return "把两个边长都是 %d 厘米的正方形拼成一个长方形，拼成的长方形的周长比原来两个正方形周长的和少（　）厘米" % a, str(a * 2), [str(a), str(a * 4), str(a * 6)], 3, "拼在一起后，中间两条长 %d 厘米的边不再是周长的一部分，周长少了 %d 厘米。" % (a, a * 2)


def area_rect_split():
    """长方形里画一个最大的正方形后，剩余部分周长。"""
    l, w = R(8, 20), R(3, 6)
    return "一张长方形纸长 %d 厘米、宽 %d 厘米，从这张纸上剪下一个最大的正方形，剩下部分的周长是（　）厘米" % (l, w), str((l - w + w) * 2), [str((l - w) * 2), str((l + w) * 2), str(l * 2)], 3, "剩下部分是长 %d 厘米、宽 %d 厘米的长方形，周长 = (%d + %d) × 2 = %d 厘米。" % (l - w, w, l - w, w, l * 2)


# ==================== 四、相交与平行 ====================

def line_concept():
    """基本概念。"""
    k = R(1, 6)
    if k == 1:
        return "在同一平面内，不相交的两条直线叫做（　）", "平行线", ["垂线", "相交线", "斜线"], 1, "同一平面内不相交的两条直线互相平行。"
    if k == 2:
        return "两条直线相交成直角时，就说这两条直线（　）", "互相垂直", ["互相平行", "相交不垂直", "重合"], 1, "两条直线相交成直角，就说它们互相垂直。"
    if k == 3:
        return "过直线外一点，可以画（　）条已知直线的平行线", "1", ["0", "2", "无数"], 1, "过直线外一点有且只有一条直线与已知直线平行。"
    if k == 4:
        return "过直线上一点，可以画（　）条已知直线的垂线", "1", ["0", "2", "无数"], 1, "过一点有且只有一条直线与已知直线垂直。"
    if k == 5:
        return "从直线外一点到这条直线所画的线段中，（　）最短", "垂线段", ["斜线段", "任意线段", "平行线段"], 1, "从直线外一点到这条直线所画的线段中，垂线段最短。"
    return "在同一平面内，两条直线同时垂直于第三条直线，这两条直线（　）", "互相平行", ["互相垂直", "一定相交", "无法确定"], 2, "在同一平面内，垂直于同一条直线的两条直线互相平行。"


def line_count():
    """过点画线、两点之间。"""
    k = R(1, 3)
    if k == 1:
        return "过一点可以画（　）条直线", "无数", ["1", "2", "3"], 1, "过一点可以画无数条直线。"
    if k == 2:
        return "过两点可以画（　）条直线", "1", ["0", "2", "无数"], 1, "过两点有且只有一条直线。"
    return "两点之间（　）最短", "线段", ["直线", "射线", "曲线"], 1, "两点之间线段最短。"


def line_reason():
    """推理。"""
    k = R(1, 5)
    if k == 1:
        return "在同一平面内，直线 a 平行于 b，b 平行于 c，那么 a 与 c（　）", "互相平行", ["互相垂直", "相交", "无法确定"], 2, "平行于同一条直线的两条直线互相平行。"
    if k == 2:
        return "在同一平面内，直线 a 垂直于 b，b 垂直于 c，那么 a 与 c（　）", "互相平行", ["互相垂直", "相交", "无法确定"], 2, "在同一平面内，垂直于同一条直线的两条直线互相平行。"
    if k == 3:
        return "在同一平面内，两条直线都垂直于同一条直线，这两条直线（　）", "互相平行", ["互相垂直", "相交", "无法确定"], 2, "在同一平面内，垂直于同一条直线的两条直线互相平行。"
    if k == 4:
        return "在同一平面内，两条直线不平行，那么这两条直线（　）", "一定相交", ["一定垂直", "可能不相交", "无法确定"], 2, "同一平面内，两条直线不平行就一定相交。"
    return "在同一平面内，直线 a 平行于 b，直线 c 与 a 相交，那么 c 与 b（　）", "一定相交", ["互相平行", "互相垂直", "无法确定"], 3, "如果 c 与 b 平行，那么 a 与 b 也平行，与已知矛盾，所以 c 与 b 一定相交。"


def line_count_pts():
    """数交点、数线段。"""
    k = R(1, 3)
    if k == 1:
        n = R(3, 6)
        return "在同一平面内画 %d 条直线，最多有（　）个交点" % n, str(n * (n - 1) // 2), [str(n * (n - 1)), str(n * (n + 1) // 2), str(n)], 2 if n < 5 else 3, "每两条直线最多有一个交点，%d 条直线最多有 %d 个交点。" % (n, n * (n - 1) // 2)
    if k == 2:
        n = R(4, 8)
        return "在一条直线上有 %d 个点，一共可以数出（　）条线段" % n, str(n * (n - 1) // 2), [str(n * (n - 1)), str(n), str(n * (n + 1) // 2)], 2, "每两个点组成一条线段，共有 %d 条。" % (n * (n - 1) // 2)
    n = R(3, 6)
    return "在同一平面内画 %d 条直线，最多可以把平面分成（　）部分" % n, str(n * (n + 1) // 2 + 1), [str(n * (n + 1) // 2), str(n * n), str(n + 1)], 3, "1 条直线分 2 部分，每多画一条都与前面的直线相交，多出相应的部分：1 + 1 + 2 + … + %d = %d。" % (n, n * (n + 1) // 2 + 1)


def line_rect():
    """图形中的平行与垂直。"""
    k = R(1, 4)
    if k == 1:
        return "长方形的对边互相（　），相邻的两条边互相（　）", "平行；垂直", ["垂直；平行", "平行；平行", "垂直；垂直"], 2, "长方形对边平行，相邻的边相交成直角，所以互相垂直。"
    if k == 2:
        return "正方形的两条对角线（　）", "互相垂直", ["互相平行", "相交不垂直", "无法确定"], 3, "正方形的对角线相等且互相垂直。"
    if k == 3:
        return "在同一平面内，三条直线两两都不相交，这三条直线（　）", "互相平行", ["只有两条平行", "互相垂直", "无法确定"], 2, "同一平面内不相交的直线互相平行，所以这三条直线两两平行。"
    n, m = R(2, 4), R(2, 4)
    return "在同一平面内有 %d 条互相平行的直线和另外 %d 条互相平行的直线，两组直线互相交叉，共有（　）个交点" % (n, m), str(n * m), [str(n * (m + 1)), str(n + m), str(n * m + 1)], 3, "每一条直线都与另一组的 %d 条直线各相交一次，共 %d × %d 个交点。" % (m, n, m)


def line_draw():
    """画法判断。"""
    k = R(1, 3)
    if k == 1:
        return "用直尺和三角尺画已知直线的平行线时，三角尺沿着直尺平移，这利用了（　）的性质", "平行线间的距离处处相等", ["直线可以向两端无限延伸", "两点之间线段最短", "过两点只能画一条直线"], 3, "平移时三角尺的一条边始终与直尺的距离相等，所以画出的直线互相平行。"
    if k == 2:
        return "点到直线的距离是指从直线外一点到这条直线所画的（　）的长度", "垂线段", ["线段", "斜线段", "射线"], 1, "点到直线的距离是这一点到直线的垂线段的长度。"
    return "从直线外一点画已知直线的垂线，可以从这一点向直线画（　）条垂线", "1", ["2", "无数", "0"], 1, "过一点有且只有一条直线与已知直线垂直。"


# ==================== 主题活动：一亿有多大 ====================

def yi_count():
    """一亿的计数。"""
    k = R(1, 4)
    if k == 1:
        return "一亿里面有（　）个一千万", "10", ["100", "1000", "10000"], 1, "一亿 = 10 个一千万。"
    if k == 2:
        return "一亿是一万的（　）倍", "10000", ["1000", "100", "10"], 1, "一亿 = 10000 万。"
    if k == 3:
        return "一百个一百万是（　）", "一亿", ["一千万", "一百万", "十亿"], 1, "100 个一百万是一亿。"
    return "一亿写作（　）", "100000000", ["10000000", "1000000000", "1000000"], 1, "一亿是 1 后面有 8 个 0。"


def yi_paper():
    """一亿张纸的厚度。"""
    t = C([100, 200, 1000])
    h = C([1, 2])
    ans = 100000000 // t * h
    return "%d 张纸厚约 %d 厘米，一亿张纸厚约（　）米" % (t, h), str(ans // 100), [str(ans), str(ans // 10), str(ans // 1000)], 2, "一亿里面有 %d 个 %d，所以一亿张纸厚 %d 厘米 = %d 米。" % (100000000 // t, t, ans, ans // 100)


def yi_step():
    """一亿步。"""
    L = R(30, 70)
    ans = L * 100000000 // 100
    return "小明一步的长度约是 %d 厘米，他走一亿步的长度大约是（　）千米" % L, str(ans // 1000), [str(ans), str(ans // 100), str(ans * 10 // 1000)], 2, "一亿步的长度 = %d × 100000000 = %d 厘米 = %d 米 = %d 千米。" % (L, L * 100000000, ans, ans // 1000)


def yi_rice():
    """一亿粒米。"""
    g = C([2, 3, 4, 5, 2.5])
    n = C([100, 200, 500, 1000])
    total = 100000000 // n * g
    if total >= 1000:
        ans = ds(total / 1000.0)
        return "%d 粒米大约重 %s 克，一亿粒米大约重（　）千克" % (n, ds(g)), ans, ["%s" % ds(total), "%s" % ds(total * 10), "%s" % ds(total / 10)], 2, "一亿里面有 %d 个 %d，所以一亿粒米重 %s 克 = %s 千克。" % (100000000 // n, n, ds(total), ans)
    return "%d 粒米大约重 %s 克，一亿粒米大约重（　）吨" % (n, ds(g)), ans, ["%s" % ds(total * 1000), "%s" % ds(total / 1000), "%s" % ds(total * 10)], 2, "一亿里面有 %d 个 %d，所以一亿粒米重 %d 克 = %s 吨。" % (100000000 // n, n, total, ds(total))


def yi_time():
    """数一亿个数。"""
    k = R(1, 2)
    if k == 1:
        return "如果每秒数 1 个数，昼夜不停地数，数到 1 亿大约需要（　）年", "3", ["1", "10", "100"], 3, "1 亿秒 ÷ 3600 ÷ 24 ÷ 365 ≈ 3.17 年，大约 3 年。"
    return "如果每秒数 1 个数，每天数 8 个小时，数到 1 亿大约需要（　）年", "9.5", ["3", "27", "1"], 3, "昼夜不停约 3 年，每天只数 8 小时（24 小时的三分之一），时间要乘 3，约 9.5 年。"


def yi_water():
    """一亿滴水。"""
    ml = R(1, 10) * 5
    total = ml * 100000000
    if total >= 1000000:
        ans = ds(total / 1000000.0)
        return "一个未关紧的水龙头每分钟浪费 %d 毫升水，那么 1 亿分钟浪费的水约是（　）升" % ml, ds(total / 1000.0), [ds(total), ds(total / 100), ds(total / 10000)], 2, "1 亿分钟浪费 %d 毫升 = %s 升。" % (total, ds(total / 1000.0))
    return None


def yi_chain():
    """综合：全国每人节约。"""
    n = R(1, 5)
    g = C([2, 3, 4, 5, 2.5])
    per = 100
    total = 1400000000 * n * g / per
    return "如果 14 亿人每人每天节约 %d 粒米，%d 粒米约重 %s 克，全国一天节约的米大约重（　）吨" % (n, per, ds(g)), ds(total / 1000000.0), [ds(total / 1000.0), ds(total / 100000.0), ds(total / 10000000.0)], 3, "14 亿 × %d = %d 粒，里面有 %d 个 %d 粒，重 %s 克，约 %s 吨。" % (n, 14 * n, 1400000000 * n / per, per, ds(total), ds(total / 1000000.0))


# ==================== 六、条形统计图 ====================

_ITEMS = [("篮球", "人"), ("足球", "人"), ("乒乓球", "人"), ("跳绳", "人"), ("游泳", "人"), ("羽毛球", "人"), ("跑步", "人")]


def _data(n=4):
    names = S([x[0] for x in _ITEMS], n)
    vals = [R(4, 30) * 1 for _ in names]
    if len(set(vals)) < n:
        vals = sorted(set(vals) | set(R(4, 30) for _ in range(n)))[:n]
    if len(set(vals)) < n:
        return None
    return list(zip(names, vals))


def _table(data):
    return "，".join("%s %d 人" % (k, v) for k, v in data)


def stat_read():
    """读统计表。"""
    data = _data(4)
    if not data:
        return None
    big = max(data, key=lambda x: x[1])
    small = min(data, key=lambda x: x[1])
    k = R(1, 3)
    if k == 1:
        return "四(1)班同学最喜欢的体育项目统计如下：%s。最喜欢（　）的人数最多" % _table(data), big[0], [x[0] for x in data if x != big], 1, "比较各项目的人数，%s 有 %d 人，最多。" % (big[0], big[1])
    if k == 2:
        a, b = S(data, 2)
        hi, lo = max(a, b, key=lambda x: x[1]), min(a, b, key=lambda x: x[1])
        return "四(1)班同学最喜欢的体育项目统计如下：%s。最喜欢%s的比最喜欢%s的多（　）人" % (_table(data), hi[0], lo[0]), str(hi[1] - lo[1]), [str(hi[1] + lo[1]), str(hi[1]), str(lo[1])], 1, "%d − %d = %d。" % (hi[1], lo[1], hi[1] - lo[1])
    return "四(1)班同学最喜欢的体育项目统计如下：%s。一共调查了（　）人" % _table(data), str(sum(v for _, v in data)), [str(sum(v for _, v in data) + R(1, 5)), str(max(v for _, v in data)), str(sum(v for _, v in data) - R(1, 5))], 1, "把各项目的人数相加。"


def stat_cell():
    """每格表示几个。"""
    per = C([2, 5, 10])
    n = R(2, 6)
    if random.random() < 0.5:
        return "在条形统计图中，如果 1 格表示 %d 人，%d 人应画（　）格" % (per, per * n), str(n), [str(n + 1), str(per * n), str(n - 1 if n > 1 else n + 2)], 1, "%d ÷ %d = %d。" % (per * n, per, n)
    half = C([2, 4, 6, 8])
    return "在条形统计图中，1 格表示 %d 人，某一项画了 %d 格半，表示（　）人" % (per, half), str(per * half + per // 2 if per % 2 == 0 else per * half + per // 2), [str(per * half), str(per * (half + 1)), str(per * half + 1)], 2, "%d 格半表示 %d × %d + %d = %d 人。" % (half, per, half, per // 2, per * half + per // 2)


def stat_avg():
    """平均数。"""
    k = R(1, 3)
    if k == 1:
        avg = R(80, 95)
        s4 = avg * 4
        fifth = R(80, 100)
        new = (s4 + fifth) / 5.0
        if new != int(new):
            return None
        new = int(new)
        return "小明前四次数学测验的平均分是 %d 分，第五次考了 %d 分，五次的平均分是（　）分" % (avg, fifth), str(new), [str(avg), str(fifth), str((avg + fifth) // 2)], 2, "总分 %d + %d = %d，再除以 5 得 %d。" % (s4, fifth, s4 + fifth, new)
    if k == 2:
        avg = R(80, 95)
        target = R(avg + 1, avg + 5)
        ans = target * 4 - avg * 3
        if ans > 100:
            return None
        return "小明前三次数学测验的平均分是 %d 分，第四次考（　）分，才能使四次平均分达到 %d 分" % (avg, target), str(ans), [str(target), str(avg + (target - avg) * 3), str(ans + 4)], 2, "四次总分 %d × 4 = %d，前三次总分 %d × 3 = %d，第四次考 %d。" % (target, target * 4, avg, avg * 3, ans)


def stat_read_book():
    """平均每天读多少页。"""
    n = C([3, 4, 5])
    per = R(10, 40)
    return "小华 %d 天共读了 %d 页书，平均每天读（　）页" % (n, per * n), str(per), [str(per + n), str(per - 1 if per > 1 else 2), str(per * n)], 2, "总页数 ÷ 天数 = 平均每天读的页数。"


def stat_infer():
    """看统计图判断。"""
    data = _data(4)
    if not data:
        return None
    big = max(data, key=lambda x: x[1])
    small = min(data, key=lambda x: x[1])
    total = sum(v for _, v in data)
    if big[1] % small[1] == 0 and big[1] // small[1] >= 2:
        k = big[1] // small[1]
        return "四(1)班同学最喜欢的体育项目统计如下：%s。下列说法正确的是（　）" % _table(data), "最喜欢%s的人数是最喜欢%s的 %d 倍" % (big[0], small[0], k), ["最喜欢%s的人数最多" % small[0], "最喜欢%s的比最喜欢%s的少 %d 人" % (big[0], small[0], big[1] - small[1]), "一共调查了 %d 人" % (total + 1)], 2, "%d ÷ %d = %d。" % (big[1], small[1], k)
    d = big[1] - small[1]
    return "四(1)班同学最喜欢的体育项目统计如下：%s。下列说法正确的是（　）" % _table(data), "最喜欢%s的比最喜欢%s的多 %d 人" % (big[0], small[0], d), ["最喜欢%s的人数最少" % big[0], "最喜欢%s的人数最多" % small[0], "一共调查了 %d 人" % (total + 2)], 2, "%d − %d = %d。" % (big[1], small[1], d)


def stat_scale():
    """改变每格表示的数量。"""
    per = C([2, 5])
    v = per * R(4, 10)
    new = C([2, 5, 10])
    if v % new:
        return None
    return "在条形统计图中，用 1 格表示 %d 人时，某一项画了 %d 格。如果改用 1 格表示 %d 人，这一项应画（　）格" % (per, v // per, new), str(v // new), [str(v // per), str(v // per + v // new), str(v)], 3, "这一项表示 %d 人，用 1 格表示 %d 人时，应画 %d ÷ %d = %d 格。" % (v, new, v, new, v // new)


def stat_decide():
    """根据统计结果做决定。"""
    data = _data(4)
    if not data:
        return None
    big = max(data, key=lambda x: x[1])
    return "学校要为四(1)班购买体育器材，下表是同学们最喜欢的项目统计：%s。购买（　）最合适" % _table(data), big[0], [x[0] for x in data if x != big], 2, "喜欢的人数最多的是%s，所以买%s最合适。" % (big[0], big[0])


def stat_compare():
    """两个班比较。"""
    a, b = R(20, 60), R(20, 60)
    if a == b:
        return None
    k = R(1, 2)
    if k == 1:
        return "四(1)班喜欢跳绳的有 %d 人，四(2)班喜欢跳绳的比四(1)班多 %d 人，两个班喜欢跳绳的一共有（　）人" % (a, b), str(a * 2 + b), [str(a + b), str(a + b * 2), str(a * 2)], 2, "四(2)班有 %d + %d = %d 人，两班一共 %d + %d = %d 人。" % (a, b, a + b, a, a + b, a * 2 + b)
    return "四(1)班喜欢跳绳的有 %d 人，四(2)班喜欢跳绳的有 %d 人。四(1)班喜欢跳绳的人数比四(2)班多（　）人" % (max(a, b), min(a, b)), str(abs(a - b)), [str(a + b), str(abs(a - b) + 1), str(max(a, b))], 1, "用减法求相差的人数。"


# ==================== 汇总 ====================

def make():
    """返回按难度的生成函数列表 {"1": [...], "2": [...], "3": [...]}。"""
    g = {1: [], 2: [], 3: []}
    for name in dir(sys.modules[__name__]):
        f = getattr(sys.modules[__name__], name)
        if callable(f) and getattr(f, "__module__", "") == __name__ and not name.startswith("_") and name not in ("make", "ds", "wr", "num_opts", "read_num", "moved_zero_readings", "big_num", "dec_name"):
            try:
                lv = f()[3]
            except Exception:
                continue
            if lv in g:
                g[lv].append(f)
    return {"1": g[1], "2": g[2], "3": g[3]}


import sys  # noqa: E402


