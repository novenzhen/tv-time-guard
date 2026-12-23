# -*- coding: utf-8 -*-
"""数学补充题型：多步推理、常见易错点，用于提高区分度。
每个生成函数返回 (题干, 正确答案, 干扰项列表, 难度, 解析)。"""
import random
from fractions import Fraction as F

from gen_math import fs, num

R = random.randint
C = random.choice


def d3(ans, *cands):
    """三个互不相同、不等于答案的干扰项；不足时用相邻数补。"""
    out = []
    for c in cands:
        if c is not None and c != ans and c not in out:
            out.append(c)
    if isinstance(ans, str):
        return out[:3]
    i = 1
    while len(out) < 3 and i < 40:
        for c in (ans + i, ans - i):
            if c != ans and c not in out and c > 0:
                out.append(c)
        i += 1
    return out[:3]


# ==================== 四年级 ====================

def g4():
    def sum_times():
        b, k = R(3, 15), R(2, 4)
        a = b * k
        return ("甲、乙两个数的和是 %d，甲是乙的 %d 倍，乙是多少？" % (a + b, k), b,
                d3(b, a, (a + b) // k, b + 1), 3,
                "和 ÷（倍数 + 1）= 较小的数：%d ÷ %d = %d。" % (a + b, k + 1, b))

    def diff_times():
        b, k = R(3, 15), R(2, 5)
        diff = b * (k - 1)
        return ("甲比乙多 %d，甲是乙的 %d 倍，乙是多少？" % (diff, k), b,
                d3(b, diff, b * k, diff - b), 3,
                "差 ÷（倍数 − 1）= 较小的数：%d ÷ %d = %d。" % (diff, k - 1, b))

    def restore():
        x, p, m = R(5, 20), R(2, 9), R(2, 5)
        res = (x + p) * m
        return ("一个数加上 %d，再乘 %d，得到 %d。这个数原来是多少？" % (p, m, res), x,
                d3(x, res // m, res // p, x + p), 3,
                "倒推：先算 %d ÷ %d = %d，再减去 %d。" % (res, m, x + p, p))

    def meet():
        v1, v2, t = 10 * R(3, 8), 10 * R(2, 7), R(2, 4)
        ans = (v1 + v2) * t
        return ("甲、乙两人同时从两地相向而行，甲每分钟走 %d 米，乙每分钟走 %d 米，%d 分钟后相遇。两地相距多少米？" % (v1, v2, t), ans,
                d3(ans, v1 * t, v2 * t, (v1 + v2) * (t + 1)), 3,
                "（甲的速度 + 乙的速度）× 相遇时间 = 路程：(%d + %d) × %d = %d。" % (v1, v2, t, ans))

    def length_add():
        w, inc = R(3, 9), R(2, 6)
        return ("一个长方形，如果长增加 %d 厘米，面积就增加 %d 平方厘米。这个长方形的宽是多少厘米？" % (inc, w * inc), w,
                d3(w, inc, w * inc, w + 1), 3,
                "增加的部分是一个长 %d 厘米、宽等于原长方形的宽的长方形。" % inc)

    def mul99():
        a = R(12, 79)
        return ("用简便方法计算：99 × %d = ?" % a, 99 * a,
                d3(99 * a, 100 * a, 98 * a, 99 * a + 90), 2,
                "99 × %d = 100 × %d − %d = %d。" % (a, a, a, 99 * a))

    def distrib():
        a, x, y = C([25, 125, 8, 5]), R(2, 9), R(2, 9)
        return ("用简便方法计算：%d × %d + %d × %d = ?" % (a, x, a, y), a * (x + y),
                d3(a * (x + y), a * x * y, a * x + y, a * (x + y) + a), 2,
                "乘法分配律：a × c + a × b = a ×（c + b）。")

    def quotient_rule():
        q, d, k = R(3, 15), C([4, 6, 8]), C([2, 3, 5, 10])
        return ("已知 %d ÷ %d = %d，那么（%d × %d）÷（%d × %d）= ?" % (q * d, d, q, q * d, k, d, k), q,
                d3(q, q * k, q + k, q * d * k), 2,
                "被除数和除数同时乘相同的数（0 除外），商不变。")

    def floors():
        m, f = R(2, 4), R(4, 8)
        g = f + R(2, 4)
        return ("小明从 1 楼走到 %d 楼用了 %d 分钟。照这样的速度，他从 1 楼走到 %d 楼需要多少分钟？" % (f, m * (f - 1), g), m * (g - 1),
                d3(m * (g - 1), m * g, m * (g - 1) - m, m * (g + 1)), 3,
                "楼层数要减 1：走的层数 = 楼层 − 1。")

    def weekday():
        names = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        s, days = R(0, 6), R(8, 60)
        ans = names[(s + days) % 7]
        return ("今天是%s，再过 %d 天是星期几？" % (names[s], days), ans,
                [names[(s + days + 1) % 7], names[(s + days - 1) % 7], names[(s + days + 2) % 7]], 3,
                "每 7 天一循环，用 %d ÷ 7 的余数来推算。" % days)

    def cycle_color():
        colors = ["红", "黄", "蓝", "绿"]
        k = C([3, 4])
        seq = colors[:k]
        n = R(8, 40)
        ans = seq[(n - 1) % k]
        return ("一些气球按「%s」的顺序重复排列，第 %d 个气球是什么颜色？" % ("、".join(seq), n), ans,
                ([c for c in colors if c not in seq] + [x for x in seq if x != ans] + d3(ans, seq[n % k], seq[(n + 1) % k], seq[0]))[:3], 3,
                "每 %d 个一组循环，用 %d ÷ %d 的余数来判断。" % (k, n, k))

    def shopping():
        p, n = R(3, 12), R(3, 9)
        total = p * n
        pay = (total // 10 + 1 + R(0, 2)) * 10
        return ("每本笔记本 %d 元，小明买了 %d 本，付给售货员 %d 元，应找回多少元？" % (p, n, pay), pay - total,
                d3(pay - total, pay - p, pay - (p + n), pay - total + 10), 2,
                "先求总价：%d × %d = %d，再用付的钱减去总价。" % (p, n, total))

    def avg_four():
        m = R(5, 20)
        n = m + R(0, max(0, (m - 1) // 3))
        if 4 * m - 3 * n <= 0:
            return None
        return ("四个数的平均数是 %d，其中前三个数的平均数是 %d，第四个数是多少？" % (m, n), 4 * m - 3 * n,
                d3(4 * m - 3 * n, m, 4 * m - 2 * n, 4 * m - 3 * n + m), 3,
                "四个数的和是 %d，前三个数的和是 %d，相减就是第四个数。" % (4 * m, 3 * n))

    def drawer():
        k = R(2, 5)
        return ("口袋里有 %d 种颜色的球各 10 个，至少摸出多少个球，才能保证有两个球颜色相同？" % k, k + 1,
                d3(k + 1, k, k + 2, 2 * k), 3,
                "最坏情况是每种颜色各摸到 1 个（共 %d 个），再摸 1 个一定有同色的。" % k)

    def estimate():
        a, b = 100 * R(2, 9), 10 * R(2, 9)
        real_a, real_b = a + R(1, 49), b + R(1, 4)
        return ("估算：%d × %d 的积大约是多少？" % (real_a, real_b), a * b,
                d3(a * b, a * b * 10, a * (b + 10), (a + 100) * b), 2,
                "把 %d 看成 %d，%d 看成 %d，再相乘。" % (real_a, a, real_b, b))

    def puzzle():
        o, d = R(3, 12), 2 * R(1, 6)
        return ("△ + ○ = %d，△ − ○ = %d，○ = ?" % (2 * o + d, d), o,
                d3(o, o + d, 2 * o, o + d // 2), 3,
                "两数相加减：（和 − 差）÷ 2 = 较小的数。")

    def rem_max():
        b = R(3, 9)
        return ("□ ÷ %d = 12 …… △，余数最大是？" % b, b - 1,
                d3(b - 1, b, b + 1, 12), 2, "余数要比除数小，最大是除数减 1。")

    def div_min():
        r = R(1, 6)
        return ("□ ÷ △ = 8 …… %d，除数最小是？" % r, r + 1,
                d3(r + 1, r, r + 2, 8), 2, "余数要比除数小，所以除数最小是余数加 1。")

    def tri_kind():
        a, b = R(30, 70), R(30, 70)
        s = a + b
        if s == 90:
            kind = "直角三角形"
        elif s < 90:
            kind = "钝角三角形"
        else:
            kind = "锐角三角形"
        return ("一个三角形的两个内角分别是 %d° 和 %d°，按角分类，这是一个（　）" % (a, b), kind,
                [x for x in ("直角三角形", "钝角三角形", "锐角三角形", "等腰三角形") if x != kind], 3,
                "两个角的和是 %d°，第三个角是 %d°。" % (s, 180 - s))

    def min_round():
        m = R(10, 99)
        return ("一个数省略万位后面的尾数约是 %d 万，这个数最小是多少？" % m, m * 10000 + 5000,
                d3(m * 10000 + 5000, m * 10000 + 9999, m * 10000, m * 10000 + 4999), 3,
                "要「五入」才进位，千位上最小是 5，其余各位都是 0。")

    def rope():
        n, m = R(3, 8), R(2, 9)
        return ("一根绳子剪了 %d 次，剪成的每段长 %d 米，这根绳子原来长多少米？" % (n, m), (n + 1) * m,
                d3((n + 1) * m, n * m, (n + 1) * m - m, (n + 2) * m), 2,
                "剪 %d 次得到 %d 段。" % (n, n + 1))

    return [sum_times, diff_times, restore, meet, length_add, mul99, distrib, quotient_rule, floors, weekday,
            cycle_color, shopping, avg_four, drawer, estimate, puzzle, rem_max, div_min, tri_kind, min_round, rope]


# ==================== 五年级 ====================

def g5():
    def eq_app():
        p, k = R(4, 15), R(2, 4)
        r = R(1, p - 1)
        return ("果园里有梨树 %d 棵，比桃树棵数的 %d 倍多 %d 棵。桃树有多少棵？" % (k * p + r, k, r), p,
                d3(p, (k * p + r) // k, k * p + r - k, p + 1), 3,
                "（梨树棵数 − %d）÷ %d = 桃树棵数。" % (r, k))

    def l_shape():
        a, b = R(6, 12), R(5, 10)
        c = R(2, min(a, b) - 1)
        ans = a * b - c * c
        return ("一个长 %d 厘米、宽 %d 厘米的长方形，从一个角剪去一个边长 %d 厘米的正方形，剩下图形的面积是多少平方厘米？" % (a, b, c), ans,
                d3(ans, a * b, a * b - 2 * c * c, a * b - c * c + c), 3,
                "用长方形面积减去正方形面积：%d × %d − %d × %d。" % (a, b, c, c))

    def frac_cmp():
        pairs = [(2, 3), (3, 4), (2, 5), (3, 5), (4, 5), (2, 7), (3, 8)]
        b1, b2 = C(pairs)
        a, c = R(1, b1 - 1), R(1, b2 - 1)
        f1, f2 = F(a, b1), F(c, b2)
        if f1 == f2:
            return None
        big = fs(a, b1) if f1 > f2 else fs(c, b2)
        small = fs(c, b2) if f1 > f2 else fs(a, b1)
        return ("比较大小：%s 和 %s，哪个大？" % (fs(a, b1), fs(c, b2)), big,
                [small, "一样大", "无法比较"], 3,
                "异分母分数先通分再比较。")

    def water_rise():
        s, h = 5 * R(4, 12), R(1, 3)
        return ("一个长方体容器的底面积是 %d 平方厘米，把一块体积 %d 立方厘米的石头完全浸没在水中，水面会上升多少厘米？" % (s, s * h), h,
                d3(h, s, s * h, h + 1), 3,
                "上升部分的水的体积等于石头的体积：%d ÷ %d = %d。" % (s * h, s, h))

    def surplus():
        p, a = R(4, 10), R(2, 5)
        b = a + R(1, 3)
        m = R(1, p - 1)
        n = p * (b - a) - m
        if n <= 0:
            return None
        return ("把一些苹果分给小朋友，每人分 %d 个则多 %d 个，每人分 %d 个则少 %d 个。一共有多少个苹果？" % (a, m, b, n), p * a + m,
                d3(p * a + m, p * a, p * b - n + b, p * a + b), 3,
                "两次分法相差（%d + %d）个，每人相差（%d − %d）个，先求出人数。" % (m, n, b, a))

    def repeat_dec():
        q, ans = C([(3, "0.333…"), (6, "0.1666…"), (7, "0.142857142857…"), (9, "0.111…"), (11, "0.0909…")])
        return ("1 ÷ %d 的商是（　）" % q, ans,
                d3(ans, "0.33", "0.3", "1/%d" % q), 2, "除不尽时商是循环小数，小数部分会依次不断重复出现。")

    def count_factors():
        n, cnt = C([(12, 6), (16, 5), (18, 6), (20, 6), (30, 8), (36, 9), (48, 10), (24, 8), (60, 12), (10, 4), (28, 6), (15, 4), (100, 9)])
        return ("%d 的因数一共有多少个？" % n, cnt, d3(cnt, cnt - 1, cnt + 1, 2 * cnt), 2, "成对地找因数，注意不要漏掉 1 和它本身。")

    def gcd_cut():
        g, (m, n) = R(2, 5), C([(2, 3), (3, 4), (2, 5), (3, 5), (1, 3), (2, 7), (4, 5), (1, 2), (1, 5)])
        return ("把一张长 %d 厘米、宽 %d 厘米的长方形纸剪成同样大小的正方形，正好剪完没有剩余。正方形的边长最大是多少厘米？" % (g * m, g * n), g,
                d3(g, g * m, g * n, g + 1), 3, "正方形的边长是长和宽的公因数，最大就是最大公因数。")

    def lcm_app():
        a, b, m = C([(4, 6, 12), (6, 8, 24), (3, 4, 12), (5, 8, 40), (6, 9, 18), (4, 10, 20), (8, 12, 24), (10, 15, 30)])
        return ("甲每 %d 天去一次图书馆，乙每 %d 天去一次图书馆。今天他们恰好都去了，至少再过多少天他们又会同一天去？" % (a, b), m,
                d3(m, a * b, a + b, m * 2), 3, "求 %d 和 %d 的最小公倍数。" % (a, b))

    def spider():
        n, c = R(5, 12), 0
        c = R(1, n - 1)
        return ("蜘蛛和螃蟹一共有 %d 只，一共有 %d 条腿。螃蟹有多少只？" % (n, 8 * n + 2 * c), c,
                d3(c, n - c, n, c + 1), 3,
                "假设全是蜘蛛：(%d − %d × 8) ÷（10 − 8）= 螃蟹的只数。" % (8 * n + 2 * c, n))

    def electricity():
        p, a = C([0.55, 0.52, 0.6, 0.8, 0.45]), R(20, 120)
        return ("每千瓦时电 %s 元，小明家上个月用电 %d 千瓦时，应付电费多少元？" % (num(p), a), num(p * a),
                d3(num(p * a), num(p + a), num(p * a * 10), num(p * a + 1)), 2, "总价 = 单价 × 数量。")

    def glue():
        a = R(2, 6)
        return ("把两个棱长 %d 厘米的正方体拼成一个长方体，表面积比原来两个正方体的表面积之和减少了多少平方厘米？" % a, 2 * a * a,
                d3(2 * a * a, a * a, 6 * a * a, 4 * a * a), 2, "拼在一起后，两个面重合，不再属于表面。")

    def poss_frac():
        r, b = R(2, 5), R(1, 4)
        v = F(r, r + b)
        ans = str(v.numerator) if v.denominator == 1 else "%d/%d" % (v.numerator, v.denominator)
        other = F(b, r + b)
        return ("袋中有 %d 个红球和 %d 个蓝球，任意摸一个，摸到红球的可能性是几分之几？" % (r, b), ans,
                ["%d/%d" % (other.numerator, other.denominator), fs(r, b), fs(r + b, r), fs(r, r + b)], 3,
                "红球个数 ÷ 球的总个数，结果要化成最简分数。")

    def letter_back():
        n = R(2, 4)
        return ("每支铅笔 x 元，小明买了 %d 支，付了 10 元，应找回多少元？" % n, "（10 − %dx）元" % n,
                d3("（10 − %dx）元" % n, "%d（10 − x）元" % n, "（10 + %dx）元" % n, "（10 − x）元"), 2,
                "先用含字母的式子表示总价，再用 10 减去总价。")

    def mixed_num():
        d, k, r = C([2, 3, 4, 5]), R(2, 5), 0
        r = R(1, d - 1)
        return ("把 %s 化成带分数是？" % fs(d * k + r, d), "%d又%s" % (k, fs(r, d)),
                d3("%d又%s" % (k, fs(r, d)), "%d又%s" % (k, fs(d - r, d)), "%d又%s" % (k + 1, fs(r, d)), fs(d * k + r, d), "%d又%s" % (k, fs(r, d + 1))), 2,
                "%d ÷ %d = %d 余 %d，商是整数部分，余数是分子。" % (d * k + r, d, k, r))

    def move_point():
        x, y, d = R(1, 6), R(1, 6), R(1, 4)
        right = R(0, 1) == 1
        ans = (x + d, y) if right else (x, y + d)
        wrongs = {(x, y + d), (y + d, x), (x + d, y + d), (x + d, y + 1), (x, y), (x + 1, y)}
        wrongs.discard(ans)
        return ("点 A 的位置用数对表示是（%d, %d），把它向%s平移 %d 格后的位置是？" % (x, y, "右" if right else "上", d), "(%d, %d)" % ans,
                ["(%d, %d)" % w for w in sorted(wrongs)], 3, "向右平移改变的是列数（第一个数），向上平移改变的是行数（第二个数）。")

    def chase():
        gap = 10 * R(2, 8)
        v1, v2 = 10 * R(4, 8), 10 * R(1, 3)
        if gap % (v1 - v2):
            return None
        t = gap // (v1 - v2)
        if t > 6:
            return None
        return ("甲、乙两人相距 %d 米，甲在后，乙在前。甲每分钟走 %d 米，乙每分钟走 %d 米，甲几分钟追上乙？" % (gap, v1, v2), t,
                d3(t, gap // v1, max(1, gap // v2), t + 1), 3, "追及时间 = 路程差 ÷ 速度差：%d ÷（%d − %d）。" % (gap, v1, v2))

    return [eq_app, l_shape, frac_cmp, water_rise, surplus, repeat_dec, count_factors, gcd_cut, lcm_app, spider, electricity,
            glue, poss_frac, letter_back, mixed_num, move_point, chase]


# ==================== 六年级 ====================

def g6():
    def frac_steps():
        d1, d2, k = C([2, 3, 4, 5]), C([2, 3, 4]), R(10, 40)
        m = d1 * d2 * k
        first, second = m // d1, (m - m // d1) // d2
        return ("一本书共 %d 页，第一天看了全书的 %s，第二天看了余下的 %s，第二天看了多少页？" % (m, fs(1, d1), fs(1, d2)), second,
                d3(second, m // d2, first, m // d1 + m // d2), 3,
                "先求第一天看的页数，再用总页数减去它得到余下的页数，最后求余下的 %s。" % fs(1, d2))

    def three_way():
        total, (a, b, c) = C([(60, (2, 3, 5)), (90, (4, 5, 9)), (120, (3, 4, 5)), (96, (2, 3, 7)), (140, (3, 4, 7)), (100, (1, 3, 6)), (84, (2, 3, 5)), (150, (2, 3, 5))])
        v = total * c // (a + b + c)
        return ("把 %d 按 %d : %d : %d 分配，最多的部分是多少？" % (total, a, b, c), v,
                d3(v, total // (a + b + c), total * b // (a + b + c), v + total // (a + b + c)), 3,
                "先求总份数 %d，再用总数乘最多的部分占的份数。" % (a + b + c))

    def half_circle():
        r = R(2, 6)
        return ("一个半圆的半径是 %d 厘米，它的周长是多少厘米？（π 取 3.14）" % r, num(5.14 * r),
                d3(num(5.14 * r), num(3.14 * r), num(6.28 * r), num(5.14 * r + 2 * r)), 3,
                "半圆的周长 = 圆周长的一半 + 直径 = πr + 2r。")

    def track():
        d, l = 10 * R(1, 4), R(20, 60)
        ans = 3.14 * d + 2 * l
        return ("一个运动场的跑道由两个半圆和两条长 %d 米的直道组成，半圆的直径是 %d 米。沿跑道跑一圈是多少米？（π 取 3.14）" % (l, d), num(ans),
                [num(3.14 * d + l), num(6.28 * d + 2 * l), num(2 * l)], 3,
                "两个半圆合成一个整圆，周长是 πd，再加上两条直道。")

    def cut_cone_cyl():
        r, h = R(2, 5), R(3, 9)
        return ("把一个底面半径 %d 厘米、高 %d 厘米的圆柱沿底面直径切成两半，表面积比原来增加了多少平方厘米？" % (r, h), 4 * r * h,
                d3(4 * r * h, 2 * r * h, r * h, 6 * r * h), 3, "切开后增加了两个完全相同的长方形面，每个面的长和宽分别是直径和高。")

    def disc_twice():
        p = 100 * R(2, 9)
        k1, r1, k2, r2 = C([("八折", 80, "九折", 90), ("九折", 90, "九折", 90), ("八五折", 85, "八折", 80), ("七五折", 75, "八折", 80)])
        rate = r1 * r2 // 100
        ans = p * rate // 100
        return ("一件商品原价 %d 元，先打%s，在此基础上再打%s，现价是多少元？" % (p, k1, k2), ans,
                d3(ans, p * r1 // 100, p * (100 - rate) // 100, ans + p // 10), 3,
                "第二次打折是在第一次打折后的价格上计算的：%d × %d%% × %d%% = %d 元。" % (p, r1, r2, ans))

    def work_leave():
        a, b, c = C([(10, 15, 4), (12, 24, 4), (6, 12, 2), (10, 20, 4), (15, 30, 5), (12, 18, 4), (5, 10, 2), (6, 9, 2)])
        ans = int((F(1) - F(c, a)) * b)
        return ("一项工程，甲队单独做 %d 天完成，乙队单独做 %d 天完成。甲队先做 %d 天后离开，剩下的由乙队完成，乙队还要做多少天？" % (a, b, c), ans,
                d3(ans, b - c, b, ans + c), 3,
                "先求甲做了这项工程的 %s，剩下 %s，再乘乙单独做需要的天数。" % (fs(c, a), fs(a - c, a)))

    def profit():
        cost, price, name, rate = C([(80, 120, "八折", 80), (60, 100, "八折", 80), (100, 160, "八五折", 85), (50, 80, "七五折", 75),
                                     (120, 200, "七折", 70), (200, 300, "九折", 90), (40, 60, "九折", 90)])
        v = price * rate // 100 - cost
        return ("一件商品进价 %d 元，标价 %d 元，按%s出售后仍可获利多少元？" % (cost, price, name), v,
                d3(v, price - cost, price * rate // 100, v + cost), 3, "先求现价，再用现价减去进价。")

    def neg_add():
        a, b = R(1, 5), 0
        b = R(a + 2, 10)
        return ("比 −%d 大 %d 的数是多少？" % (a, b), str(b - a),
                d3(str(b - a), str(a + b), "−" + str(b - a), str(b)), 3, "从 −%d 开始向右数 %d 个单位。" % (a, b))

    def neg_diff():
        a, b = R(4, 9), R(1, 3)
        return ("−%d 比 −%d 小多少？" % (a, b), str(a - b),
                d3(str(a - b), str(a + b), "−" + str(a - b), str(a)), 3, "两个负数的差可以通过它们到 0 的距离来算：%d − %d。" % (a, b))

    def shape_sum():
        k = R(2, 4)
        v = F(2 ** k - 1, 2 ** k)
        return ("1/2 + 1/4 + 1/8 + … + 1/%d = ?" % 2 ** k, "%d/%d" % (v.numerator, v.denominator),
                d3("%d/%d" % (v.numerator, v.denominator), "1/%d" % 2 ** k, "%d/%d" % (v.numerator, v.denominator - 1), "1"), 3,
                "每次加的数都是前一个数的一半，和总是比 1 少最后加的那个数。")

    def scale_area():
        s, (scale, per) = R(2, 9), C([(1000, 100), (100, 1), (500, 25), (200, 4)])
        return ("一块长方形菜地画在比例尺是 1:%d 的图纸上，图上面积是 %d 平方厘米。这块菜地的实际面积是多少平方米？" % (scale, s), s * per,
                d3(s * per, s * scale, s * scale // 100, s * per * 10), 3,
                "图上 1 平方厘米相当于实际 %d 平方米。" % per)

    def time_ratio():
        a, b = C([(3, 4), (2, 5), (5, 4), (4, 5), (2, 3), (3, 5), (5, 7), (4, 7)])
        return ("甲、乙两车行同一段路，速度比是 %d:%d，所用的时间比是？" % (a, b), "%d:%d" % (b, a),
                d3("%d:%d" % (b, a), "%d:%d" % (a, b), "%d:%d" % (a * b, 1), "%d:%d" % (a + b, b)), 3,
                "路程一定时，时间比等于速度比的反比。")

    def cards():
        n = C([2, 3, 4])
        return ("一副扑克牌（去掉大小王）至少抽出多少张，才能保证有 %d 张花色相同？" % n, (n - 1) * 4 + 1,
                d3((n - 1) * 4 + 1, n * 4, n * 4 + 1, (n - 1) * 4), 3,
                "最坏情况是每种花色各抽到 %d 张，再抽 1 张一定符合要求。" % (n - 1))

    def radius_scale():
        k = C([2, 3, 4, 5])
        if R(0, 1):
            return ("一个圆的半径扩大到原来的 %d 倍，周长扩大到原来的几倍？" % k, str(k),
                    d3(str(k), str(k * k), str(2 * k), str(k + 1), "1"), 3, "周长与半径成正比。")
        return ("一个圆的半径扩大到原来的 %d 倍，面积扩大到原来的几倍？" % k, str(k * k),
                d3(str(k * k), str(k), str(2 * k), str(2 * k * k), "1"), 3, "面积与半径的平方成正比。")

    def more_less():
        a, b = R(1, 4), R(2, 5)
        if a >= b:
            return None
        v = F(a, a + b)
        return ("甲数比乙数多 %s，乙数比甲数少几分之几？" % fs(a, b), "%d/%d" % (v.numerator, v.denominator),
                d3("%d/%d" % (v.numerator, v.denominator), fs(a, b), fs(b, a + b), fs(a + 1, a + b), fs(a, b - 1)), 3,
                "设乙数为 %d，甲数就是 %d，再用相差的数除以甲数。" % (b, a + b))

    def cyl_cone():
        c = R(2, 9)
        return ("一个圆柱和一个圆锥等底等高，它们的体积一共是 %d 立方厘米。圆锥的体积是多少立方厘米？" % (4 * c), c,
                d3(c, 3 * c, 4 * c, 2 * c), 3, "等底等高时，圆柱体积是圆锥的 3 倍，合起来是 4 份。")

    return [frac_steps, three_way, half_circle, track, cut_cone_cyl, disc_twice, work_leave, profit, neg_add, neg_diff,
            shape_sum, scale_area, time_ratio, cards, radius_scale, more_less, cyl_cone]
