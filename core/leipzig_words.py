"""
Стандартный словарь Лейпциг-Джакарты (100 базовых слов) для языков-шаблонов.

Каждый элемент кортежа: (ru, en, zh, ru_ipa, en_ipa, zh_pinyin, pos_id).
pos_id соответствует PartOfSpeech.id из templates._POS (noun/verb/adjective).
"""
from __future__ import annotations

from core.model import Word

# ru, en, zh, ru_ipa, en_ipa, zh_pinyin, pos
_DATA = [
    ("рука",    "hand",    "手",    "rʊˈka",      "hænd",      "shǒu",      "noun"),
    ("левый",   "left",    "左",    "ˈlʲevɨj",    "left",      "zuǒ",       "adjective"),
    ("правый",  "right",   "右",    "ˈpravɨj",    "raɪt",      "yòu",       "adjective"),
    ("нога",    "foot",    "脚",    "nɐˈɡa",      "fʊt",       "jiǎo",      "noun"),
    ("колено",  "knee",    "膝盖",  "kɐˈlʲenə",   "niː",       "xīgài",     "noun"),
    ("идти",    "walk",    "走路",  "ɪˈtʲːi",     "wɔːk",      "zǒulù",     "verb"),
    ("дорога",  "road",    "路",    "dɐˈroɡə",    "roʊd",      "lù",        "noun"),
    ("прийти",  "come",    "来",    "prʲɪjˈtʲi",  "kʌm",       "lái",       "verb"),
    ("лежать",  "lie",     "躺",    "lʲɪˈʐatʲ",   "laɪ",       "tǎng",      "verb"),
    ("сидеть",  "sit",     "坐",    "sʲɪˈdʲetʲ",  "sɪt",       "zuò",       "verb"),
    ("стоять",  "stand",   "站",    "stɐˈjætʲ",   "stænd",     "zhàn",      "verb"),
    ("человек", "person",  "人",    "t͡ɕɪlɐˈvʲek", "ˈpɜːrsn",  "rén",       "noun"),
    ("мужчина", "man",     "男人",  "mʊˈɕːinə",   "mæn",       "nánrén",    "noun"),
    ("женщина", "woman",   "女人",  "ˈʐɛnʲɕːɪnə", "ˈwʊmən",   "nǚrén",     "noun"),
    ("ребёнок", "child",   "孩子",  "rʲɪˈbʲɵnək", "tʃaɪld",    "háizi",     "noun"),
    ("муж",     "husband", "丈夫",  "muʂ",        "ˈhʌzbənd",  "zhàngfu",   "noun"),
    ("жена",    "wife",    "妻子",  "ʐɨˈna",      "waɪf",      "qīzi",      "noun"),
    ("мать",    "mother",  "母亲",  "matʲ",       "ˈmʌðər",    "mǔqīn",     "noun"),
    ("отец",    "father",  "父亲",  "ɐˈtʲet͡s",    "ˈfɑːðər",   "fùqīn",     "noun"),
    ("дом",     "house",   "房子",  "dom",        "haʊs",      "fángzi",    "noun"),
    ("живот",   "belly",   "肚子",  "ʐɨˈvot",     "ˈbeli",     "dùzi",      "noun"),
    ("шея",     "neck",    "脖子",  "ˈʂejə",      "nek",       "bózi",      "noun"),
    ("грудь",   "breast",  "胸",    "ɡrutʲ",      "brest",     "xiōng",     "noun"),
    ("сердце",  "heart",   "心",    "ˈsʲert͡sə",  "hɑːrt",     "xīn",       "noun"),
    ("печень",  "liver",   "肝",    "ˈpʲet͡ɕɪnʲ", "ˈlɪvər",    "gān",       "noun"),
    ("пить",    "drink",   "喝",    "pʲitʲ",      "drɪŋk",     "hē",        "verb"),
    ("есть",    "eat",     "吃",    "jesʲtʲ",     "iːt",       "chī",       "verb"),
    ("кусать",  "bite",    "咬",    "kʊˈsatʲ",    "baɪt",      "yǎo",       "verb"),
    ("видеть",  "see",     "看",    "ˈvʲidʲɪtʲ",  "siː",       "kàn",       "verb"),
    ("слышать", "hear",    "听",    "ˈslɨʂətʲ",   "hɪr",       "tīng",      "verb"),
    ("знать",   "know",    "知道",  "znatʲ",      "noʊ",       "zhīdào",    "verb"),
    ("спать",   "sleep",   "睡觉",  "spatʲ",      "sliːp",     "shuìjiào",  "verb"),
    ("умирать", "die",     "死",    "ʊmʲɪˈratʲ",  "daɪ",       "sǐ",        "verb"),
    ("убивать", "kill",    "杀",    "ʊbʲɪˈvatʲ",  "kɪl",       "shā",       "verb"),
    ("плавать", "swim",    "游泳",  "ˈplavətʲ",   "swɪm",      "yóuyǒng",   "verb"),
    ("летать",  "fly",     "飞",    "lʲɪˈtatʲ",   "flaɪ",      "fēi",       "verb"),
    ("идти",    "go",      "走",    "ɪˈtʲːi",     "ɡoʊ",       "zǒu",       "verb"),
    ("приходить", "come",  "来",    "prʲɪxɐˈdʲitʲ", "kʌm",    "lái",       "verb"),
    ("лежать",  "lie down", "躺下", "lʲɪˈʐatʲ",   "laɪ",       "tǎngxià",   "verb"),
    ("солнце",  "sun",     "太阳",  "ˈsont͡sə",    "sʌn",       "tàiyáng",   "noun"),
    ("луна",    "moon",    "月亮",  "lʊˈna",      "muːn",      "yuèliang",  "noun"),
    ("звезда",  "star",    "星星",  "zvʲɪˈzda",   "stɑːr",     "xīngxing",  "noun"),
    ("вода",    "water",   "水",    "vɐˈda",      "ˈwɔːtər",   "shuǐ",      "noun"),
    ("дождь",   "rain",    "雨",    "doɕː",       "reɪn",      "yǔ",        "noun"),
    ("камень",  "stone",   "石头",  "ˈkamʲɪnʲ",   "stoʊn",     "shítou",    "noun"),
    ("песок",   "sand",    "沙子",  "pʲɪˈsok",    "sænd",      "shāzi",     "noun"),
    ("земля",   "earth",   "土",    "zʲɪˈmlʲa",   "ɜːrθ",      "tǔ",        "noun"),
    ("облако",  "cloud",   "云",    "ˈobləkə",    "klaʊd",     "yún",       "noun"),
    ("дым",     "smoke",   "烟",    "dɨm",        "smoʊk",     "yān",       "noun"),
    ("огонь",   "fire",    "火",    "ɐˈɡonʲ",     "ˈfaɪər",    "huǒ",       "noun"),
    ("пепел",   "ash",     "灰",    "ˈpʲepʲɪl",   "æʃ",        "huī",       "noun"),
    ("гореть",  "burn",    "烧",    "ɡɐˈrʲetʲ",   "bɜːrn",     "shāo",      "verb"),
    ("тропа",   "path",    "小路",  "trɐˈpa",     "pæθ",       "xiǎolù",    "noun"),
    ("гора",    "mountain", "山",   "ɡɐˈra",      "ˈmaʊntn",   "shān",      "noun"),
    ("красный", "red",     "红",    "ˈkrasnɨj",   "red",       "hóng",      "adjective"),
    ("зелёный", "green",   "绿",    "zʲɪˈlʲɵnɨj", "ɡriːn",     "lǜ",        "adjective"),
    ("жёлтый",  "yellow",  "黄",    "ˈʐoltɨj",    "ˈjeloʊ",    "huáng",     "adjective"),
    ("белый",   "white",   "白",    "ˈbʲelɨj",    "waɪt",      "bái",       "adjective"),
    ("чёрный",  "black",   "黑",    "ˈt͡ɕɵrnɨj",  "blæk",      "hēi",       "adjective"),
    ("ночь",    "night",   "夜",    "not͡ɕ",      "naɪt",      "yè",        "noun"),
    ("горячий", "hot",     "热",    "ɡɐˈrʲæt͡ɕɪj", "hɑːt",     "rè",        "adjective"),
    ("холодный", "cold",   "冷",    "xɐˈlodnɨj",  "koʊld",     "lěng",      "adjective"),
    ("полный",  "full",    "满",    "ˈpolnɨj",    "fʊl",       "mǎn",       "adjective"),
    ("новый",   "new",     "新",    "ˈnovɨj",     "nuː",       "xīn",       "adjective"),
    ("хороший", "good",    "好",    "xɐˈroʂɨj",   "ɡʊd",       "hǎo",       "adjective"),
    ("круглый", "round",   "圆",    "ˈkruɡlɨj",   "raʊnd",     "yuán",      "adjective"),
    ("сухой",   "dry",     "干",    "sʊˈxoj",     "draɪ",      "gān",       "adjective"),
    ("имя",     "name",    "名字",  "ˈimʲə",      "neɪm",      "míngzi",    "noun"),
    ("говорить", "say",    "说",    "ɡəvɐˈrʲitʲ", "seɪ",       "shuō",      "verb"),
    ("петь",    "sing",    "唱",    "pʲetʲ",      "sɪŋ",       "chàng",     "verb"),
    ("играть",  "play",    "玩",    "ɪˈɡratʲ",    "pleɪ",      "wán",       "verb"),
    ("плавать", "float",   "浮",    "ˈplavətʲ",   "floʊt",     "fú",        "verb"),
    ("течь",    "flow",    "流",    "tʲet͡ɕ",     "floʊ",      "liú",       "verb"),
    ("замерзать", "freeze", "结冰", "zəmʲɪrˈzatʲ", "friːz",    "jiébīng",   "verb"),
    ("набухать", "swell",  "肿",    "nəbʊˈxatʲ",  "swel",      "zhǒng",     "verb"),
    ("солнце",  "sun",     "太阳",  "ˈsont͡sə",    "sʌn",       "tàiyáng",   "noun"),
    ("дерево",  "tree",    "树",    "ˈdʲerʲɪvə",  "triː",      "shù",       "noun"),
    ("палка",   "stick",   "棍子",  "ˈpalkə",     "stɪk",      "gùnzi",     "noun"),
    ("фрукт",   "fruit",   "水果",  "frukt",      "fruːt",     "shuǐguǒ",   "noun"),
    ("семя",    "seed",    "种子",  "ˈsʲemʲə",    "siːd",      "zhǒngzi",   "noun"),
    ("лист",    "leaf",    "叶子",  "lʲist",      "liːf",      "yèzi",      "noun"),
    ("корень",  "root",    "根",    "ˈkorʲɪnʲ",   "ruːt",      "gēn",       "noun"),
    ("кора",    "bark",    "树皮",  "kɐˈra",      "bɑːrk",     "shùpí",     "noun"),
    ("цветок",  "flower",  "花",    "t͡svʲɪˈtok",  "ˈflaʊər",  "huā",       "noun"),
    ("трава",   "grass",   "草",    "trɐˈva",     "ɡræs",      "cǎo",       "noun"),
    ("верёвка", "rope",    "绳子",  "vʲɪˈrʲɵfkə", "roʊp",      "shéngzi",   "noun"),
    ("кожа",    "skin",    "皮肤",  "ˈkoʐə",      "skɪn",      "pífū",      "noun"),
    ("мясо",    "meat",    "肉",    "ˈmʲasə",     "miːt",      "ròu",       "noun"),
    ("кровь",   "blood",   "血",    "krofʲ",      "blʌd",      "xuè",       "noun"),
    ("кость",   "bone",    "骨头",  "kosʲtʲ",     "boʊn",      "gǔtou",     "noun"),
    ("жир",     "fat",     "脂肪",  "ʐɨr",        "fæt",       "zhīfáng",   "noun"),
    ("яйцо",    "egg",     "鸡蛋",  "jɪjˈt͡so",    "eɡ",        "jīdàn",     "noun"),
    ("рог",     "horn",    "角",    "rok",        "hɔːrn",     "jiǎo",      "noun"),
    ("хвост",   "tail",    "尾巴",  "xvost",      "teɪl",      "wěiba",     "noun"),
    ("перо",    "feather", "羽毛",  "pʲɪˈro",     "ˈfeðər",    "yǔmáo",     "noun"),
    ("волос",   "hair",    "头发",  "ˈvoləs",     "her",       "tóufa",     "noun"),
    ("голова",  "head",    "头",    "ɡəlɐˈva",    "hed",       "tóu",       "noun"),
    ("ухо",     "ear",     "耳朵",  "ˈuxə",       "ɪr",        "ěrduo",     "noun"),
    ("глаз",    "eye",     "眼睛",  "ɡlas",       "aɪ",        "yǎnjing",   "noun"),
    ("нос",     "nose",    "鼻子",  "nos",        "noʊz",      "bízi",      "noun"),
]


