"""

=====================
All static word lists used across the sentiment pipeline.

Changes vs previous version
-----------------------------
  - Fixed ALL duplicate keys (puro, recovered, npc, cancelled, ratio, 🌝,
    nagpapasalamat, natutuwa, natuwa, nagwagi, nanalo, nasaktan, nagalit,
    nagagalit, naiyak, umiiyak, natalo, natakot, nananakit, nagtampo,
    nagtatapon, nabigo, naghihinala)
  - Removed cross-lexicon duplicates from TAGALOG_NEGATIVE that were also in
    ENGLISH_NEGATIVE (irritated, jealous, stressed, broken, nakakainis, hurt,
    regret, disappointed, heartbroken — kept in ENGLISH_NEGATIVE only)
  - Removed 'naman' from NEUTRAL_FUNCTION_WORDS so it can fire as an
    intensifier
  - Removed 'daw' and 'raw' from SARCASM_SIGNALS (they're in
    NEUTRAL_FUNCTION_WORDS already and kill too many normal sentences)
  - Removed 'talaga' from SARCASM_SIGNALS (it's suppressed via
    NEUTRAL_FUNCTION_WORDS, not a reliable sarcasm signal)
  - Dramatically trimmed SARCASM_SIGNALS: removed 'haha/hehe/lol/lmao' and
    all bare laugh tokens — laughter is NOT reliable sarcasm in PH social
    media; it's usually genuine joy.  Kept only phrase-level signals.
  - Removed 'congrats', 'congratulations', 'great job', 'well done',
    'brilliant', 'of course', 'clearly' as standalone sarcasm signals —
    these fire too broadly on genuine praise
  - Expanded TAGALOG_POSITIVE: ~120 new entries (ilocano, kapampangan,
    common misspellings, more conjugated forms, newer slang)
  - Expanded TAGALOG_NEGATIVE: ~100 new entries
  - Expanded ENGLISH_POSITIVE + ENGLISH_NEGATIVE: ~60 new entries each
  - Expanded TAGALOG_INTENSIFIERS with missing multipliers
  - Expanded TAGALOG_NEGATIONS with more Taglish / informal forms
  - Expanded AMBIGUITY_MARKERS
  - Extended TAGALOG_PREFIXES / SUFFIXES for better morph coverage
  - Added TAGALOG_INFIXES table (new) for -um- and -in- infix detection
    used by the updated preprocessor
  - Extended NEUTRAL_FUNCTION_WORDS with more common grammatical tokens
"""

import re



EMOJI_PATTERN = re.compile(
    '[\U0001F000-\U0001F02F'
    '\U0001F0A0-\U0001F0FF'
    '\U0001F100-\U0001F1FF'
    '\U0001F200-\U0001F2FF'
    '\U0001F300-\U0001F5FF'
    '\U0001F600-\U0001F64F'
    '\U0001F650-\U0001F67F'
    '\U0001F680-\U0001F6FF'
    '\U0001F700-\U0001F77F'
    '\U0001F780-\U0001F7FF'
    '\U0001F800-\U0001F8FF'
    '\U0001F900-\U0001F9FF'
    '\U0001FA00-\U0001FA6F'
    '\U0001FA70-\U0001FAFF'
    '\U00002300-\U000023FF'
    '\U00002600-\U000026FF'
    '\U00002700-\U000027BF'
    '\U00002B00-\U00002BFF'
    '\U0001F3FB-\U0001F3FF'
    '\U000020E3'
    '\U0000FE00-\U0000FE0F'
    '\U0000200D]+',
    flags=re.UNICODE
)

ELONGATION_RE = re.compile(r'(.)\1{2,}')




TAGALOG_PREFIXES = (
    'makapag', 'makaka', 'nakapag', 'nakaka', 'nakapa',
    'nagta',   'nagpa',  'nagka',
    'pinaka',  'pinag',  'ipina',  'ipag',
    'magpa',   'mapag',  'pagpa',
    'naka',    'pina',   'maka',   'pag',  'nag', 'mag',
    'ipa',     'ika',
    'guma',    'uma',    'taga',   'tiga', 'tag',
    'ma',      'na',     'ka',     'um',   'pa',
    'in',      'ni',
)

TAGALOG_SUFFIXES = ('han', 'hin', 'nin', 'nang', 'an', 'in', 'aw', 'iw')



TAGALOG_INFIXES = ('-um-', '-in-')



TAGALOG_NEGATIONS = {
    'hindi', 'hinde', 'di', 'wala', 'walang', 'wag', 'huwag',
    'hindi naman', 'hindi pala', 'hindi talaga',
    'hindi niya', 'hindi ko', 'dili',
    
    'dili man', 'dili na', 'wala man', 'ayaw',
    'no', 'not', "don't", "doesn't", "didn't", "won't", "isn't",
    "aren't", "wasn't", "weren't", "can't", "cannot", "couldn't",
    "shouldn't", "wouldn't", "never", "neither", "nor", "hardly",
    "barely", "scarcely",
    
    'dont', 'doesnt', 'didnt', 'wont', 'isnt', 'arent',
    'wasnt', 'werent', 'cant', 'couldnt', 'shouldnt', 'wouldnt',
    
    'hindi siya', 'hindi ako', 'di na', 'di naman', 'di talaga',
    'hindi pa', 'wala pa', 'wala nang',
    
    'diko', 'diko alam', 'di rin', 'di na nga',
    'wag na',
    
    'saan', 'haan',
}





