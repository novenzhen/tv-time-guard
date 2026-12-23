# -*- coding: utf-8 -*-
"""英语补充题型：难度略高于基础题，侧重拼写规则、语法运用和辨错。
make(data) 返回 {难度: [生成函数...]}，生成函数返回 (题干, 正确答案, 干扰项, 难度, 解析)。"""
import random

R = random.randint
C = random.choice
S = random.sample

PLURALS = [("child", "children", "childs", "childes", "childrens"), ("foot", "feet", "foots", "feets", "footes"),
           ("tooth", "teeth", "tooths", "toothes", "teeths"), ("mouse", "mice", "mouses", "mices", "meese"),
           ("man", "men", "mans", "mens", "manes"), ("woman", "women", "womans", "womens", "womans"),
           ("box", "boxes", "boxs", "boxies", "box"), ("bus", "buses", "buss", "busies", "bus"),
           ("leaf", "leaves", "leafs", "leafes", "leafies"), ("knife", "knives", "knifes", "knifies", "knife"),
           ("potato", "potatoes", "potatos", "potatoes", "potato"), ("sheep", "sheep", "sheeps", "sheepes", "sheep"),
           ("photo", "photos", "photoes", "photoies", "photo"), ("baby", "babies", "babys", "babyes", "baby"),
           ("story", "stories", "storys", "storyes", "storys"), ("boy", "boys", "boies", "boyes", "boys"),
           ("tomato", "tomatoes", "tomatos", "tomato", "tomatos"), ("fish", "fish", "fishes", "fishs", "fish")]

ADJ = [("tall", "taller", "the tallest"), ("big", "bigger", "the biggest"), ("heavy", "heavier", "the heaviest"),
       ("good", "better", "the best"), ("expensive", "more expensive", "the most expensive"),
       ("beautiful", "more beautiful", "the most beautiful"), ("thin", "thinner", "the thinnest"),
       ("hot", "hotter", "the hottest"), ("easy", "easier", "the easiest"), ("bad", "worse", "the worst"),
       ("far", "further", "the furthest"), ("busy", "busier", "the busiest"), ("large", "larger", "the largest"),
       ("happy", "happier", "the happiest"), ("many", "more", "the most"), ("little", "less", "the least")]

PRON = [("I", "me", "my", "mine"), ("you", "you", "your", "yours"), ("he", "him", "his", "his"),
        ("she", "her", "her", "hers"), ("we", "us", "our", "ours"), ("they", "them", "their", "theirs")]

SYN = [("big", "large"), ("small", "little"), ("begin", "start"), ("beautiful", "pretty"), ("quick", "fast"),
       ("happy", "glad"), ("like", "enjoy"), ("shop", "store"), ("film", "movie"), ("high", "tall"),
       ("ill", "sick"), ("difficult", "hard"), ("bright", "clever")]

ANT = [("hot", "cold"), ("big", "small"), ("expensive", "cheap"), ("heavy", "light"), ("fast", "slow"),
       ("tall", "short"), ("new", "old"), ("young", "old"), ("happy", "sad"), ("long", "short"), ("early", "late"),
       ("strong", "weak"), ("full", "empty"), ("open", "closed"), ("dirty", "clean"), ("wet", "dry"), ("fat", "thin")]

PHRASES = [("listen", "to", "听音乐要说 listen to music", ["at", "for", "of"]),
           ("good", "at", "擅长做某事：be good at", ["in", "on", "for"]),
           ("interested", "in", "对……感兴趣：be interested in", ["at", "on", "to"]),
           ("on", "time", "准时：on time", ["in", "at", "for"]),
           ("on", "foot", "步行：on foot", ["by", "in", "with"]),
           ("look", "for", "寻找：look for", ["at", "after", "of"]),
           ("look", "after", "照顾：look after", ["for", "at", "up"]),
           ("get", "up", "起床：get up", ["on", "in", "out"]),
           ("by", "bus", "乘公共汽车：by bus", ["on", "in", "with"]),
           ("at", "the weekend", "在周末：at the weekend", ["in", "on", "for"]),
           ("talk", "about", "谈论：talk about", ["of", "for", "to"]),
           ("be", "proud of", "为……骄傲：be proud of", ["proud on", "proud in", "proud at"])]

