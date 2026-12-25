# -*- coding: utf-8 -*-
"""外研社（三年级起点）四年级上册（2025 新版）按单元组织的词汇、句型与语法。
  Unit 1 I love sports      Unit 2 Helping at home     Unit 3 What's the weather like?
  Unit 4 Wonderful seasons  Unit 5 Let's go!            Unit 6 Find your way
build() 返回 gen_english.make(data) 所需的数据结构；extra() 返回补充题型。"""
import random

R = random.randint
C = random.choice
S = random.sample

_UNITS = [
    ("运动", "sports 运动 | football 足球 | basketball 篮球 | table tennis 乒乓球 | volleyball 排球 | tennis 网球 | swimming 游泳 | running 跑步 | jumping 跳跃 | skipping 跳绳 | favourite 特别喜爱的 | team 运动队 | player 运动员 | match 比赛 | win 获胜 | exercise 锻炼"),
    ("家务", "housework 家务 | help 帮助 | clean 打扫 | wash 洗 | cook 做饭 | sweep 扫 | floor 地板 | clothes 衣服 | bed 床 | room 房间 | dish 盘子 | dinner 晚餐 | busy 忙碌的 | together 一起 | helper 帮手"),
    ("天气", "weather 天气 | sunny 晴朗的 | rainy 下雨的 | windy 有风的 | cloudy 多云的 | snowy 下雪的 | hot 炎热的 | cold 寒冷的 | warm 温暖的 | cool 凉爽的 | rain 雨 | snow 雪 | wind 风 | cloud 云 | sky 天空 | umbrella 雨伞"),
    ("季节", "season 季节 | spring 春天 | summer 夏天 | autumn 秋天 | winter 冬天 | flower 花 | leaf 叶子 | grass 草 | snowman 雪人 | picnic 野餐 | kite 风筝 | golden 金色的 | green 绿色的 | white 白色的 | harvest 收获"),
    ("出行", "park 公园 | zoo 动物园 | school 学校 | home 家 | supermarket 超市 | cinema 电影院 | library 图书馆 | bike 自行车 | bus 公共汽车 | car 小汽车 | walk 步行 | foot 脚 | train 火车 | plane 飞机 | ship 轮船 | holiday 假日 | weekend 周末 | trip 旅行 | ticket 票 | station 车站"),
    ("问路", "left 左边 | right 右边 | straight 笔直地 | turn 转弯 | corner 拐角 | crossing 十字路口 | map 地图 | way 路线 | near 在……附近 | between 在……之间 | behind 在……后面 | street 街道 | road 马路 | place 地点 | building 建筑物 | hospital 医院 | bank 银行 | hotel 旅馆 | museum 博物馆"),
    ("人物", "mother 妈妈 | father 爸爸 | sister 姐妹 | brother 兄弟 | friend 朋友 | teacher 老师 | doctor 医生 | driver 司机 | farmer 农民 | pupil 小学生"),
    ("颜色", "red 红色 | blue 蓝色 | yellow 黄色 | black 黑色 | brown 棕色 | pink 粉色 | purple 紫色 | orange 橙色"),
    ("食物", "rice 米饭 | bread 面包 | egg 鸡蛋 | milk 牛奶 | fish 鱼 | chicken 鸡肉 | noodles 面条 | apple 苹果 | banana 香蕉 | pear 梨 | orange 橙子 | watermelon 西瓜"),
    ("星期", "Monday 星期一 | Tuesday 星期二 | Wednesday 星期三 | Thursday 星期四 | Friday 星期五 | Saturday 星期六 | Sunday 星期日"),
]

_VERBS = [("play", "plays", "playing", "played", "football"), ("go", "goes", "going", "went", "to school"), ("read", "reads", "reading", "read", "books"),
          ("write", "writes", "writing", "wrote", "letters"), ("run", "runs", "running", "ran", "in the park"), ("swim", "swims", "swimming", "swam", "in the pool"),
          ("eat", "eats", "eating", "ate", "apples"), ("drink", "drinks", "drinking", "drank", "milk"), ("watch", "watches", "watching", "watched", "TV"),
          ("take", "takes", "taking", "took", "photos"), ("get", "gets", "getting", "got", "up early"), ("make", "makes", "making", "made", "the bed"),
          ("come", "comes", "coming", "came", "to school"), ("sing", "sings", "singing", "sang", "songs"), ("jump", "jumps", "jumping", "jumped", "high"),
          ("draw", "draws", "drawing", "drew", "pictures"), ("sleep", "sleeps", "sleeping", "slept", "at ten"), ("cook", "cooks", "cooking", "cooked", "dinner"),
          ("clean", "cleans", "cleaning", "cleaned", "the room"), ("wash", "washes", "washing", "washed", "clothes"), ("sweep", "sweeps", "sweeping", "swept", "the floor"),
          ("fly", "flies", "flying", "flew", "kites"), ("ride", "rides", "riding", "rode", "a bike"), ("help", "helps", "helping", "helped", "my mother"),
          ("visit", "visits", "visiting", "visited", "my grandma"), ("have", "has", "having", "had", "breakfast"), ("do", "does", "doing", "did", "homework"),
          ("like", "likes", "liking", "liked", "spring"), ("love", "loves", "loving", "loved", "football"), ("walk", "walks", "walking", "walked", "to school"),
          ("plant", "plants", "planting", "planted", "trees"), ("pick", "picks", "picking", "picked", "apples"), ("kick", "kicks", "kicking", "kicked", "the ball")]

