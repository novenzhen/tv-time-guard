# -*- coding: utf-8 -*-
"""英语题库生成：外研版（三年级起点）四至六年级常见话题词汇、动词形式、重点句型和语法。
每个生成函数返回 (题干, 正确答案, 干扰项, 难度, 解析)。"""
import random

R = random.randint
C = random.choice


def sample(seq, n):
    return random.sample(list(seq), n)


def others(pairs, key, correct, n=3):
    """从词表中取不重复、不等于正确答案的干扰项。"""
    out = []
    for p in pairs:
        v = p[key]
        if v != correct and v not in out:
            out.append(v)
    random.shuffle(out)
    return out[:n]


def w(s):
    """'apple 苹果 | banana 香蕉' -> [(en, zh), ...]"""
    out = []
    for item in s.split("|"):
        en, zh = item.strip().rsplit(" ", 1)
        out.append((en, zh))
    return out


def make(data):
    W, V, S, G, CAT = data["words"], data["verbs"], data["sentences"], data["grammar"], data["categories"]
    zhmap = dict(W)

    def in_words(cat):
        return [x for x in cat[1] if x in zhmap]

    def e2c():
        e, z = C(W)
        return "%s 的中文意思是什么？" % e, z, others(W, 1, z), 1, "%s 的意思是「%s」。" % (e, z)

    def odd():
        cat = C(CAT)
        other = C([c for c in CAT if c != cat])
        en_in, en_out = in_words(cat), in_words(other)
        if len(en_in) < 3 or not en_out:
            return None
        the_odd = C(en_out)
        shown = sample(en_in, 3)
        return "选出不同类的单词：%s" % ", ".join(shown + [the_odd]), the_odd, shown, 1, "%s 属于「%s」，其余单词属于「%s」。" % (the_odd, other[0], cat[0])

    def belong():
        cat = C(CAT)
        other = C([c for c in CAT if c != cat])
        en_in, en_out = in_words(cat), in_words(other)
        if not en_in or len(en_out) < 3:
            return None
        right = C(en_in)
        return "下列单词中，属于「%s」的是？" % cat[0], right, sample(en_out, 3), 1, "%s 的意思是「%s」。" % (right, zhmap[right])

    def c2e():
        e, z = C(W)
        return "「%s」的英文是什么？" % z, e, others(W, 0, e), 2, "「%s」的英文是 %s。" % (z, e)

    def forms():
        v = C(V)
        kind = C([("第三人称单数", 1), ("过去式", 3), ("现在分词", 2)])
        wrongs = [x[kind[1]] for x in sample(V, 4) if x[kind[1]] != v[kind[1]]][:3]
        return "%s 的%s是？" % (v[0], kind[0]), v[kind[1]], wrongs, 2, "动词在不同时态中要用不同的形式，注意不规则变化。"

    def fill_third():
        v = C(V)
        subj = C(["She", "He", "My mother", "My father", "Tom", "Amy"])
        return "%s ____ %s every day.（用 %s 的适当形式填空）" % (subj, v[4], v[0]), v[1], [v[0], v[2], v[3]], 2, "every day 表示一般现在时，主语是第三人称单数，动词用三单形式。"

    def fill_past():
        v = C(V)
        return "%s ____ %s yesterday.（用 %s 的适当形式填空）" % (C(["I", "We", "They", "Amy and Tom"]), v[4], v[0]), v[3], [v[0], v[1], v[2]], 3, "yesterday 表示过去，动词要用过去式。"

    def fill_ing():
        v = C(V)
        return "Look! The children ____ %s.（用 %s 的适当形式填空）" % (v[4], v[0]), "are " + v[2], [v[0], v[1], "are " + v[3]], 3, "Look! 表示动作正在进行，用现在进行时：be + 动词 -ing。"

    def sent_e2z():
        e, z = C(S)
        return "「%s」的中文意思是什么？" % e, z, others(S, 1, z), 2, "注意句子中关键词的意思。"

    def sent_z2e():
        e, z = C(S)
        return "「%s」用英语怎么说？" % z, e, others(S, 0, e), 3, "「%s」对应的英文是：%s" % (z, e)

    def grammar():
        q, a, wr, exp = C(G)
        return q, a, list(wr), 2 if R(0, 1) else 3, exp

    return {"1": [e2c, odd, belong], "2": [c2e, forms, fill_third, sent_e2z, grammar], "3": [fill_past, fill_ing, sent_z2e, grammar]}