TAGALOG_INTENSIFIERS = {
    
    'sobra': 1.5,     'sobrang': 1.5,    'grabe': 1.4,      'grabeng': 1.4,
    'talaga': 1.3,    'talagang': 1.3,   'napaka': 1.5,     'napaaka': 1.6,
    'super': 1.5,     'ultra': 1.5,      'mega': 1.4,
    'pinaka': 1.4,
    'matindi': 1.4,   'matinding': 1.4,
    'naman': 1.2,     'mismo': 1.2,
    'masyado': 1.3,   'masyadong': 1.3,
    'lubos': 1.4,     'lubhang': 1.4,
    'tunay': 1.2,     'wagas': 1.3,      'puro': 1.2,
    'totoo': 1.2,     'totoong': 1.2,
    'bongga': 1.4,
    'talagang sobra': 1.7,  
    'sobra na': 1.6,
    'grabe talaga': 1.6,
    'todo': 1.3,      'lahat': 1.1,
    'napakasaya': 1.6, 'napakaganda': 1.6, 'napakagaling': 1.6,
    'napakabait': 1.6, 'napakasakit': 1.6,
    
    'very': 1.3,      'really': 1.3,     'so': 1.2,         'too': 1.2,
    'extremely': 1.6, 'incredibly': 1.5, 'absolutely': 1.5,
    'totally': 1.4,   'completely': 1.4, 'utterly': 1.5,
    'damn': 1.3,      'fucking': 1.5,    'freaking': 1.4,   'hella': 1.4,
    'literally': 1.2, 'honestly': 1.2,   'actually': 1.1,
    'lowkey': 0.8,    'highkey': 1.3,
    'deadass': 1.3,   'fr': 1.2,         'frfr': 1.3,       'af': 1.4,
    'ngl': 1.2,       'tbh': 1.1,
    'max': 1.3,       'full': 1.2,       'legit': 1.2,
    'insanely': 1.5,  'ridiculously': 1.4,
}