CORRECT = [("There is a book on the desk.", ["There are a book on the desk.", "There has a book on the desk.", "There have a book on the desk."]),
           ("Does he like playing football?", ["Does he likes playing football?", "Do he like playing football?", "Is he like playing football?"]),
           ("She went to Beijing by plane last week.", ["She goes to Beijing by plane last week.", "She goed to Beijing by plane last week.", "She go to Beijing by plane last week."]),
           ("I'm taller than my sister.", ["I'm taller then my sister.", "I'm more taller than my sister.", "I'm tallest than my sister."]),
           ("How much is the T-shirt?", ["How many is the T-shirt?", "How much are the T-shirt?", "What much is the T-shirt?"]),
           ("He doesn't like fish.", ["He don't like fish.", "He doesn't likes fish.", "He not like fish."]),
           ("Where did you go yesterday?", ["Where did you went yesterday?", "Where do you went yesterday?", "Where you went yesterday?"]),
           ("It's time to go to school.", ["It's time for go to school.", "It's time go to school.", "Its time to go to school."]),
           ("There are many sheep on the farm.", ["There are many sheeps on the farm.", "There is many sheep on the farm.", "There has many sheep on the farm."]),
           ("She is good at dancing.", ["She is good at dance.", "She good at dancing.", "She is good in dancing."]),
           ("We had a good time last Sunday.", ["We have a good time last Sunday.", "We had a good time last Sunday.", "We has a good time last Sunday."]),
           ("Would you like some tea?", ["Do you like some tea?", "Would you like any tea?", "Are you like some tea?"])]

VOWELS = "aeiou"


def _misspell(word):
    """生成三个拼写错误的选项。"""
    out = []
    for i, ch in enumerate(word):
        if ch in VOWELS:
            for v in VOWELS:
                if v != ch:
                    out.append(word[:i] + v + word[i + 1:])
            break
    if len(word) > 3:
        mid = len(word) // 2
        out.append(word[:mid] + word[mid] + word[mid:])  # 双写中间字母
    if len(word) > 4:
        out.append(word[:-1])  # 少写最后一个字母
    out.append(word.replace("ea", "ee") if "ea" in word else word + "e")
    res = []
    for x in out:
        if x != word and x not in res:
            res.append(x)
    return res[:3]