G4 = {
    "words": w("""apple 苹果 | banana 香蕉 | pear 梨 | orange 橙子 | watermelon 西瓜 | bread 面包 | cake 蛋糕 | rice 米饭 | noodles 面条
| milk 牛奶 | juice 果汁 | egg 鸡蛋 | meat 肉 | fish 鱼 | chicken 鸡肉 | football 足球 | basketball 篮球 | table tennis 乒乓球
| swimming 游泳 | running 跑步 | jumping 跳跃 | reading 阅读 | drawing 画画 | singing 唱歌 | dancing 跳舞 | spring 春天 | summer 夏天
| autumn 秋天 | winter 冬天 | warm 温暖的 | hot 炎热的 | cool 凉爽的 | cold 寒冷的 | sunny 晴朗的 | rainy 下雨的 | snowy 下雪的 | windy 有风的
| weather 天气 | Sunday 星期日 | Monday 星期一 | Tuesday 星期二 | Wednesday 星期三 | Thursday 星期四 | Friday 星期五 | Saturday 星期六
| week 星期 | today 今天 | family 家庭 | mother 妈妈 | father 爸爸 | sister 姐妹 | brother 兄弟 | friend 朋友 | school 学校 | teacher 老师
| doctor 医生 | nurse 护士 | driver 司机 | farmer 农民 | big 大的 | small 小的 | tall 高的 | short 矮的 | fat 胖的 | thin 瘦的 | new 新的
| old 旧的 | nice 好的 | clever 聪明的 | naughty 淘气的 | shy 害羞的 | cute 可爱的 | beautiful 美丽的 | famous 著名的 | London 伦敦 | England 英国
| China 中国 | house 房子 | robot 机器人 | ship 轮船 | car 小汽车 | bike 自行车 | bus 公共汽车 | boat 小船 | plane 飞机 | clothes 衣服
| shirt 衬衫 | dress 连衣裙 | skirt 短裙 | trousers 裤子 | sweater 毛衣 | coat 外套 | hat 帽子 | shoes 鞋 | supermarket 超市 | park 公园
| cinema 电影院 | station 车站 | left 左边 | right 右边 | street 街道"""),
    "verbs": [("go", "goes", "going", "went", "to school"), ("play", "plays", "playing", "played", "football"), ("read", "reads", "reading", "read", "books"),
              ("write", "writes", "writing", "wrote", "letters"), ("run", "runs", "running", "ran", "in the park"), ("swim", "swims", "swimming", "swam", "in the pool"),
              ("eat", "eats", "eating", "ate", "apples"), ("drink", "drinks", "drinking", "drank", "milk"), ("watch", "watches", "watching", "watched", "TV"),
              ("take", "takes", "taking", "took", "photos"), ("get", "gets", "getting", "got", "up early"), ("make", "makes", "making", "made", "cakes"),
              ("come", "comes", "coming", "came", "to school"), ("sing", "sings", "singing", "sang", "songs"), ("jump", "jumps", "jumping", "jumped", "high"),
              ("draw", "draws", "drawing", "drew", "pictures"), ("sleep", "sleeps", "sleeping", "slept", "at ten"), ("cook", "cooks", "cooking", "cooked", "dinner")],
    "sentences": [("Where is the supermarket, please?", "请问超市在哪里？"), ("Go straight on.", "一直往前走。"), ("Turn left.", "向左转。"), ("Turn right.", "向右转。"),
                  ("It's next to the park.", "它在公园旁边。"), ("What are you doing?", "你正在做什么？"), ("I'm reading a book.", "我正在看书。"),
                  ("Can you run fast?", "你能跑得快吗？"), ("Do you want some rice?", "你想要一些米饭吗？"), ("What's the weather like today?", "今天天气怎么样？"),
                  ("It's sunny and warm.", "天气晴朗又温暖。"), ("What day is it today?", "今天星期几？"), ("It's Wednesday.", "今天是星期三。"),
                  ("What do you do at the weekend?", "你周末做什么？"), ("I play football at the weekend.", "我周末踢足球。"),
                  ("How many people are there in your family?", "你家有几口人？"), ("This is my mother. She's a teacher.", "这是我的妈妈。她是一名老师。"),
                  ("London is the capital of England.", "伦敦是英国的首都。"), ("It's very old and beautiful.", "它非常古老又美丽。"), ("Thank you so much.", "非常感谢你。")],
    "grammar": [("This is ____ apple.（填 a 或 an）", "an", ["a", "the", "不填"], "apple 以元音音素开头，用 an。"),
                ("I ____ a student.（填 am、is 或 are）", "am", ["is", "are", "be"], "主语是 I 时用 am。"),
                ("There ____ a book on the desk.", "is", ["are", "am", "be"], "a book 是单数，用 There is。"),
                ("There ____ two cats under the tree.", "are", ["is", "am", "be"], "two cats 是复数，用 There are。"),
                ("____ you like bananas?（填 Do 或 Does）", "Do", ["Does", "Is", "Are"], "主语 you 用 Do 提问。"),
                ("She ____ apples.（填 like 或 likes）", "likes", ["like", "liking", "is like"], "主语 she 是第三人称单数，动词加 s。"),
                ("Can you ____? Yes, I can.（填 swim 或 swimming）", "swim", ["swimming", "swims", "swam"], "情态动词 can 后面用动词原形。"),
                ("____ is the library? It's near the office.（填 Where、What 或 Who）", "Where", ["What", "Who", "When"], "回答的是地点，用 Where 提问。"),
                ("____ book is this? It's Amy's.（填 Whose、Who 或 What）", "Whose", ["Who", "What", "Where"], "回答的是「谁的」，用 Whose 提问。"),
                ("There ____ some milk in the glass.", "is", ["are", "am", "be"], "milk 是不可数名词，用 There is。"),
                ("Look! The birds ____ in the sky.", "are flying", ["fly", "flew", "flies"], "Look! 表示动作正在发生，用现在进行时。"),
                ("Do you have ____ bananas?（填 some 或 any）", "any", ["some", "many", "a"], "一般疑问句中常用 any。"),
                ("I have ____ water.（填 some 或 any）", "some", ["any", "many", "a"], "肯定句中常用 some。"),
                ("How ____ books do you have?（填 many 或 much）", "many", ["much", "old", "long"], "books 是可数名词复数，用 How many。"),
                ("How ____ water is there?（填 many 或 much）", "much", ["many", "old", "long"], "water 是不可数名词，用 How much。"),
                ("There are three ____ in the room.（填 box 的适当形式）", "boxes", ["boxs", "box", "boxies"], "以 x 结尾的名词变复数加 -es。"),
                ("I have two ____.（填 foot 的适当形式）", "feet", ["foots", "foot", "feets"], "foot 的复数是不规则的 feet。"),
                ("It's time ____ go to school.（填 to、for 或 at）", "to", ["for", "at", "in"], "It's time to do sth. 表示「该做某事了」。"),
                ("It's time ____ breakfast.（填 to、for 或 at）", "for", ["to", "at", "in"], "It's time for sth. 表示「到……的时间了」。"),
                ("What ____ is it? It's ten o'clock.（填 time、colour 或 day）", "time", ["colour", "day", "old"], "回答的是时间，用 What time 提问。"),
                ("We go to school ____ Monday.（填 on、in 或 at）", "on", ["in", "at", "to"], "在星期几前面用介词 on。")],
    "categories": [("水果", ["apple", "banana", "pear", "orange", "watermelon"]), ("食物", ["bread", "cake", "rice", "noodles", "egg", "meat"]),
                   ("运动", ["football", "basketball", "table tennis", "swimming", "running", "jumping"]), ("季节", ["spring", "summer", "autumn", "winter"]),
                   ("天气", ["warm", "hot", "cool", "cold", "sunny", "rainy", "snowy", "windy"]), ("星期", ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]),
                   ("交通工具", ["ship", "car", "bike", "bus", "boat", "plane"]), ("衣物", ["shirt", "dress", "skirt", "trousers", "sweater", "coat", "hat", "shoes"]),
                   ("家庭成员", ["mother", "father", "sister", "brother"]), ("职业", ["teacher", "doctor", "nurse", "driver", "farmer"])],
}