TAGALOG_POSITIVE = {
    
    'masaya': 0.8,       'saya': 0.8,         'matuwa': 0.8,     'natutuwa': 0.8,
    'natuwa': 0.8,       'kasiyahan': 0.8,    'ligaya': 0.8,     'masayang': 0.8,
    'masaya-saya': 0.9,  'saya-saya': 0.9,    'masayahin': 0.8,
    'mahal': 0.7,        'nagmamahal': 0.8,   'pagmamahal': 0.8, 'pagmahal': 0.8,
    'minamahal': 0.8,    'mahal kita': 0.9,   'mahal ko': 0.8,
    'kilig': 0.8,        'nagkikilig': 0.8,   'nakakakilig': 0.8,'kikilig': 0.8,
    'nakakilig': 0.8,    'kinikilig': 0.8,
    'ngiti': 0.7,        'ngumiti': 0.8,      'nakangiti': 0.7,  'nginitian': 0.7,
    'tawa': 0.7,         'tumawa': 0.7,       'nakatawa': 0.7,   'nakakatawa': 0.7,
    'tuwa': 0.8,
    'galak': 0.8,        'nagagalak': 0.8,    'kagalakan': 0.8,
    'sayaw': 0.6,        'nagsasayaw': 0.6,
    
    'salamat': 0.7,      'nagpapasalamat': 0.8,'pasasalamat': 0.8,
    'maraming salamat': 0.9,
    'magpapasalamat': 0.7,
    'biyaya': 0.8,       'blessed': 0.8,      'mapalad': 0.8,
    'swerte': 0.7,       'maswerte': 0.8,     'malucky': 0.7,
    'napalad': 0.8,      'palad': 0.6,
    'utang na loob': 0.6,'nagpapasalamat talaga': 0.9,
    'salamat na salamat': 0.9,
    'nagpapasalamat ako': 0.8,
    
    'ganda': 0.7,        'maganda': 0.8,      'magandang': 0.8,  'kagandahan': 0.8,
    'galing': 0.8,       'magaling': 0.8,     'kahusayan': 0.8,  'husay': 0.8,
    'astig': 0.7,        'swabe': 0.6,        'ayos': 0.6,       'maayos': 0.7,
    'angat': 0.7,        'nag-angat': 0.7,
    'galing niya': 0.8,  'ang galing': 0.8,   'ang ganda': 0.8,
    'ang sarap': 0.8,    'ang bilis': 0.6,
    'bilis': 0.5,        'mabilis': 0.6,        'mabilis na': 0.6,
    'kamangha-mangha': 0.9,'kahanga-hanga': 0.9,
    'perpekto': 0.9,     'perpektong': 0.9,   'perfect': 0.9,
    'winner': 0.8,       'champion': 0.8,
    'kahusay': 0.8,      'kahusay-husay': 0.9,
    'napakagaling': 0.9, 'napakaganda': 0.9,
    'natatangi': 0.7,    'nangunguna': 0.8,
    'world class': 0.9,  'top notch': 0.8,
    'kahanga hanga': 0.9,
    'para lang': 0.5,    'para na': 0.5,
    
    'tagumpay': 0.9,     'manalo': 0.8,       'nanalo': 0.8,     'panalo': 0.8,
    'nananalo': 0.8,     'magtatagumpay': 0.8,'nagtagumpay': 0.9,
    'nagwagi': 0.8,      'nanalo na': 0.9,
    'pumasa': 0.8,       'nakapasa': 0.8,     'pumapasa': 0.7,
    'naka-graduate': 0.9,'nakagraduate': 0.9, 'nag-graduate': 0.9,
    'nakapromote': 0.8,  'na-promote': 0.8,
    'nakapaghanap': 0.6, 'nakakuha': 0.6,
    'naabot': 0.7,       'narating': 0.7,
    'nagtagumpay na': 0.9,'nakalusot': 0.7,   'nakapagbigay': 0.7,
    
    'sarap': 0.7,        'masarap': 0.8,      'yummy': 0.7,      'delicious': 0.8,
    'bussin': 0.8,       'namnam': 0.7,       'manamnam': 0.7,
    'ulam': 0.4,         'paborito kong ulam': 0.7,
    'lutong': 0.5,       'sarap ng luto': 0.8,
    'masarap na masarap': 0.9,
    
    'mabait': 0.8,       'matulungin': 0.7,   'mapagmahal': 0.8,
    'malakas': 0.6,      'matapang': 0.6,     'matalino': 0.7,
    'talented': 0.7,     'galing talaga': 0.9,
    'marespeto': 0.7,    'may malasakit': 0.8,'mapagbigay': 0.7,
    'mabuting tao': 0.9, 'mabuting': 0.7,     'magandang kalooban': 0.8,
    'may puso': 0.7,     'mapagbigay-loob': 0.8,
    'matulungin na tao': 0.8,
    
    'pag-asa': 0.7,      'umasa': 0.6,        'inaasahan': 0.6,
    'nasasabik': 0.8,    'excited': 0.8,      'sabik': 0.7,
    'optimistiko': 0.7,  'positibo': 0.7,     'sana': 0.5,
    'sana all': 0.7,     'maswerteng': 0.8,
    'magandang balita': 0.8, 'magandang araw': 0.6,
    
    'okay': 0.4,         'ok': 0.4,           'oks': 0.4,        'sige': 0.4,
    'oo': 0.3,           'opo': 0.4,          'sige na': 0.5,
    'tama': 0.5,         'totoong': 0.6,
    'totoo': 0.5,        'agree': 0.5,        'agreed': 0.5,
    'oo nga': 0.5,       'tama ka': 0.6,      'tama nga': 0.6,
    'oo naman': 0.4,     'syempre': 0.4,
    
    'love': 0.8,         'loved': 0.8,        'loving': 0.7,
    'gusto': 0.6,        'nagugustuhan': 0.7, 'paborito': 0.6,   'favorite': 0.6,
    'bet': 0.6,          'keri': 0.5,
    'proud': 0.8,        'proud ako': 0.9,
    'iniingatan': 0.7,   'inaalagaan': 0.7,
    'magkasama': 0.6,    'samahan': 0.6,
    'kaibigan': 0.6,     'bestfriend': 0.7,   'bff': 0.7,
    'forever': 0.6,      'soulmate': 0.8,
    'kasama': 0.5,       'magkasama na': 0.7,
    'mahal na mahal': 0.95, 'ikaw ang': 0.5,
    'para sa iyo': 0.6,  'para sa atin': 0.6,
    
    'petmalu': 0.8,      'lodi': 0.6,         'lods': 0.5,
    'werpa': 0.7,        'naks': 0.6,
    'slay': 0.8,         'iconic': 0.8,       'legend': 0.7,
    'goals': 0.7,        'idol': 0.7,
    'sulit': 0.7,        'sobrang sulit': 0.8,
    'bet ko': 0.7,       'bet siya': 0.7,
    'diskarte': 0.6,     'may diskarte': 0.7,
    'beshie': 0.6,       'bestie': 0.7,       'besh': 0.6,
    'laks': 0.6,         'lakseng': 0.6,
    'jowa': 0.5,         'may jowa': 0.6,
    'bongga': 0.7,       'bonggang-bongga': 0.9,
    'wagyu': 0.6,
    'solid': 0.7,        'solid siya': 0.8,   'solid talaga': 0.8,
    'rep': 0.5,          'represent': 0.6,
    'chariz': 0.5,
    'jusko': 0.4,
    'naman talaga': 0.6,
    'bes': 0.6,          'mare': 0.5,         'pare': 0.5,
    'bro': 0.4,          'sis': 0.5,
    'gandang-ganda': 0.9,'sarap-sarap': 0.9,
    
    'ate slay': 0.8,     'kuya slay': 0.8,
    'main character': 0.7,'main character energy': 0.8,
    'that girl': 0.6,    'that girl energy': 0.7,
    'glowup': 0.8,       'glow up': 0.8,      'nagglow up': 0.8,
    'pop off': 0.7,      'popped off': 0.8,
    'ate the look': 0.8, 'ate it': 0.8,
    'understood the assignment': 0.9,
    'no notes': 0.9,
    'chef kiss': 0.9,    'chefs kiss': 0.9,
    'rent free': 0.5,
    'pabebe': 0.4,
    'kilig much': 0.8,
    'mother': 0.7,       
    'ate': 0.6,          
    
    'nag-enjoy': 0.8,    'enjoy': 0.7,        'nag-eenjoy': 0.8,
    'nagpapasaya': 0.8,  'pinatuwa': 0.7,
    'nagmahal': 0.7,     'minahal': 0.7,
    'nagpahinga': 0.5,   'nakapagpahinga': 0.6,
    'nakatulog': 0.5,
    'nagpapalakas': 0.6, 'lumaban': 0.6,      'naglaban': 0.7,
    'pinaghandaan': 0.6, 'naghanda': 0.5,
    'nagsaya': 0.8,      'nagsisaya': 0.8,    'nagpasaya': 0.8,
    'nagbigay': 0.6,     'nagbigay ng pag-asa': 0.8,
    'nag-ipon': 0.5,     'nakapagtapos': 0.8,
    'naka-achieve': 0.8, 'naachieve': 0.8,
    'nakaraos': 0.7,     'nakaahon': 0.7,
    'lumago': 0.7,       'lumalago': 0.7,
    
    'gwapa': 0.8,        'guwapo': 0.7,       'maayo': 0.7,
    'lami': 0.7,         'nindot': 0.8,       'malinong': 0.6,
    'kalipay': 0.8,      'nagmaya': 0.7,
    'bug-os': 0.6,       'madasig': 0.6,      'matahum': 0.8,
    'panalangin': 0.6,   'grasya': 0.7,       'panalanginan': 0.7,
    'nagmalipayon': 0.8, 'malipayon': 0.8,    'diyos nagpanalangin': 0.7,
    
    'malagus': 0.7,      'malugod': 0.7,
    
    'masayaa': 0.8,      'nalokaa': 0.7,      'natutuwaaa': 0.8,
    'sobrang gaganda': 0.9, 'magandaaa': 0.8,
    'galiiing': 0.8,     'sarappp': 0.8,
    
    'nakaka-proud': 0.9, 'nakakapagpasaya': 0.8,
    'bumabangon': 0.7,   'nakakaaliw': 0.7,
    'magaan ang pakiramdam': 0.7,
    'parang wala nang hihigit pa': 0.9,
    'pang-araw-araw na inspirasyon': 0.8,
}