_SENT = [
    ("What's your favourite sport?", "你最喜欢什么运动？"), ("I like playing football.", "我喜欢踢足球。"), ("Do you like swimming?", "你喜欢游泳吗？"),
    ("Yes, I do.", "是的，我喜欢。"), ("No, I don't.", "不，我不喜欢。"), ("Can you play table tennis?", "你会打乒乓球吗？"), ("He plays football every day.", "他每天踢足球。"),
    ("Let's play together!", "我们一起玩吧！"), ("I can jump high.", "我能跳得很高。"), ("Running is fun.", "跑步很有趣。"), ("We win the match.", "我们赢了比赛。"),
    ("Can you help me?", "你能帮我吗？"), ("What do you do at home?", "你在家里做什么？"), ("I help my mother cook.", "我帮妈妈做饭。"), ("I can clean my room.", "我会打扫房间。"),
    ("She washes the dishes.", "她洗碗。"), ("Let's do housework together.", "我们一起做家务吧。"), ("I sweep the floor.", "我扫地。"), ("He makes the bed.", "他整理床铺。"),
    ("You're a good helper.", "你是个好帮手。"), ("I can wash clothes.", "我会洗衣服。"), ("My father cooks dinner.", "我爸爸做晚饭。"),
    ("What's the weather like today?", "今天天气怎么样？"), ("It's sunny and warm.", "天气晴朗又温暖。"), ("Is it cold outside?", "外面冷吗？"), ("Yes, it is.", "是的，冷。"),
    ("No, it isn't.", "不，不冷。"), ("It's rainy. Take your umbrella.", "下雨了，带上你的雨伞。"), ("It's windy and cool.", "有风又凉爽。"), ("It's snowing! Let's make a snowman.", "下雪了！我们堆雪人吧。"),
    ("It's hot in summer.", "夏天很热。"), ("It's cloudy today.", "今天多云。"), ("It's 25 degrees.", "气温是 25 度。"),
    ("What's your favourite season?", "你最喜欢哪个季节？"), ("I like spring best.", "我最喜欢春天。"), ("It's warm in spring.", "春天很温暖。"), ("Flowers are everywhere.", "到处都是花。"),
    ("I can go swimming in summer.", "夏天我可以去游泳。"), ("Autumn is golden.", "秋天是金色的。"), ("Leaves fall from the trees.", "树叶从树上落下来。"), ("Winter is white.", "冬天是白色的。"),
    ("We can make a snowman in winter.", "冬天我们可以堆雪人。"), ("I fly kites in spring.", "我在春天放风筝。"), ("We have a picnic in autumn.", "我们在秋天野餐。"), ("Four seasons make a year.", "四个季节构成一年。"),
    ("Let's go to the park!", "我们去公园吧！"), ("Where are you going?", "你要去哪里？"), ("How do you go to school?", "你怎么去上学？"), ("I go to school by bike.", "我骑自行车去上学。"),
    ("I go to school on foot.", "我步行去上学。"), ("Let's go by bus.", "我们坐公共汽车去吧。"), ("It's far from here.", "离这儿很远。"), ("It's near my home.", "在我家附近。"),
    ("Have a good trip!", "祝你旅途愉快！"), ("See you at the station.", "车站见。"), ("Where is the ticket?", "票在哪里？"), ("We go to the zoo by car.", "我们坐小汽车去动物园。"),
    ("Excuse me, where is the zoo?", "打扰一下，动物园在哪里？"), ("Go straight on.", "一直往前走。"), ("Turn left at the corner.", "在拐角处向左转。"), ("Turn right at the crossing.", "在十字路口向右转。"),
    ("It's next to the park.", "它在公园旁边。"), ("It's between the bank and the hotel.", "它在银行和旅馆之间。"), ("Is it far from here?", "它离这儿远吗？"), ("Thank you very much.", "非常感谢你。"),
    ("You're welcome.", "不客气。"), ("How can I get to the library?", "我怎么去图书馆？"), ("The hospital is on your right.", "医院在你的右边。"), ("I can find the way with a map.", "有地图我能找到路。"),
    ("It's behind the school.", "它在学校后面。"), ("It's in front of the cinema.", "它在电影院前面。"),
]