G5 = {
    "words": w("""weekend 周末 | museum 博物馆 | trip 旅行 | river 河流 | boat 小船 | photo 照片 | email 电子邮件 | computer 电脑 | keyboard 键盘 | screen 屏幕
| always 总是 | often 经常 | sometimes 有时 | never 从不 | exercise 锻炼 | healthy 健康的 | medicine 药 | headache 头疼 | toothache 牙疼 | fever 发烧
| cold 感冒 | cough 咳嗽 | tired 疲倦的 | sad 伤心的 | bored 无聊的 | angry 生气的 | happy 开心的 | hungry 饥饿的 | thirsty 口渴的 | library 图书馆
| rule 规则 | cross 穿过 | wait 等待 | first 第一 | second 第二 | third 第三 | festival 节日 | Christmas 圣诞节 | Easter 复活节 | present 礼物
| dumpling 饺子 | lantern 灯笼 | dragon 龙 | moon 月亮 | mooncake 月饼 | poem 诗 | year 年 | month 月 | January 一月 | February 二月 | March 三月
| April 四月 | June 六月 | July 七月 | August 八月 | September 九月 | October 十月 | November 十一月 | December 十二月 | card 卡片 | turkey 火鸡
| song 歌曲 | dinner 晚餐 | breakfast 早餐 | lunch 午餐 | sandwich 三明治 | hamburger 汉堡 | delicious 美味的 | traditional 传统的 | fire 火 | telephone 电话
| light 电灯 | radio 收音机 | television 电视机 | invented 发明 | useful 有用的 | difficult 困难的 | easy 容易的 | question 问题 | answer 回答 | learn 学会"""),
    "verbs": [("go", "goes", "going", "went", "to the park"), ("take", "takes", "taking", "took", "photos"), ("see", "sees", "seeing", "saw", "a film"),
              ("eat", "eats", "eating", "ate", "dumplings"), ("drink", "drinks", "drinking", "drank", "milk"), ("buy", "buys", "buying", "bought", "a book"),
              ("send", "sends", "sending", "sent", "an email"), ("visit", "visits", "visiting", "visited", "the museum"), ("play", "plays", "playing", "played", "chess"),
              ("read", "reads", "reading", "read", "books"), ("write", "writes", "writing", "wrote", "a letter"), ("run", "runs", "running", "ran", "in the playground"),
              ("swim", "swims", "swimming", "swam", "in the pool"), ("make", "makes", "making", "made", "a cake"), ("sing", "sings", "singing", "sang", "songs"),
              ("cook", "cooks", "cooking", "cooked", "dinner"), ("ride", "rides", "riding", "rode", "a bike"), ("teach", "teaches", "teaching", "taught", "English")],
    "sentences": [("Where did you go last weekend?", "上周末你去了哪里？"), ("I went to the Great Wall.", "我去了长城。"), ("What did you do yesterday?", "昨天你做了什么？"),
                  ("I took some photos.", "我拍了一些照片。"), ("I sent an email to my friend.", "我给我的朋友发了一封电子邮件。"), ("What time does school start?", "学校几点开始上课？"),
                  ("School starts at eight o'clock.", "学校八点开始上课。"), ("I always do exercise every morning.", "我每天早上都锻炼。"), ("You should drink more water.", "你应该多喝水。"),
                  ("What's the matter?", "你怎么了？"), ("I've got a headache.", "我头疼。"), ("Don't walk on the grass.", "不要在草地上行走。"),
                  ("You shouldn't be late for school.", "你上学不应该迟到。"), ("What's your favourite festival?", "你最喜欢的节日是什么？"),
                  ("My favourite festival is Christmas.", "我最喜欢的节日是圣诞节。"), ("When is Easter?", "复活节是什么时候？"), ("We eat dumplings at the Spring Festival.", "我们在春节吃饺子。"),
                  ("Could you tell me the way to the library?", "你能告诉我去图书馆的路吗？"), ("How long does it take to get there?", "到那里需要多长时间？")],
    "grammar": [("What do you have ____ Mondays?（填 on、in 或 at）", "on", ["in", "at", "to"], "在星期几前面用介词 on。"),
                ("I'd like ____ water.（填 some 或 any）", "some", ["any", "many", "a"], "肯定句中常用 some。"),
                ("There are twelve ____ in a year.（填 month 的适当形式）", "months", ["month", "monthes", "a month"], "month 是可数名词，一年有十二个月用复数。"),
                ("Can you ____? Yes, I can.（填 cook 的适当形式）", "cook", ["cooking", "cooks", "cooked"], "情态动词 can 后面用动词原形。"),
                ("____ a big tree in front of the house.", "There is", ["There are", "Have", "Has"], "a big tree 是单数，用 There is。"),
                ("Is there a river in the park? No, there ____.", "isn't", ["aren't", "don't", "doesn't"], "Is there 的否定回答是 No, there isn't."),
                ("My birthday is ____ July 5th.", "on", ["in", "at", "to"], "具体日期前面用介词 on。"),
                ("____ did you go yesterday? To the park.（填 Where、What 或 When）", "Where", ["What", "When", "Who"], "回答的是地点，用 Where 提问。"),
                ("I ____ my homework every day.（填 do、does 或 did）", "do", ["does", "did", "doing"], "every day 表示一般现在时，主语 I 用动词原形。"),
                ("She ____ her homework every day.（填 do、does 或 did）", "does", ["do", "did", "doing"], "主语 she 是第三人称单数，用 does。"),
                ("He ____ lunch at school yesterday.（填 have 的适当形式）", "had", ["has", "have", "having"], "yesterday 表示过去，用过去式 had。"),
                ("We ____ to the park last Sunday.", "went", ["go", "goes", "going"], "last Sunday 表示过去，用过去式 went。"),
                ("____ you go to school by bus? Yes, I do.（填 Do、Does 或 Did）", "Do", ["Does", "Did", "Is"], "回答是 Yes, I do，说明用 Do 提问。"),
                ("How ____ is the T-shirt? Fifty yuan.（填 much、many 或 old）", "much", ["many", "old", "long"], "问价格用 How much。"),
                ("You ____ talk in the library.（填 should 或 shouldn't）", "shouldn't", ["should", "can", "do"], "图书馆里不应该说话，用 shouldn't。"),
                ("There ____ a small house here two years ago.", "was", ["were", "is", "are"], "two years ago 表示过去，a small house 是单数，用 was。"),
                ("There ____ many trees here before.", "were", ["was", "is", "are"], "before 表示过去，many trees 是复数，用 were。"),
                ("Did you ____ a film last night?（填 see 的适当形式）", "see", ["saw", "seeing", "sees"], "Did 后面用动词原形。"),
                ("____ did you go to Beijing? By plane.（填 How、What 或 Where）", "How", ["What", "Where", "When"], "回答的是交通方式，用 How 提问。"),
                ("Don't ____ on the grass.（填 walk 的适当形式）", "walk", ["walking", "walks", "walked"], "Don't 后面用动词原形。")],
    "categories": [("月份", ["January", "February", "March", "April", "June", "July", "August", "September", "October", "November", "December"]),
                   ("感受", ["tired", "sad", "bored", "angry", "happy", "hungry", "thirsty"]), ("疾病", ["headache", "toothache", "fever", "cold", "cough"]),
                   ("节日", ["Christmas", "Easter", "festival", "present", "dumpling", "lantern", "mooncake"]),
                   ("序数词", ["first", "second", "third"]), ("食物", ["dinner", "breakfast", "lunch", "sandwich", "hamburger", "turkey"]),
                   ("电器", ["computer", "keyboard", "screen", "telephone", "radio", "television", "light"]), ("频率", ["always", "often", "sometimes", "never"])],
}