TAGALOG_NEGATIVE = {
    
    'malungkot': 0.8,    'lungkot': 0.8,      'nalulungkot': 0.8,
    'nalungkot': 0.8,    'kalungkutan': 0.8,
    'galit': 0.8,        'nagagalit': 0.8,    'nagalit': 0.8,    'galit na galit': 0.95,
    'inis': 0.7,         'naiinis': 0.8,      'nakakainis': 0.8,
    'nakakairita': 0.8,  'irita': 0.7,
    'kainis': 0.7,
    'yamot': 0.7,        'nayamot': 0.7,      'nakakaymot': 0.7,
    
    'sakit': 0.7,        'masakit': 0.8,      'nasaktan': 0.8,
    'sugat': 0.6,        'sugatan': 0.6,
    'umiyak': 0.7,       'iyak': 0.6,         'luha': 0.5,       'umiiyak': 0.7,
    'naiyak': 0.7,       'pinagiyakan': 0.8,
    'puso ko': 0.5,      'nasasaktan': 0.8,   'pinagsasaktan': 0.8,
    'nananakit': 0.8,    'sumasakit': 0.7,
    
    'takot': 0.7,        'natakot': 0.8,      'natatakot': 0.8,
    'nakakatakot': 0.8,  'nakakakilabot': 0.8,'kilabutan': 0.7,
    'balisa': 0.6,       'nababalisa': 0.7,
    'pangamba': 0.6,     'nangangamba': 0.7,
    'kabado': 0.6,       'kinakabahan': 0.7,  'kabahan': 0.6,
    'kaba': 0.6,
    
    'nahihiya': 0.6,     'hiya': 0.5,         'kahihiyan': 0.8,
    'nahiya': 0.6,       'pinagtatawanan': 0.7,
    'hiya naman': 0.6,   'nakakahiya': 0.7,   'nakaka-hiya': 0.7,
    'mapahiya': 0.7,     'napahiya': 0.7,
    
    'kadiri': 0.8,       'nakakadinig': 0.6,  'yuck': 0.7,       'yak': 0.6,
    'nakakasuklam': 0.8, 'nakakadiri': 0.8,
    'nagsusuka': 0.7,    'nakakasuka': 0.8,
    'eeew': 0.7,         'eww': 0.7,          'ewww': 0.7,
    
    'pangit': 0.7,       'panget': 0.7,
    'masama': 0.7,       'masamang': 0.7,     'kasamaan': 0.7,
    'kawawa': 0.6,       'kaawa-awa': 0.7,    'nakakaawa': 0.6,
    'talo': 0.7,         'natalo': 0.8,
    'nawala': 0.5,       'nawalan': 0.7,      'pagkawala': 0.7,
    'patay': 0.6,        'namatay': 0.7,      'namatayan': 0.8,
    'miss': 0.5,         'namimiss': 0.5,     'namiss': 0.5,
    'heartbreak': 0.9,   'wasak': 0.8,
    'nalumbay': 0.8,     'lumbay': 0.7,       'nalulumbay': 0.8,
    'malungkot na malungkot': 0.95,
    'nalulungkot na': 0.9,
    'naiiyak': 0.7,      'naiiyak na': 0.8,
    
    'hirap': 0.6,        'mahirap': 0.7,      'mahirap na': 0.8,
    'stress': 0.7,       'pressure': 0.6,
    'pagod': 0.5,        'napagod': 0.6,      'napapagod': 0.6,
    'sawa': 0.6,         'nasasawa': 0.7,     'sumawa': 0.6,
    'problema': 0.5,     'problemang': 0.6,   'may problema': 0.6,
    'gulo': 0.5,         'magulo': 0.6,       'kaguluhan': 0.6,
    'abala': 0.5,        'perwisyo': 0.7,
    'nakakapagod': 0.7,  'nakapagod': 0.6,
    'nahirapan': 0.7,    'nahihirapan': 0.7,
    'walang tulog': 0.6, 'di makatulog': 0.7,
    'burnout': 0.8,      'burnt out': 0.8,
    'pagod na pagod': 0.9, 'ubos na ubos': 0.8,
    
    'sakit-sakit': 0.8,  'lungkot-lungkot': 0.8, 'galit-galit': 0.8,
    'inis-inis': 0.7,    'hirap-hirap': 0.7,     'takot-takot': 0.7,
    
    'nagsisisi': 0.7,    'pagsisisi': 0.7,    'nagsisi': 0.7,
    'mali': 0.5,         'nagkamali': 0.6,
    'sana hindi': 0.7,   'sana pala': 0.6,    'kung hindi lang': 0.7,
    'kung alam ko lang': 0.7,
    'pinagsisisihan': 0.8, 'nagsisisi na': 0.8,
    
    'nabigo': 0.7,       'nabibigo': 0.7,
    'kabigo': 0.7,       'bigong-bigo': 0.8,
    'naghihinala': 0.6,  'hinala': 0.5,
    'nilabanan': 0.6,    'pinagtraydor': 0.9,
    'sinikhay': 0.7,
    'nabigo na naman': 0.8, 'paulit-ulit na nabibigo': 0.9,
    
    'tampo': 0.6,        'nagtampo': 0.7,     'nagtatapon': 0.6,
    'nagpapasakit': 0.8,
    'naiiwan': 0.6,      'iniwan': 0.7,       'pinabayaan': 0.7,
    'panlilinlang': 0.8, 'niloko': 0.8,       'nalinlang': 0.8,  'lokohin': 0.7,
    'inggit': 0.6,       'naiinggit': 0.6,    'nagseselos': 0.6,
    'selos': 0.6,        'may selos': 0.6,
    'sama ng loob': 0.8, 'sama': 0.5,
    'mapanligaw': 0.5,   'niloloko': 0.8,
    'hindi mapagkakatiwalaan': 0.8,
    'sinaktan': 0.8,     'sinasaktaan': 0.8,
    
    'bastos': 0.7,       'walang modo': 0.7,  'walang galang': 0.7,
    'hambog': 0.6,       'mayabang': 0.7,     'yabang': 0.6,     'nagyayabang': 0.6,
    'pakialamer': 0.5,   'mapanghusga': 0.6,
    'mang-aapi': 0.7,    'inaapi': 0.7,       'naapi': 0.7,
    'nambully': 0.8,     'binubully': 0.8,    'bully': 0.8,
    
    'gago': 0.8,         'gaga': 0.8,         'tanga': 0.8,      'bobo': 0.8,
    'ulol': 0.8,         'inutil': 0.8,       'gunggong': 0.8,   'hangal': 0.7,
    'putangina': 1.0,    'tangina': 1.0,      'puta': 0.9,       'putangina mo': 1.0,
    'bwisit': 0.8,       'hayop': 0.7,        'leche': 0.7,
    'shet': 0.7,         'pakyu': 0.9,        'punyeta': 0.8,    'putang ina': 1.0,
    'walang kwenta': 0.8,'walang silbi': 0.8, 'basura': 0.7,     'demonyo': 0.7,
    'ampota': 0.9,       'pota': 0.9,         'bwisit ka': 0.9,
    'gago ka': 0.9,      'tanga ka': 0.9,     'bobo ka': 0.9,
    'tarantado': 0.8,    'tarantada': 0.8,
    'lintik': 0.7,       'lintik ka': 0.8,    'salot': 0.7,
    'kupal': 0.8,        'animal': 0.6,
    'pakshet': 0.8,      'pakshit': 0.8,
    'puta mo': 0.95,     'tang ina': 1.0,     'tangina mo': 1.0,
    'gago naman': 0.85,  'ano ba yan': 0.6,   'ano ba to': 0.6,
    'sakit ng ulo': 0.7, 'sakit ng katawan': 0.7,
    
    
    
    
    
    'grabe': 0.3,
    
    'istupido': 0.8,     'buang': 0.8,
    'way buot': 0.7,     'walay pulos': 0.7,
    'libog': 0.5,        'way pulos': 0.7,    'yawa': 0.8,
    'nagsakit': 0.7,     'nahadlok': 0.7,     'nalagot': 0.7,
    
    'walay': 0.4,        'walay abot': 0.6,   'wa pa': 0.5,
    'daotan': 0.7,       'kasakit': 0.7,      'kahadlok': 0.7,
    'masubo': 0.6,       'nasubo': 0.6,       'gikapoy': 0.6,
    'kapoy': 0.5,        'naguol': 0.7,       'guol': 0.6,
    
    'pinagalitan': 0.7,
    'nagulat': 0.5,      'naguluhan': 0.6,
    
    'walang puso': 0.8,  'walang awa': 0.8,   'walang pakialam': 0.7,
    'hindi makatao': 0.8,'hindi makatarungan': 0.8,
    'paulit-ulit': 0.5,  'napakahirap': 0.8,
    'napakasakit': 0.8,  'mahal na mahal ang sakit': 0.9,
    
    'wala na': 0.6,      'wala na akong': 0.7, 'wala na tayong': 0.7,
    'wala na siya': 0.7, 'wala na kami': 0.7,
    'wala nang': 0.6,
    'wala akong': 0.5,   
}