_GRAMMAR = [
    ("I ____ a student.（填 am、is 或 are）", "am", ["is", "are", "be"], "主语是 I 时用 am。"),
    ("She ____ my sister.（填 am、is 或 are）", "is", ["am", "are", "be"], "主语是第三人称单数时用 is。"),
    ("They ____ my friends.（填 am、is 或 are）", "are", ["am", "is", "be"], "主语是复数时用 are。"),
    ("There ____ a book on the desk.（填 is 或 are）", "is", ["are", "am", "be"], "a book 是单数，用 There is。"),
    ("There ____ two cats under the tree.（填 is 或 are）", "are", ["is", "am", "be"], "two cats 是复数，用 There are。"),
    ("There ____ some milk in the glass.（填 is 或 are）", "is", ["are", "am", "be"], "milk 是不可数名词，用 There is。"),
    ("____ you like football?（填 Do 或 Does）", "Do", ["Does", "Is", "Are"], "主语 you 用 Do 提问。"),
    ("____ he like swimming?（填 Do 或 Does）", "Does", ["Do", "Is", "Are"], "主语 he 是第三人称单数，用 Does。"),
    ("I like ____ football.（填 play、playing 或 plays）", "playing", ["play", "plays", "played"], "like 后面接动词 -ing 形式，表示喜欢做某事。"),
    ("She ____ playing basketball.（填 like 或 likes）", "likes", ["like", "liking", "is like"], "主语 she 是第三人称单数，动词加 s。"),
    ("Can you ____? Yes, I can.（填 swim 或 swimming）", "swim", ["swimming", "swims", "swam"], "情态动词 can 后面用动词原形。"),
    ("Let's ____ to the park.（填 go、goes 或 going）", "go", ["goes", "going", "went"], "Let's 后面用动词原形。"),
    ("It's ____ umbrella.（填 a 或 an）", "an", ["a", "the", "不填"], "umbrella 以元音音素开头，用 an。"),
    ("This is ____ old building.（填 a 或 an）", "an", ["a", "the", "不填"], "old 以元音音素开头，用 an。"),
    ("It's ____ apple.（填 a 或 an）", "an", ["a", "the", "不填"], "apple 以元音音素开头，用 an。"),
    ("I go to school ____ bike.（填 by、on 或 in）", "by", ["on", "in", "with"], "骑自行车用 by bike，中间不加冠词。"),
    ("I go to school ____ foot.（填 by、on 或 with）", "on", ["by", "with", "in"], "步行用 on foot，这是固定搭配。"),
    ("We go there ____ foot.（填 by、on 或 in）", "on", ["by", "in", "with"], "步行用 on foot。"),
    ("What's the weather ____ today?（填 like、likes 或 /）", "like", ["likes", "/", "love"], "问天气用 What's the weather like?"),
    ("____ it cold outside? Yes, it is.（填 Is、Does 或 Do）", "Is", ["Does", "Do", "Are"], "It 后面用 Is 提问，回答 Yes, it is.。"),
    ("It's warm ____ spring.（填 in、on 或 at）", "in", ["on", "at", "to"], "季节前面用介词 in。"),
    ("I fly kites ____ Sunday.（填 on、in 或 at）", "on", ["in", "at", "to"], "在星期几前面用介词 on。"),
    ("I get up ____ seven.（填 at、in 或 on）", "at", ["in", "on", "to"], "在具体时刻前面用介词 at。"),
    ("____ do you go to the zoo? By bus.（填 How、What 或 Where）", "How", ["What", "Where", "Who"], "回答 By bus 说明出行方式，用 How 提问。"),
    ("____ is the zoo? It's next to the park.（填 Where、What 或 Who）", "Where", ["What", "Who", "How"], "回答的是地点，用 Where 提问。"),
    ("Turn left ____ the crossing.（填 at、in 或 on）", "at", ["in", "on", "to"], "在十字路口用 at the crossing。"),
    ("The bank is ____ the hotel and the cinema.（填 between、behind 或 on）", "between", ["behind", "on", "under"], "两者之间用 between ... and ...。"),
    ("How many ____ are there in your class?（填 student 或 students）", "students", ["student", "student's", "a student"], "How many 后面接可数名词复数。"),
    ("The leaves ____ yellow in autumn.（填 is 或 are）", "are", ["is", "am", "be"], "leaves 是复数，用 are。"),
    ("I can ____ dinner.（填 cook 或 cooking）", "cook", ["cooking", "cooks", "cooked"], "情态动词 can 后面用动词原形。"),
    ("She ____ to school every day.（填 go 或 goes）", "goes", ["go", "going", "went"], "主语 she 是第三人称单数，动词用 goes。"),
    ("What's ____ favourite season?（填 you 或 your）", "your", ["you", "I", "me"], "后面接名词，要用形容词性物主代词 your。"),
    ("____ season do you like best?（填 What、Where 或 Who）", "What", ["Where", "Who", "How"], "对季节提问用 What season。"),
    ("It's cold. ____ on your coat.（填 Put、Puts 或 Putting）", "Put", ["Puts", "Putting", "To put"], "祈使句以动词原形开头。"),
    ("I help my mother ____ the room.（填 clean、cleans 或 cleaning）", "clean", ["cleans", "cleaning", "cleaned"], "help somebody (to) do，用动词原形。"),
    ("Let's ____ a snowman.（填 make、makes 或 making）", "make", ["makes", "making", "made"], "Let's 后面用动词原形。"),
    ("____ you like rainy days? No, I don't.（填 Do、Does 或 Is）", "Do", ["Does", "Is", "Are"], "回答 No, I don't. 说明用 Do 提问。"),
    ("Is it sunny today? Yes, ____.（填 it is、it isn't 或 I do）", "it is", ["it isn't", "I do", "it does"], "Is 开头的一般疑问句，肯定回答是 Yes, it is.。"),
    ("Does he ____ the floor?（填 sweep、sweeps 或 sweeping）", "sweep", ["sweeps", "sweeping", "swept"], "Does 提问时，后面的动词用原形。"),
    ("____ left at the corner.（填 Turn、Turns 或 Turning）", "Turn", ["Turns", "Turning", "To turn"], "指路的祈使句以动词原形开头。"),
    ("Thank you very much. — ____.（填 You're welcome、OK 或 Goodbye）", "You're welcome", ["OK", "Goodbye", "Thank you"], "别人感谢你时，用 You're welcome. 表示不客气。"),
    ("____ is the weather like in summer? It's hot.（填 What、How 或 Where）", "What", ["How", "Where", "Who"], "问天气用 What's the weather like?"),
    ("In winter, it ____.（填 snow、snows 或 snowing）", "snows", ["snow", "snowing", "snowed"], "主语 it 是第三人称单数，一般现在时动词加 s。"),
    ("There are four ____ in a year.（填 season 或 seasons）", "seasons", ["season", "a season", "season's"], "four 后面接名词复数。"),
    ("My favourite sport ____ football.（填 is、are 或 am）", "is", ["are", "am", "be"], "主语 sport 是单数，用 is。"),
    ("____ they go to the park by bus?（填 Do、Does 或 Is）", "Do", ["Does", "Is", "Are"], "主语 they 是复数，用 Do 提问。"),
    ("Where ____ you from?（填 are、is 或 am）", "are", ["is", "am", "be"], "主语 you 用 are。"),
    ("I'm ____ China.（填 from、of 或 at）", "from", ["of", "at", "to"], "be from 表示来自。"),
    ("Look at the clouds. It's going to ____.（填 rain、rains 或 raining）", "rain", ["rains", "raining", "rained"], "be going to 后面用动词原形。"),
    ("____ I help you?（填 Can、Am 或 Is）", "Can", ["Am", "Is", "Are"], "表示主动提供帮助用 Can I help you?"),
]