G6 = {
    "words": w("""postcard 明信片 | travel 旅行 | trip 旅行 | visit 参观 | country 国家 | America 美国 | Canada 加拿大 | Mexico 墨西哥 | New York 纽约 | map 地图
| flag 旗帜 | star 星星 | collect 收集 | stamp 邮票 | album 相册 | doll 玩具娃娃 | bicycle 自行车 | kite 风筝 | hobby 爱好 | chess 象棋
| volleyball 排球 | exercise 锻炼 | playground 操场 | clean 打扫 | cross 穿过 | road 马路 | light 灯 | subject 科目 | science 科学 | history 历史
| geography 地理 | tomorrow 明天 | yesterday 昨天 | holiday 假期 | Thanksgiving 感恩节 | Christmas 圣诞节 | present 礼物 | turkey 火鸡 | pudding 布丁
| stocking 长袜 | lantern 灯笼 | dumpling 饺子 | vegetable 蔬菜 | fruit 水果 | juice 果汁 | tea 茶 | dollar 美元 | yuan 元 | pound 英镑 | cent 分
| cheap 便宜的 | expensive 昂贵的 | pay 付款 | cost 花费 | buy 买 | sell 卖 | shop 商店 | pocket 口袋 | size 尺码 | small 小号的 | medium 中号的 | large 大号的
| moon 月球 | space 太空 | earth 地球 | sun 太阳 | planet 行星 | rocket 火箭 | spaceship 宇宙飞船 | spaceman 宇航员 | fly 飞 | ride 骑 | heavy 重的
| light 轻的 | fast 快的 | slow 慢的 | metre 米 | kilo 千克 | centimetre 厘米 | cup 杯子 | glass 玻璃杯 | bottle 瓶子 | bowl 碗 | plate 盘子 | pair 双"""),
    "verbs": [("go", "goes", "going", "went", "to New York"), ("visit", "visits", "visiting", "visited", "the museum"), ("collect", "collects", "collecting", "collected", "stamps"),
              ("play", "plays", "playing", "played", "basketball"), ("buy", "buys", "buying", "bought", "a postcard"), ("send", "sends", "sending", "sent", "an email"),
              ("see", "sees", "seeing", "saw", "a film"), ("eat", "eats", "eating", "ate", "dumplings"), ("drink", "drinks", "drinking", "drank", "juice"), ("make", "makes", "making", "made", "a kite"),
              ("ride", "rides", "riding", "rode", "a bike"), ("fly", "flies", "flying", "flew", "to the moon"), ("run", "runs", "running", "ran", "in the playground"),
              ("swim", "swims", "swimming", "swam", "in the pool"), ("teach", "teaches", "teaching", "taught", "English"), ("write", "writes", "writing", "wrote", "a letter"),
              ("read", "reads", "reading", "read", "books"), ("take", "takes", "taking", "took", "photos")],
    "sentences": [("Where did you go last summer?", "去年夏天你去了哪里？"), ("I went to New York with my family.", "我和家人去了纽约。"), ("How big is New York?", "纽约有多大？"),
                  ("It has got more than eight million people.", "它有八百多万人口。"), ("What's your hobby?", "你的爱好是什么？"), ("I like collecting stamps.", "我喜欢集邮。"),
                  ("Do you often play basketball?", "你经常打篮球吗？"), ("Yes, I play basketball every day.", "是的，我每天都打篮球。"), ("How long do you spend on your homework?", "你花多长时间做作业？"),
                  ("I spend about one hour.", "我花大约一个小时。"), ("Don't talk in the library.", "不要在图书馆里说话。"), ("Please be quiet in class.", "请在课堂上保持安静。"),
                  ("What do you do at Thanksgiving?", "你们在感恩节做什么？"), ("We always have a special meal.", "我们总是吃一顿特别的饭。"), ("What did you buy yesterday?", "昨天你买了什么？"),
                  ("How much does it cost?", "它多少钱？"), ("It costs ten dollars.", "它十美元。"), ("The earth goes around the sun.", "地球绕着太阳转。"),
                  ("Which is bigger, the earth or the moon?", "地球和月亮哪个更大？"), ("What do you want to eat?", "你想吃什么？")],
    "grammar": [("I ____ a film last night.（填 see 的适当形式）", "saw", ["see", "seeing", "sees"], "last night 表示过去，用过去式 saw。"),
                ("____ did you go to Beijing? By plane.（填 How、What 或 Where）", "How", ["What", "Where", "When"], "回答的是交通方式，用 How 提问。"),
                ("What ____ you do last weekend?（填 do、did 或 does）", "did", ["do", "does", "doing"], "last weekend 表示过去，用 did 提问。"),
                ("____ there a small house here two years ago?", "Was", ["Were", "Is", "Are"], "a small house 是单数，two years ago 是过去，用 Was。"),
                ("How tall ____ you?（填 are、is 或 am）", "are", ["is", "am", "be"], "主语 you 用 are。"),
                ("I'm 1.55 ____ tall.", "metres", ["kilos", "litres", "dollars"], "身高用长度单位 metre。"),
                ("I like ____.（填 dance 的适当形式）", "dancing", ["dance", "dances", "danced"], "like doing sth. 表示喜欢做某事。"),
                ("We are going to ____ our grandparents this weekend.（填 visit 的适当形式）", "visit", ["visited", "visiting", "visits"], "be going to 后面用动词原形。"),
                ("She is ____ than her sister.（填 tall 的适当形式）", "taller", ["tall", "tallest", "more tall"], "两者比较用比较级 taller。"),
                ("This box is ____ than that one.（填 heavy 的适当形式）", "heavier", ["heavy", "heaviest", "more heavy"], "heavy 的比较级要变 y 为 i 再加 -er。"),
                ("____ is it? It's about six thousand kilometres long.（填 How long、How old 或 How big）", "How long", ["How old", "How big", "How tall"], "回答的是长度，用 How long 提问。"),
                ("____ is it? It's more than two thousand years old.（填 How old、How long 或 How big）", "How old", ["How long", "How big", "How tall"], "回答的是年代，用 How old 提问。"),
                ("It's ____ than this one.（填 big 的适当形式）", "bigger", ["big", "biggest", "more big"], "big 的比较级要双写 g 再加 -er。"),
                ("The sun is bigger ____ the moon.", "than", ["then", "that", "to"], "比较级后面用 than 连接比较的对象。"),
                ("How much ____ it cost?（填 does、do 或 did）", "does", ["do", "did", "is"], "主语 it 是第三人称单数，用 does。"),
                ("What do you want ____ eat?（填 to、for 或 at）", "to", ["for", "at", "in"], "want to do sth. 表示想要做某事。"),
                ("Let's ____ to the shop.（填 go 的适当形式）", "go", ["going", "went", "goes"], "Let's 后面用动词原形。"),
                ("Don't ____ in class.（填 talk 的适当形式）", "talk", ["talking", "talked", "talks"], "Don't 后面用动词原形。"),
                ("You shouldn't ____ the road when the light is red.（填 cross 的适当形式）", "cross", ["crossing", "crossed", "crosses"], "shouldn't 后面用动词原形。"),
                ("He sometimes ____ football after school.（填 play 的适当形式）", "plays", ["play", "played", "playing"], "主语 he 是第三人称单数，一般现在时动词加 s。"),
                ("There are lots of ____ in the shop.（填 thing 的适当形式）", "things", ["thing", "a thing", "thinges"], "lots of 后面接可数名词复数。")],
    "categories": [("国家", ["America", "Canada", "Mexico", "country"]), ("节日", ["Thanksgiving", "Christmas", "holiday", "present", "turkey", "pudding", "stocking"]),
                   ("太空", ["moon", "space", "earth", "sun", "planet", "rocket", "spaceship", "spaceman"]), ("计量单位", ["metre", "kilo", "centimetre"]),
                   ("容器", ["cup", "glass", "bottle", "bowl", "plate"]), ("金钱", ["dollar", "yuan", "pound", "cent", "cheap", "expensive", "pay", "cost"]),
                   ("学科", ["subject", "science", "history", "geography"]), ("爱好", ["hobby", "chess", "stamp", "album", "doll", "kite", "collect"])],
}

DATA = {4: G4, 5: G5, 6: G6}