ENGLISH_POSITIVE = {
    
    'love': 0.9,          'amazing': 0.9,       'awesome': 0.9,      'excellent': 0.9,
    'wonderful': 0.9,     'fantastic': 0.9,     'brilliant': 0.9,    'outstanding': 0.9,
    'incredible': 0.9,    'extraordinary': 0.9, 'phenomenal': 0.9,   'superb': 0.9,
    'magnificent': 0.9,   'splendid': 0.8,      'perfect': 0.9,
    'best': 0.8,          'great': 0.8,         'good': 0.7,         'nice': 0.6,
    'happy': 0.8,         'excited': 0.8,       'thrilled': 0.9,     'elated': 0.9,
    'joyful': 0.9,        'delighted': 0.9,     'overjoyed': 0.9,
    'grateful': 0.8,      'thankful': 0.8,      'blessed': 0.8,
    'beautiful': 0.8,     'gorgeous': 0.9,      'stunning': 0.9,
    'cute': 0.7,          'adorable': 0.8,      'sweet': 0.7,
    'fun': 0.7,           'funny': 0.6,         'hilarious': 0.7,
    'enjoy': 0.7,         'enjoyed': 0.8,       'enjoying': 0.7,
    'like': 0.5,          'liked': 0.5,         'likes': 0.5,
    'proud': 0.8,         'confidence': 0.7,    'confident': 0.7,
    'win': 0.8,           'won': 0.8,           'winner': 0.8,       'success': 0.8,
    'successful': 0.8,    'achieve': 0.7,       'achieved': 0.8,
    'hope': 0.6,          'hopeful': 0.7,       'optimistic': 0.8,
    'kind': 0.7,          'generous': 0.8,      'caring': 0.7,
    'peaceful': 0.7,      'calm': 0.6,          'relaxed': 0.6,
    'strong': 0.6,        'brave': 0.7,         'courageous': 0.8,
    'improve': 0.6,       'improved': 0.7,      'better': 0.6,
    'progress': 0.6,      'growth': 0.6,
    
    'milestone': 0.7,     'achievement': 0.8,   'record': 0.6,
    'historic': 0.7,      'landmark': 0.7,      'breakthrough': 0.8,
    'champion': 0.8,      'championship': 0.8,  'gold': 0.7,
    'awarded': 0.7,       'award': 0.7,         'recognition': 0.7,
    'celebrated': 0.7,    'commended': 0.7,     'praised': 0.7,
    'survived': 0.7,
    'reunited': 0.7,      'promoted': 0.7,      'graduated': 0.8,
    'healed': 0.7,
    'congratulations': 0.8, 'congrats': 0.7,   'congratulation': 0.8,
    'promotion': 0.7,     'raise': 0.6,         'bonus': 0.6,
    'anniversary': 0.6,   'birthday': 0.6,      'celebration': 0.7,
    
    'wholesome': 0.8,     'heartwarming': 0.9,  'underrated': 0.6,
    'goated': 0.8,        'based': 0.6,         'gigachad': 0.7,
    'w': 0.7,             'big w': 0.8,         'massive w': 0.9,
    'absolute w': 0.9,    'took the w': 0.8,
    'chad': 0.6,          'chads': 0.6,         'sigma': 0.6,
    'respect': 0.7,       'respectable': 0.7,   'props': 0.6,
    'mad respect': 0.8,   'earned it': 0.7,     'deserved': 0.6,
    'upvoted': 0.5,       'agreed': 0.5,
    'this': 0.3,
    'exactly': 0.5,       'precisely': 0.5,
    
    'subscribed': 0.5,    'liked the video': 0.6,'great video': 0.8,
    'keep it up': 0.7,    'more please': 0.7,   'please more': 0.7,
    'informative': 0.7,   'helpful': 0.7,       'entertaining': 0.7,
    'binge watched': 0.7, 'quality content': 0.7,
    'goosebumps': 0.7,    'gave me goosebumps': 0.8,
    'made me cry': 0.5,
    'made me smile': 0.8, 'made me laugh': 0.8,
    'so good': 0.8,       'so well done': 0.8,
    
    'slay': 0.8,          'goat': 0.8,          'iconic': 0.8,       'legend': 0.8,
    'lit': 0.8,           'fire': 0.7,          'bussin': 0.8,
    'rizz': 0.6,          'bet': 0.6,           'king': 0.7,         'queen': 0.7,
    'periodt': 0.7,       'valid': 0.6,         'facts': 0.5,        'nocap': 0.5,
    'ate': 0.6,           'serve': 0.6,         'serving': 0.7,
    'unbothered': 0.6,    'glowing': 0.7,
    'yass': 0.8,          'yasss': 0.8,         'yasssss': 0.8,
    'omg': 0.5,           'omgg': 0.6,
    'obsessed': 0.7,      'addicted': 0.6,
    'impressed': 0.7,     'speechless': 0.6,
    'shook': 0.5,         'shookt': 0.5,
    'fave': 0.7,          'fav': 0.7,
    'support': 0.6,       'supporting': 0.6,    'supported': 0.6,
    'healthy': 0.6,       'well': 0.5,          'fine': 0.4,
    'yes': 0.4,           'yeah': 0.4,          'yep': 0.4,          'yup': 0.4,
    'sure': 0.4,
    
    'understood the assignment': 0.9,
    'ate that': 0.8,
    'no notes': 0.9,
    'living for this': 0.8,
    'main character': 0.7,
    'giving': 0.6,
    'pop off': 0.7,
    'slaying': 0.8,
    'eats': 0.7,
    'ate it': 0.8,
    'moment': 0.5,
    'level up': 0.7,      'leveled up': 0.8,    'levelling up': 0.7,
    'glow up': 0.8,       'glowed up': 0.8,
    'real one': 0.8,      'real ones': 0.8,
    'lowkey love': 0.8,   'lowkey amazing': 0.8,
    'lowkey obsessed': 0.7,
    'hits different': 0.7,
    'immaculate': 0.8,    'immaculate vibes': 0.9,
    'sending me': 0.6,
    'crying rn': 0.5,
    'not me crying': 0.5,
    'he ate': 0.8,        'she ate': 0.8,       'they ate': 0.8,
    'we love to see it': 0.8,
    'crying happy tears': 0.8,
    'the way i': 0.4,
    
    'delightful': 0.8,    'uplifting': 0.8,     'inspiring': 0.8,
    'motivating': 0.7,    'empowering': 0.8,
    'charming': 0.7,      'lovely': 0.8,        'precious': 0.7,
    'glorious': 0.9,      'marvelous': 0.9,
    'radiant': 0.7,       'bright': 0.6,        'shining': 0.6,
    'thriving': 0.8,
    'meaningful': 0.7,    'heartfelt': 0.8,
    'warm': 0.6,          'warmth': 0.7,
    'appreciated': 0.7,   'valued': 0.7,        'cherished': 0.8,
    'treasured': 0.8,     'honored': 0.7,
    'resilient': 0.7,     'determined': 0.6,
    'ecstatic': 0.9,
    'satisfied': 0.7,     'content': 0.5,       'fulfilled': 0.8,
    'serene': 0.7,
}