def w(s):
    out = []
    for item in s.split("|"):
        en, zh = item.strip().rsplit(" ", 1)
        out.append((en, zh))
    return out


def build():
    cats = []
    words = []
    for name, s in _UNITS:
        ws = w(s)
        cats.append((name, [x[0] for x in ws]))
        words += ws
    return {"words": words, "verbs": _VERBS, "sentences": _SENT, "grammar": _GRAMMAR, "categories": cats}


# ==================== 补充题型（对话应答、短文理解） ====================

_NAMES = ["Amy", "Sam", "Lingling", "Tom", "Daming", "Lucy", "John", "Mike", "Lily", "Bob"]


def _zh(en):
    return dict(_SENT)[en]


def dialogue():
    """对话应答：给出问句，选择合适的答语（或反之）。"""
    pairs = [("What's your favourite sport?", ["I like playing football."], ["It's sunny and warm.", "I go to school by bike."]),
             ("Do you like swimming?", ["Yes, I do.", "No, I don't."], ["Yes, it is.", "It's next to the park."]),
             ("Can you help me?", ["Let's do housework together."], ["It's hot in summer.", "See you at the station."]),
             ("What's the weather like today?", ["It's sunny and warm.", "It's cloudy today.", "It's windy and cool."], ["I like spring best.", "It's next to the park."]),
             ("Is it cold outside?", ["Yes, it is.", "No, it isn't."], ["Yes, I do.", "Yes, I can't."]),
             ("What's your favourite season?", ["I like spring best."], ["It's sunny and warm.", "By bus."]),
             ("How do you go to school?", ["I go to school by bike.", "I go to school on foot."], ["I go to the park.", "It's warm in spring."]),
             ("Where are you going?", ["Let's go to the park!"], ["It's rainy.", "No, I don't."]),
             ("Excuse me, where is the zoo?", ["Go straight on.", "Turn left at the corner.", "It's next to the park."], ["It's far from here.", "Thank you very much."]),
             ("How can I get to the library?", ["Go straight on.", "Turn right at the crossing."], ["You're welcome.", "It's 25 degrees."]),
             ("Is it far from here?", ["Yes, it is.", "No, it isn't."], ["Yes, I do.", "You're welcome."]),
             ("Thank you very much.", ["You're welcome."], ["Go straight on.", "Yes, it is."]),
             ("How many seasons are there in a year?", ["Four seasons make a year."], ["It's golden.", "I like spring best."]),
             ("What do you do at home?", ["I sweep the floor.", "I can wash clothes.", "I help my mother cook."], ["I go to school by bike.", "It's sunny today."]),
             ("What season is golden?", ["Autumn is golden."], ["Spring is warm.", "Winter is white."]),
             ("What can you do in winter?", ["We can make a snowman in winter."], ["We have a picnic in autumn.", "I fly kites in spring."])]
    q, rights, wrongs = C(pairs)
    ans = C(rights)
    w3 = S(wrongs, 3) if len(wrongs) >= 3 else None
    if not w3:
        return None
    if random.random() < 0.5:
        return "— %s\n— ____" % q, ans, w3, 3, "根据问句的意思选择合适的答语。"
    return "— ____\n— %s" % ans, q, S([p[0] for p in pairs if p[0] != q], 3), 3, "根据答语的意思选择合适的问句。"