# Род и одушевлённость русских существительных (для корректного склонения)
_NOUN_GENDER = {
    "рука": ("f", "inanim"), "нога": ("f", "inanim"), "колено": ("n", "inanim"),
    "дорога": ("f", "inanim"), "человек": ("m", "anim"), "мужчина": ("m", "anim"),
    "женщина": ("f", "anim"), "ребёнок": ("m", "anim"), "муж": ("m", "anim"),
    "жена": ("f", "anim"), "мать": ("f", "anim"), "отец": ("m", "anim"),
    "дом": ("m", "inanim"), "живот": ("m", "inanim"), "шея": ("f", "inanim"),
    "грудь": ("f", "inanim"), "сердце": ("n", "inanim"), "печень": ("f", "inanim"),
    "солнце": ("n", "inanim"), "луна": ("f", "inanim"), "звезда": ("f", "inanim"),
    "вода": ("f", "inanim"), "дождь": ("m", "inanim"), "камень": ("m", "inanim"),
    "песок": ("m", "inanim"), "земля": ("f", "inanim"), "облако": ("n", "inanim"),
    "дым": ("m", "inanim"), "огонь": ("m", "inanim"), "пепел": ("m", "inanim"),
    "тропа": ("f", "inanim"), "гора": ("f", "inanim"), "ночь": ("f", "inanim"),
    "имя": ("n", "inanim"), "дерево": ("n", "inanim"), "палка": ("f", "inanim"),
    "фрукт": ("m", "inanim"), "семя": ("n", "inanim"), "лист": ("m", "inanim"),
    "корень": ("m", "inanim"), "кора": ("f", "inanim"), "цветок": ("m", "inanim"),
    "трава": ("f", "inanim"), "верёвка": ("f", "inanim"), "кожа": ("f", "inanim"),
    "мясо": ("n", "inanim"), "кровь": ("f", "inanim"), "кость": ("f", "inanim"),
    "жир": ("m", "inanim"), "яйцо": ("n", "inanim"), "рог": ("m", "inanim"),
    "хвост": ("m", "inanim"), "перо": ("n", "inanim"), "волос": ("m", "inanim"),
    "голова": ("f", "inanim"), "ухо": ("n", "inanim"), "глаз": ("m", "inanim"),
    "нос": ("m", "inanim"),
}


def leipzig_words(lang: str) -> list[Word]:
    """Полный словарь Лейпцига для языка-шаблона (conword на языке, localword=ru)."""
    out: list[Word] = []
    for ru, en, zh, ru_ipa, en_ipa, zh_py, pos in _DATA:
        if lang == "ru":
            con, pron = ru, ru_ipa
        elif lang == "zh":
            con, pron = zh, zh_py
        else:
            con, pron = en, en_ipa
        gender, animacy = _NOUN_GENDER.get(ru, ("", "")) if pos == "noun" else ("", "")
        out.append(Word(conword=con, localword=ru, pos_id=pos,
                        pronunciation=pron, definition=en,
                        gender=gender, animacy=animacy))
    return out