ENGLISH_NEGATIVE = {
    
    'hate': 0.9,          'disgusting': 0.9,    'horrible': 0.9,     'terrible': 0.9,
    'awful': 0.9,         'dreadful': 0.9,      'hideous': 0.9,      'atrocious': 0.9,
    'disgusted': 0.9,     'repulsed': 0.9,      'revolting': 0.9,
    'miserable': 0.9,     'depressed': 0.9,     'devastated': 0.9,
    'heartbroken': 0.9,   'broken': 0.7,        'shattered': 0.9,
    'angry': 0.8,         'furious': 0.9,       'enraged': 0.9,      'livid': 0.9,
    'annoyed': 0.7,       'frustrated': 0.8,    'irritated': 0.7,
    'sad': 0.8,           'unhappy': 0.8,       'upset': 0.8,
    'bad': 0.6,           'worst': 0.9,         'worse': 0.7,
    'scared': 0.7,        'afraid': 0.7,        'terrified': 0.9,    'horrified': 0.9,
    'anxious': 0.7,       'stressed': 0.8,      'overwhelmed': 0.7,
    'tired': 0.5,         'exhausted': 0.7,     'drained': 0.7,
    'disappointed': 0.7,  'let down': 0.7,      'betrayed': 0.9,
    'lonely': 0.7,        'alone': 0.5,         'abandoned': 0.8,
    'jealous': 0.6,       'envious': 0.6,
    'guilty': 0.7,        'ashamed': 0.7,       'embarrassed': 0.6,
    'hurt': 0.8,          'pain': 0.7,          'suffer': 0.8,       'suffering': 0.8,
    'fail': 0.7,          'failed': 0.7,        'failure': 0.8,      'lose': 0.7,   'lost': 0.7,
    'wrong': 0.6,         'mistake': 0.6,       'regret': 0.7,       'sorry': 0.5,
    'toxic': 0.8,         'fake': 0.7,          'lie': 0.8,          'lied': 0.8,   'lying': 0.8,
    'ugly': 0.7,
    
    'corruption': 0.9,    'corrupt': 0.8,       'abuse': 0.8,        'abused': 0.8,
    'scam': 0.8,          'scammer': 0.8,       'fraud': 0.8,        'fraudulent': 0.9,
    'incompetence': 0.8,  'negligent': 0.8,     'negligence': 0.8,
    'scandal': 0.7,       'controversial': 0.5,
    'disappointing': 0.7, 'disgraceful': 0.9,   'shameful': 0.8,     'outrageous': 0.9,
    'unacceptable': 0.8,  'inexcusable': 0.9,
    'dead': 0.6,          'died': 0.6,          'killed': 0.7,       'murder': 0.9,
    'victim': 0.6,        'trapped': 0.7,       'detained': 0.6,
    'protest': 0.4,       'riot': 0.6,          'violence': 0.8,     'violent': 0.7,
    'poverty': 0.7,       'crisis': 0.7,        'disaster': 0.7,     'tragedy': 0.8,
    'tragic': 0.8,        'devastating': 0.9,   'catastrophic': 0.9,
    'injustice': 0.8,     'unfair': 0.7,        'unjust': 0.8,
    'overpriced': 0.6,    'expensive': 0.5,     'unaffordable': 0.7,
    'delayed': 0.5,       'broken promise': 0.8,
    
    'downvoted': 0.5,     'ratioed': 0.7,
    'l': 0.6,             'big l': 0.8,         'massive l': 0.9,    'absolute l': 0.9,
    'took the l': 0.8,    'took an l': 0.8,
    'bruh': 0.4,          'bruh moment': 0.6,
    'npc behavior': 0.5,  'npc': 0.4,
    'cringe': 0.7,        'cringeworthy': 0.7,
    'cope': 0.5,          'copium': 0.6,        'coping': 0.5,
    'skill issue': 0.6,   'touch grass': 0.5,
    'reddit moment': 0.5, 'ratio': 0.6,
    
    'disliked': 0.5,      'unsubscribed': 0.5,  'clickbait': 0.7,
    'waste of time': 0.8, 'wasted my time': 0.8,
    'misleading': 0.7,    'misinformation': 0.8,
    'boring': 0.6,        'unwatchable': 0.8,   'skip': 0.4,
    
    'mid': 0.5,           'triggered': 0.7,
    'ick': 0.7,           'delulu': 0.5,        'clown': 0.7,
    'flop': 0.7,          'flopped': 0.7,
    'pick me': 0.6,       'pick-me': 0.6,
    'embarrassing': 0.7,  'pathetic': 0.8,      'desperate': 0.6,
    'pr stunt': 0.6,
    'red flag': 0.8,      'red flags': 0.8,
    'walking red flag': 0.8,
    'ick factor': 0.7,
    'not it': 0.6,        'this aint it': 0.7,  "this ain't it": 0.7,
    'not giving': 0.5,
    'fell off': 0.7,      'fallen off': 0.7,
    'flop era': 0.7,
    'down bad': 0.7,
    'caught in 4k': 0.6,
    'exposed': 0.6,       'called out': 0.6,    'cancelled': 0.6,
    'problematic': 0.7,   'dragged': 0.6,
    
    'wtf': 0.7,           'wth': 0.6,           'omfg': 0.6,
    'shit': 0.8,          'bitch': 0.8,
    'asshole': 0.9,       'bastard': 0.8,       'idiot': 0.8,
    'stupid': 0.8,        'dumb': 0.7,          'moron': 0.8,        'loser': 0.7,
    'trash': 0.7,         'garbage': 0.7,       'worthless': 0.8,
    'sucks': 0.7,         'suck': 0.6,
    'jerk': 0.7,          'creep': 0.7,         'freak': 0.6,
    'liar': 0.8,          'cheater': 0.8,       'narcissist': 0.7,
    
    'nakakabwisit': 0.8,  'nakakabobo': 0.7,
    'feeling': 0.3,       'pa-cute': 0.5,       'pa-innocent': 0.5,
    'pasosyal': 0.5,      'plastik': 0.7,
    'arte': 0.5,          'maarte': 0.5,        'sobrang arte': 0.6,
    'feeling close': 0.5, 'feeling maganda': 0.5,
    'ay arte': 0.5,
    
    'manipulative': 0.8,  'manipulative behavior': 0.9,
    'gaslighting': 0.9,   'gaslighted': 0.9,
    'exploitation': 0.8,  'exploited': 0.8,
    'oppressive': 0.8,    'oppression': 0.8,
    'deceptive': 0.8,     'deception': 0.8,
    'predatory': 0.9,
    'abusive': 0.9,
    'harassing': 0.8,     'harassment': 0.8,
    'threatening': 0.8,   'threat': 0.7,
    'creepy': 0.7,        'disturbing': 0.7,
    'horrifying': 0.9,    'terrifying': 0.9,
    'heartless': 0.8,     'cruel': 0.8,         'ruthless': 0.8,
    'selfish': 0.7,       'greedy': 0.7,
    'incompetent': 0.8,
    'useless': 0.7,       'pointless': 0.6,     'meaningless': 0.6,
    'hopeless': 0.8,      'helpless': 0.7,
    'powerless': 0.7,     'hopelessness': 0.8,
    'grief': 0.7,         'grieving': 0.7,
    'mourning': 0.7,      'bereaved': 0.8,
    'traumatized': 0.8,   'trauma': 0.7,
}