_SEASON = {"spring": ("warm", "fly kites", "green"), "summer": ("hot", "go swimming", "green"), "autumn": ("cool", "have a picnic", "golden"), "winter": ("cold", "make a snowman", "white")}
_WAY = {"by bike": "bike", "on foot": "walk", "by bus": "bus", "by car": "car"}


def passage():
    """短文理解：根据短文内容选择正确答案。"""
    name = C(_NAMES)
    age = R(8, 11)
    season = C(list(_SEASON))
    adj, act, color = _SEASON[season]
    way = C(["by bike", "on foot", "by bus", "by car"])
    sport = C(["playing football", "playing basketball", "swimming", "running"])
    text = ("Hello! I'm %s. I'm %d years old. I'm a pupil. My favourite season is %s. It's %s and %s. I can %s in %s. "
            "I go to school %s every day. I like %s after school.") % (name, age, season, adj, color, act, season, way, sport)
    k = R(1, 5)
    if k == 1:
        return text + "\n\nWhat's %s's favourite season?" % name, season, [s for s in _SEASON if s != season], 3, "短文第二句说明：My favourite season is %s." % season
    if k == 2:
        return text + "\n\nHow does %s go to school?" % name, way, [x for x in _WAY if x != way][:3], 3, "短文说我每天 %s 去上学。" % way
    if k == 3:
        return text + "\n\nWhat can %s do in %s?" % (name, season), act, [v[1] for v in _SEASON.values() if v[1] != act] + ["do homework"], 3, "短文说我可以在%s%s。" % (season, act)
    if k == 4:
        return text + "\n\nHow old is %s?" % name, "%d" % age, ["%d" % (age + 1), "%d" % (age - 1), "%d" % (age + 2)], 3, "短文第一句说明：I'm %d years old." % age
    return text + "\n\nWhat does %s like doing after school?" % name, sport, [s for s in ["playing football", "playing basketball", "swimming", "running"] if s != sport], 3, "短文最后一句说明了放学后喜欢的运动。"


def extra():
    return {"1": [], "2": [dialogue], "3": [dialogue, passage, passage]}