def make(data):
    W, V = data["words"], data["verbs"]
    zhmap = dict(W)

    def pick_other(table, idx, correct, n=3):
        out = []
        for row in S(table, len(table)):
            v = row[idx]
            if v != correct and v not in out:
                out.append(v)
        return out[:n]

    # ---------- 中级 ----------

    def past_form():
        v = C([x for x in V if x[3] != x[0] + "ed"])
        bad = v[0] + "ed"
        wrongs = [bad] + pick_other(V, 3, v[3], 3)
        wrongs = [x for x in wrongs if x != v[3]]
        return ("%s 的过去式是？" % v[0], v[3], wrongs[:3], 2, "%s 是不规则动词，过去式是 %s。" % (v[0], v[3]))

    def plural():
        row = C(PLURALS)
        return ("%s 的复数形式是？" % row[0], row[1], [x for x in row[2:] if x != row[1]][:3], 2,
                "%s 的复数是 %s，要注意不规则变化。" % (row[0], row[1]))

    def antonym():
        a, b = C(ANT)
        if R(0, 1):
            a, b = b, a
        return ("与 %s 意思相反的词是？" % a, b, [x for x in S([p[0] for p in ANT] + [p[1] for p in ANT], 6) if x not in (a, b)][:3], 2,
                "%s 的反义词是 %s。" % (a, b))

    def phrase():
        first, second, exp, wr = C(PHRASES)
        return ("%s ____ %s（填入合适的词）" % (first, second), second, wr, 2, exp + "。")

    def time_expr():
        m, h = C([5, 10, 15, 20, 25, 30, 35, 40, 45]), R(1, 11)
        if m == 30:
            zh, en = "%d 点半" % h, "half past %d" % h
        elif m == 15:
            zh, en = "%d 点 15 分" % h, "a quarter past %d" % h
        elif m == 45:
            zh, en = "%d 点 45 分" % h, "a quarter to %d" % (h + 1)
        elif m < 30:
            zh, en = "%d 点 %d 分" % (h, m), "%d past %d" % (m, h)
        else:
            zh, en = "%d 点 %d 分" % (h, m), "%d to %d" % (60 - m, h + 1)
        wrongs = ["%d past %d" % (m, h), "%d to %d" % (60 - m, h), "half past %d" % h]
        return ("「%s」用英语怎么说？" % zh, en, [x for x in wrongs if x != en][:3], 2,
                "past 表示「过」，to 表示「差」，一刻钟用 a quarter。")

    def how_q():
        q, a, wr, exp = C([("____ is the Great Wall? It's about six thousand kilometres long.", "How long", "问长度用 How long"),
                           ("____ is the Yellow River? It's about five thousand four hundred kilometres long.", "How long", "问长度用 How long"),
                           ("____ is your best friend? She is twelve.", "How old", "问年龄用 How old"),
                           ("____ is the tree? It's about ten metres tall.", "How tall", "问高度用 How tall"),
                           ("____ is the bridge? It's about two kilometres long.", "How long", "问长度用 How long"),
                           ("____ books do you have? About twenty.", "How many", "可数名词用 How many"),
                           ("____ water do you drink every day?", "How much", "不可数名词用 How much"),
                           ("____ is the T-shirt? It's fifty yuan.", "How much", "问价格用 How much"),
                           ("____ do you play basketball? Twice a week.", "How often", "问频率用 How often")])
        others = [x for x in ("How long", "How old", "How tall", "How many", "How much", "How often", "How big") if x != a]
        return (q, a, others[:3], 2, exp + "。")

    def syn():
        a, b = C(SYN)
        if R(0, 1):
            a, b = b, a
        return ("与 %s 意思相近的词是？" % a, b, [x for x in S([p[0] for p in SYN] + [p[1] for p in SYN], 6) if x not in (a, b)][:3], 2,
                "%s 和 %s 意思相近。" % (a, b))

    # ---------- 高级 ----------

    def ing_rule():
        v = C([x for x in V if x[2] != x[0] + "ing"])
        bad = v[0] + "ing"
        wrongs = [bad] + pick_other(V, 2, v[2], 3)
        wrongs = [x for x in wrongs if x != v[2]]
        if len(wrongs) < 3:
            return None
        return ("%s 的现在分词是？" % v[0], v[2], wrongs[:3], 3,
                "以重读闭音节结尾且末尾只有一个辅音字母的，要双写这个辅音字母再加 -ing；以不发音的 e 结尾的，去 e 再加 -ing。")

    def comp():
        adj, comp_, sup = C(ADJ)
        if R(0, 1):
            return ("%s 的比较级是？" % adj, comp_, [sup] + pick_other(ADJ, 1, comp_, 2)[:2], 3,
                    "多音节形容词在前面加 more 构成比较级，单音节一般在后面加 -er。")
        return ("%s 的最高级是？" % adj, sup, [comp_] + pick_other(ADJ, 2, sup, 2)[:2], 3,
               "多音节形容词在前面加 the most 构成最高级，单音节一般在后面加 -est。")

    def comp_sent():
        adj, comp_, sup = C(ADJ)
        if R(0, 1):
            q = "This bag is ____ than that one.（填 %s 的适当形式）" % adj
            return (q, comp_, [adj, sup, "more " + adj if comp_ != "more " + adj else "most " + adj], 3, "两者比较用比较级，后面常与 than 连用。")
        q = "The blue whale is ____ animal in the world.（填 %s 的适当形式）" % adj
        return (q, sup, [adj, comp_, "more " + adj if sup != "more " + adj else "most " + adj], 3, "三者或三者以上比较用最高级，前面要加 the。")

    def pron():
        row = C(PRON)
        kind = C([("宾格", 1), ("形容词性物主代词", 2), ("名词性物主代词", 3)])
        table = [(r[0], r[kind[1]]) for r in PRON]
        return ("%s 的%s是？" % (row[0], kind[0]), row[kind[1]],
                [x for x in pick_other(PRON, kind[1], row[kind[1]], 4) if x != row[kind[1]]][:3], 3,
                "%s 的%s是 %s。" % (row[0], kind[0], row[kind[1]]))

    def pron_sent():
        kind = C([("宾格", 1), ("形容词性物主代词", 2)])
        row = C([r for r in PRON if r[0] != "you"] or PRON)
        if kind[1] == 1:
            q = "The book is for ____.（填 %s 的适当形式）" % row[0]
            return (q, row[1], [row[0], row[2], row[3]], 3, "介词后面的人称代词要用宾格。")
        q = "This is not ____ book.（填 %s 的适当形式）" % row[0]
        return (q, row[2], [row[0], row[1], row[3]], 3, "名词前面要用形容词性物主代词。")

    def tense():
        v = C(V)
        kind = C(["look", "every", "last", "will", "listen"])
        if kind == "look":
            return ("Look! The boy ____ %s now." % v[4], "is " + v[2], [v[0], v[1], "is " + v[3]], 3, "Look! 表示动作正在进行，用现在进行时。")
        if kind == "listen":
            return ("Listen! Someone ____ in the next room.", "is singing", ["sings", "sang", "sing"], 3, "Listen! 表示动作正在进行，用现在进行时。")
        if kind == "every":
            return ("My sister ____ %s every day." % v[4], v[1], [v[0], v[2], v[3]], 3, "every day 表示一般现在时，主语是第三人称单数，动词用三单形式。")
        if kind == "last":
            return ("They ____ %s last Sunday." % v[4], v[3], [v[0], v[1], v[2]], 3, "last Sunday 表示过去，动词用过去式。")
        return ("We ____ %s tomorrow." % v[4], "will " + v[0], [v[3], v[1], "will " + v[2]], 3, "tomorrow 表示将来，用 will 加动词原形。")

    def correct():
        ok, wrongs = C(CORRECT)
        return ("下面哪个句子是正确的？", ok, list(wrongs), 3, "正确的句子是：%s" % ok)

    def spell():
        e, z = C(W)
        if len(e) < 5 or " " in e:
            return None
        wrongs = _misspell(e)
        if len(wrongs) < 3:
            return None
        return ("「%s」的正确拼写是？" % z, e, wrongs[:3], 3, "注意元音字母和容易写错的字母组合。")

    return {"2": [past_form, plural, antonym, phrase, time_expr, how_q, syn],
            "3": [ing_rule, comp, comp_sent, pron, pron_sent, tense, correct, spell]}