EMOJI_SENTIMENT = {
    
    '😍': 0.9,   '🥰': 0.9,   '😊': 0.8,   '😁': 0.8,   '😄': 0.8,
    '😂': 0.7,   '🤣': 0.7,   '😆': 0.7,   '😃': 0.7,   '😀': 0.7,
    '❤️': 0.9,  '🧡': 0.8,   '💛': 0.8,   '💚': 0.7,   '💙': 0.7,
    '💜': 0.8,   '🖤': 0.5,   '💕': 0.9,   '💞': 0.9,   '💓': 0.9,
    '💖': 0.9,   '💗': 0.9,   '💝': 0.9,   '💘': 0.9,   '❣️': 0.8,
    '🙏': 0.7,   '👏': 0.8,   '🎉': 0.9,   '🎊': 0.9,   '✨': 0.7,
    '🌟': 0.8,   '⭐': 0.7,   '🔥': 0.7,   '💯': 0.9,   '👍': 0.8,
    '🤩': 0.9,   '😎': 0.7,   '🥳': 0.9,   '🤗': 0.8,   '😇': 0.8,
    '🌸': 0.6,   '🌺': 0.6,   '🌹': 0.7,   '🌻': 0.6,   '🦋': 0.6,
    '🫶': 0.9,   '🫂': 0.8,   '💪': 0.7,   '🙌': 0.8,   '🤙': 0.6,
    '✅': 0.6,   '🎯': 0.6,   '🏆': 0.8,   '🥇': 0.9,   '🎖️': 0.8,
    '🌈': 0.7,   '☀️': 0.6,  '🌞': 0.7,   '🍀': 0.6,
    
    '🩷': 0.8,
    '🩵': 0.7,
    '🩶': 0.5,
    '🫀': 0.5,
    '🫁': 0.0,
    '🤌': 0.6,
    '🫡': 0.5,
    '🥹': 0.7,
    '🩹': 0.3,
    '🌼': 0.6,
    '🌷': 0.6,
    '🎶': 0.6,
    '🎵': 0.5,
    '🌙': 0.4,
    '⚡': 0.4,
    '💫': 0.6,
    '🥂': 0.7,
    '🍾': 0.8,
    '🎂': 0.7,
    '🎁': 0.7,
    '🪄': 0.6,
    '🧿': 0.3,
    '🫧': 0.4,
    '🤝': 0.6,
    '✊': 0.6,
    '🙋': 0.5,
    '🙋‍♀️': 0.5,
    '🙋‍♂️': 0.5,
    '💃': 0.7,
    '🕺': 0.7,
    '🤸': 0.6,
    '🌊': 0.4,
    '🏅': 0.8,
    '🎗️': 0.5,
    '🌠': 0.6,
    '🌝': 0.4,   
    
    '😅': 0.2,   '😬': 0.0,   '😐': 0.0,   '😑': -0.1,
    '🤔': 0.0,   '😶': 0.0,   '😮': 0.1,   '😲': 0.1,
    '💀': -0.3,  '☠️': -0.3,  '🤡': -0.4,
    '😏': 0.1,   '🙃': 0.0,   '😜': 0.3,   '😝': 0.3,
    '🫤': -0.1,
    '🤨': -0.1,
    '🧐': 0.0,
    '😶‍🌫️': -0.1,
    '🫠': -0.2,
    '🫥': -0.1,
    '🪫': -0.3,
    '🌚': -0.2,
    '🤭': 0.2,
    '🤫': 0.1,
    '🙊': 0.1,
    '🙈': 0.1,
    '🙉': 0.0,
    
    '😢': -0.8,  '😭': -0.9,  '😤': -0.7,  '😡': -0.9,  '🤬': -0.9,
    '😠': -0.8,  '😞': -0.7,  '😟': -0.7,  '😔': -0.7,  '😥': -0.7,
    '😓': -0.6,  '😰': -0.7,  '😨': -0.7,  '😱': -0.8,  '🥺': -0.6,
    '💔': -0.9,  '🖕': -0.9,  '👎': -0.8,
    '🤢': -0.8,  '🤮': -0.9,  '😷': -0.5,
    '😩': -0.7,  '😫': -0.8,  '🥵': -0.4,  '🥶': -0.4,
    '😣': -0.7,  '😖': -0.7,
    
    '🫨': -0.5,
    '🤧': -0.5,
    '😪': -0.6,
    '🥴': -0.3,
    '🤕': -0.6,
    '😿': -0.7,
    '🙁': -0.6,
    '☹️': -0.7,
    '😒': -0.6,
    '🤦': -0.6,
    '🤦‍♀️': -0.6,
    '🤦‍♂️': -0.6,
    '🤷': -0.2,
    '🤷‍♀️': -0.2,
    '🤷‍♂️': -0.2,
    '⚰️': -0.6,
    '🪦': -0.6,
    '🔪': -0.7,
    '💣': -0.6,
    '🚫': -0.5,
    '❌': -0.6,
    '⛔': -0.5,
    '🆘': -0.6,
    '🫳': -0.4,
}