EXTRA = {
    4: {
        "words": "holiday 假期 | picnic 野餐 | zoo 动物园 | because 因为 | why 为什么 | so 所以 | but 但是 | everything 一切 | hear 听见 | see 看见"
                 " | tell 告诉 | speak 说 | live 居住 | capital 首都 | city 城市 | walk 步行 | visit 参观 | famous 著名的 | long 长的 | wide 宽阔的"
                 " | yesterday 昨天 | tomorrow 明天 | was 是 | were 是 | had 有 | went 去 | took 拿 | ate 吃 | bought 买 | lonely 孤独的 | kind 友好的"
                 " | tired 疲劳的 | hungry 饥饿的 | thirsty 口渴的 | lesson 课 | subject 科目 | maths 数学 | art 美术 | music 音乐 | science 科学"
                 " | Chinese 汉语 | English 英语 | PE 体育 | test 测验 | homework 作业 | game 游戏 | ball 球 | kite 风筝 | bike 自行车",
        "sentences": [("It will be sunny tomorrow.", "明天将会是晴天。"), ("Was your father at home yesterday?", "昨天你爸爸在家吗？"),
                     ("They were young then.", "那时他们还年轻。"), ("I took some photos last Sunday.", "上周日我拍了一些照片。"),
                     ("He ate all the cakes.", "他吃掉了所有的蛋糕。"), ("Will you play with me?", "你会和我一起玩吗？"),
                     ("Why do you like summer?", "你为什么喜欢夏天？"), ("Because I can swim in the river.", "因为我可以在河里游泳。"),
                     ("Beijing is the capital of China.", "北京是中国的首都。"), ("This is my favourite subject.", "这是我最喜欢的科目。")],
        "verbs": [("ride", "rides", "riding", "rode", "a bike"), ("take", "takes", "taking", "took", "photos"), ("sit", "sits", "sitting", "sat", "on the chair"),
                  ("come", "comes", "coming", "came", "to my house"), ("have", "has", "having", "had", "breakfast"), ("buy", "buys", "buying", "bought", "a kite"),
                  ("stop", "stops", "stopping", "stopped", "the car"), ("make", "makes", "making", "made", "a cake"), ("dance", "dances", "dancing", "danced", "at the party"),
                  ("write", "writes", "writing", "wrote", "a letter"), ("tell", "tells", "telling", "told", "a story")],
    },
    5: {
        "words": "factory 工厂 | hospital 医院 | postcard 明信片 | stamp 邮票 | envelope 信封 | lake 湖 | mountain 山 | hill 小山 | forest 森林 | island 岛"
                 " | beach 海滩 | sand 沙子 | shell 贝壳 | village 村庄 | building 建筑物 | bridge 桥 | tower 塔 | square 广场 | king 国王 | queen 王后"
                 " | palace 宫殿 | restaurant 餐馆 | hotel 旅馆 | busy 忙碌的 | free 空闲的 | borrow 借 | return 归还 | remember 记住 | forget 忘记"
                 " | understand 明白 | finish 完成 | practise 练习 | move 移动 | traffic 交通 | rule 规则 | safe 安全的 | dangerous 危险的 | straight 直的"
                 " | most 大多数 | both 两个都 | other 其他的 | another 另一个 | history 历史 | nature 自然 | planet 行星 | moon 月球 | star 星星",
        "sentences": [("Is there a factory near your home?", "你家附近有工厂吗？"), ("You should be careful on the road.", "在路上你应该小心。"),
                     ("You shouldn't play with fire.", "你不应该玩火。"), ("Remember to return the book on time.", "记得按时还书。"),
                     ("She borrowed three books from the library.", "她从图书馆借了三本书。"), ("We walked along the river for an hour.", "我们沿着河走了一个小时。"),
                     ("There was a small village here before.", "以前这里有一个小村庄。"), ("Most of the students like English.", "大多数学生喜欢英语。"),
                     ("It's dangerous to swim in the lake.", "在湖里游泳很危险。"), ("He forgot to do his homework.", "他忘记做作业了。")],
        "verbs": [("stop", "stops", "stopping", "stopped", "at the gate"), ("put", "puts", "putting", "put", "the bag here"),
                  ("sit", "sits", "sitting", "sat", "under the tree"), ("swim", "swims", "swimming", "swam", "in the lake"),
                  ("forget", "forgets", "forgetting", "forgot", "the time"), ("get", "gets", "getting", "got", "to school"),
                  ("buy", "buys", "buying", "bought", "a postcard"), ("have", "has", "having", "had", "lunch"), ("find", "finds", "finding", "found", "the way"),
                  ("think", "thinks", "thinking", "thought", "about it"), ("come", "comes", "coming", "came", "to the party")],
    },
    6: {
        "words": "dictionary 词典 | magazine 杂志 | newspaper 报纸 | novel 小说 | writer 作家 | scientist 科学家 | artist 艺术家 | pilot 飞行员 | astronaut 宇航员"
                 " | engineer 工程师 | inventor 发明家 | discovery 发现 | experiment 实验 | measure 测量 | weigh 称重 | temperature 温度 | degree 度数"
                 " | desert 沙漠 | ocean 海洋 | whale 鲸 | dolphin 海豚 | camel 骆驼 | giraffe 长颈鹿 | penguin 企鹅 | polar bear 北极熊 | environment 环境"
                 " | pollution 污染 | recycle 回收利用 | energy 能源 | electricity 电 | future 未来 | dream 梦想 | exam 考试 | prize 奖品 | champion 冠军"
                 " | celebrate 庆祝 | fireworks 烟火 | Halloween 万圣节 | primary 小学的 | secondary 初级的 | knowledge 知识 | measure 测量 | species 物种",
        "sentences": [("A giraffe can be five metres tall.", "一只长颈鹿可以有五米高。"), ("The blue whale is the biggest animal in the world.", "蓝鲸是世界上最大的动物。"),
                     ("Penguins live in very cold places.", "企鹅生活在非常寒冷的地方。"), ("We should protect the environment.", "我们应该保护环境。"),
                     ("My dream is to be a scientist.", "我的梦想是成为一名科学家。"), ("How far is it from here?", "离这里有多远？"),
                     ("It takes about twenty minutes by bus.", "乘公共汽车大约需要二十分钟。"), ("He is one of the best students in our class.", "他是我们班最好的学生之一。"),
                     ("What are you going to do this summer?", "今年夏天你打算做什么？"), ("The earth goes around the sun.", "地球绕着太阳转。")],
        "verbs": [("fly", "flies", "flying", "flew", "to London"), ("lose", "loses", "losing", "lost", "the way"), ("sit", "sits", "sitting", "sat", "in the front row"),
                  ("stop", "stops", "stopping", "stopped", "at the station"), ("swim", "swims", "swimming", "swam", "in the ocean"),
                  ("catch", "catches", "catching", "caught", "the bus"), ("teach", "teaches", "teaching", "taught", "maths"),
                  ("begin", "begins", "beginning", "began", "the class"), ("find", "finds", "finding", "found", "the answer"), ("ride", "rides", "riding", "rode", "a horse")],
    },
}