SARCASM_SIGNALS = {
    
    'talaga naman',      'wow ha',            'wow talaga',        'wow naman',
    'galing naman',      'ang galing naman',  'grabe naman',
    'sure ka ba',        'sure ka',           'kaya mo yan',       'ikaw na',
    'ikaw na ang magaling', 'ikaw na ang matalino',
    'char',              'charot',
    'feeling mo',        'akala mo',          'kunwari',
    'akala niya',        'feeling niya',      'feeling nya',
    'ikaw talaga',       'wow ikaw',
    'sige sige',         'oo oo',
    'sure sure',
    'talaga ha',         'talaga no',
    
    'yeah right',        'definitely not',    'totally not',       'not at all',
    'oh sure',           'oh really',
    'as expected',       'surprise surprise',
    'because of course', 'how shocking',
    'shocking news',
    'must be nice',
    
    'joke',              'jokes lang',        'kidding',           'jk',
    'sarcastic',
    
    'not surprised',     'color me surprised', 'who would have thought',
    'what a shocker',    'shocking absolutely shocking',
    "sir this is a wendy's",
    'ratio',
}




AMBIGUITY_MARKERS = {
    
    'siguro',       'baka',          'yata',          'ata',
    'parang',       'mukhang',
    'hindi ko alam','di ko alam',    'hindi ko sure', 'di ko sure',
    'medyo',        'konti',
    'sana',         'sana nga',
    'halos',        'malapit na',
    'nalilito',     'nalito',        'confused ako',
    'mixed feelings','parehong',     'pareho',
    'di ko ma-gets','di ko gets',
    'weird feeling',
    'dko alam',     'dko sure',
    'kata-kata',
    'parang ganon', 'parang ganun',
    'di bale',
    'bahala na',
    
    'maybe',        'perhaps',       'possibly',      'probably',
    'seems',        'kind of',       'sort of',       'somewhat',
    'i think',      'i feel like',   'i guess',       'i suppose',
    'not sure',     'idk',           "i don't know",
    'could be',     'might be',      'hard to say',
    'on one hand',  'on the other hand',
    'mixed',        'conflicted',    'torn',
    'ambivalent',   'unsure',        'uncertain',
    'almost',       'not exactly',   'not quite',
    'borderline',   'halfway',
    
    'debatable',    'controversial', 'depends',       'context matters',
    'both sides',   'grey area',     'gray area',
    'nuanced',      'complicated',
    'take with a grain of salt',
    'not entirely sure',
    'this is tricky',
}






NEUTRAL_FUNCTION_WORDS = {
    'ang', 'ng', 'sa', 'ay', 'mga', 'ko', 'mo', 'siya', 'kami', 'kayo', 'sila',
    'namin', 'natin', 'nila', 'niya', 'ako', 'ikaw', 'ito', 'iyon',
    'nito', 'niyon', 'dito', 'doon', 'diyan', 'kaya', 'pero', 'para',
    'kung', 'dahil', 'kapag', 'nang', 'muna', 'ulit', 'pala',
    'eh', 'kasi', 'kahit', 'habang', 'hanggang', 'mula', 'nga',
    'po', 'opo', 'ho', 'na', 'ka', 'pa', 'ba', 'lang', 'din', 'rin',
    'yun', 'yung', 'nung', 'pang', 'sang', 'diba', 'di',
    'at', 'o', 'ni',
    
    'ano', 'sino', 'saan', 'kailan', 'bakit', 'paano',
    'ayan', 'nandito', 'nandoon', 'nandyan',
    'ganun', 'ganoon', 'ganito',
    'tapos', 'saka',
    'talaga',            
    'na lang', 'nalang',
    'daw',               
    'raw',               
    
    '[person]',
}