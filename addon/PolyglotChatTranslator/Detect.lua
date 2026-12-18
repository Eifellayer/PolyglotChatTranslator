-- PolyglotChatTranslator language guess for chat lines.
--
-- Addons cannot reach the internet, so this is a small built-in guess: writing systems (Cyrillic,
-- Greek, Arabic, Hebrew, Thai, Chinese, Japanese, Korean) are recognised by their UTF-8 bytes,
-- Latin-script languages by their most common short words and by letters that are typical for them.
-- It decides which incoming messages are worth translating on their own and which language buttons
-- are offered next to the chat. The desktop program reports the exact language with each
-- translation; that answer replaces the guess.

local Detect = {}
PolyglotChatTranslatorDetect = Detect

local function Set(words)
    local set = {}
    for word in words:gmatch("%S+") do set[word] = true end
    return set
end

-- Common words, lower case. A word may be listed for several languages; it then counts for each.
local WORDS = {
    de = Set("der die das und ist nicht ich du wir ihr sie ein eine einen einem einer mit für auf von zu zum zur "
        .. "im auch noch oder aber wenn dann wie was wer wo hier kann kannst habe hast hat haben bin bist sind war "
        .. "mal schon nur sehr gut danke bitte hallo moin tschüss jemand suche sucht suchen brauche braucht brauchen "
        .. "heiler gilde kein keine mir mich dir dich uns euch nein ja doch gerade gleich jetzt heute wieder weiter "
        .. "alle alles nach bei aus dem den des es wird werden wollen will möchte lust bock zeit kurz bis später "
        .. "machen mache macht geht gehen komme kommt kommen warum weil viel mehr immer nie nix nichts servus "
        .. "guten morgen abend nacht leute jungs spieler verkaufe kaufe frage wäre würde hätte müssen muss soll "
        .. "gehts geht's gibts gibt's hab habs nen ne nö jo klar genau wieso wann welche welcher dieser diese"),
    en = Set("the and you your for are is isn't not with this that these those have has had what when where who why "
        .. "how can can't could would should will won't don't doesn't didn't i'm it's i'll we're they of to it in "
        .. "on at be been was were my me we our us he she his her from just any anyone someone need needs looking "
        .. "please thanks thank hello hi hey bye sorry yes no ok okay good nice great here there now again more "
        .. "one two some all but if then so do does did get got go going come want know think still only very much "
        .. "selling buying guild healer free about out up down wait ready let's lets guys anybody sell buy "
        .. "a an am i as by or too them their him its into than because after before run fire "
        -- as typed in a hurry, without the apostrophe ("im" is also a German word: the two then tie)
        .. "im ive dont didnt doesnt cant wont thats whats youre running coming waiting"),
    da = Set("og ikke jeg det er en et til på af med har du vi de den der som hvad nogen også være kan skal vil "
        .. "kun fra eller men hvis når hvor hvem hvorfor her nu godt tak hej farvel ja nej mig dig os jer min din "
        .. "mangler søger brug lige bare meget lidt igen mere efter over noget ingen selv være været bliver kommer "
        .. "sælger køber nogle venner hvordan sig hvis jeres vores"),
    sv = Set("och inte jag det är en ett till på av med har du vi de den som vad någon också vara kan ska vill "
        .. "bara från eller men om när var vem varför här nu bra tack hej hejdå ja nej mig dig oss er min din "
        .. "behöver söker precis mycket lite igen mer efter över något ingen själv blir kommer säljer köper "
        .. "några hur sig era våra inget"),
    no = Set("og ikke jeg det er en et til på av med har du vi de den som hva noen også være kan skal vil "
        .. "bare fra eller men hvis når hvor hvem hvorfor her nå bra takk hei ja nei meg deg oss dere min din "
        .. "trenger søker akkurat mye litt igjen mer etter over noe ingen selv blir kommer selger kjøper hvordan"),
    nl = Set("de het een en ik je jij wij we zij niet is zijn was heb hebt heeft hebben met voor van naar op in "
        .. "ook nog maar als dan wat wie waar waarom hoe hier kan kun wil moet goed bedankt dank hallo hoi doei ja "
        .. "nee mij jou ons jullie mijn zoek zoekt nodig iemand even heel veel weer meer geen dit dat deze die "
        .. "wordt komt gaat verkoop koop uit bij om te er nu alleen"),
    fr = Set("le la les un une des et je tu il elle nous vous ils ne pas est sont suis es avec pour de du au aux "
        .. "en dans sur aussi mais ou si quand que qui quoi où pourquoi comment ici peux peut veux veut merci "
        .. "bonjour salut oui non moi toi mon ton cherche besoin quelqu'un très bien encore plus ce cette ces "
        .. "ça c'est j'ai t'as y'a vends achète guilde soigneur tout tous rien fait faire va vais"),
    es = Set("el la los las un una y yo tú él ella nosotros no es son soy eres con para de del al en por "
        .. "también pero o si cuando que quien qué dónde cómo aquí puedo puede quiero quiere gracias hola adiós "
        .. "sí mi tu busco necesito alguien muy bien más este esta estos eso esto hay tengo tiene vendo compro "
        .. "hermandad sanador todo todos nada hacer voy vamos estoy está"),
    pt = Set("o a os as um uma e eu tu você ele ela nós não é são sou com para de do da no na em por também "
        .. "mas ou se quando que quem onde como aqui posso pode quero quer obrigado obrigada olá oi tchau sim "
        .. "meu minha procuro preciso alguém muito bem mais este esta isso isto tem tenho vendo compro guilda "
        .. "curandeiro tudo todos nada fazer vou vamos estou está"),
    it = Set("il lo la i gli le un una e io tu lui lei noi voi non è sono sei con per di del della al in su anche "
        .. "ma o se quando che chi cosa dove come qui posso può voglio vuole grazie ciao salve sì mio tuo cerco "
        .. "serve qualcuno molto bene più questo questa c'è ho hai ha vendo compro gilda curatore tutto tutti "
        .. "niente fare vado andiamo sto sta"),
    pl = Set("i w z na do nie jest są ja ty on ona my wy to że się jak co kto gdzie kiedy dlaczego tu tutaj "
        .. "mogę może chcę chce dzięki dziękuję cześć hej siema tak mój twój szukam potrzebuję ktoś bardzo "
        .. "dobrze jeszcze więcej ten ta te mam masz ma sprzedam kupię gildia wszystko wszyscy nic już tylko "
        .. "czy lub ale dla od po za o jestem"),
    tr = Set("ve bir bu şu ben sen o biz siz değil var yok ile için de da mi mı mu mü ne kim nerede neden nasıl "
        .. "burada evet hayır teşekkürler selam merhaba lütfen benim senin arıyorum lazım çok iyi daha ama veya "
        .. "ya gibi kadar şimdi sonra tamam hadi satılık alınır kanka abi"),
    cs = Set("a je to se na v že s z do pro ale jak co kdo kde kdy proč tady ano ne jsem jsi jsou máš mám má "
        .. "děkuji díky ahoj čau prosím hledám potřebuji někdo velmi dobře ještě více ten ta tak už jen nebo"),
    fi = Set("ja on ei en et se minä sinä hän me te he mitä kuka missä miksi miten tässä kyllä kiitos moi hei "
        .. "terve etsin tarvitsen joku hyvin hyvä vielä lisää tämä tuo niin nyt vain tai mutta olen olet ovat "
        .. "kanssa myös että"),
    hu = Set("és a az egy nem van vagyok vagy én te ő mi ti ők mit ki hol miért hogyan itt igen köszönöm köszi "
        .. "szia helló keresek kell valaki nagyon jól még több ez így már csak de hogy is meg"),
    ro = Set("și un o este sunt nu eu tu el ea noi voi cu pentru de la în pe dar sau dacă când ce cine unde "
        .. "cum aici pot poate vreau mulțumesc salut bună da caut nevoie cineva foarte bine mai acest asta am "
        .. "ai are vând cumpăr tot nimic fac să că"),
}

-- Letters that are typical for a language (UTF-8). Each letter found once counts WEIGHT.
local LETTERS = {
    de = { "ß", "ä", "ö", "ü", "Ä", "Ö", "Ü" },
    da = { "æ", "ø", "å", "Æ", "Ø", "Å" },
    no = { "æ", "ø", "å", "Æ", "Ø", "Å" },
    sv = { "å", "ä", "ö", "Å", "Ä", "Ö" },
    fi = { "ä", "ö", "Ä", "Ö" },
    fr = { "é", "è", "ê", "à", "ç", "ù", "œ", "É" },
    es = { "ñ", "¿", "¡", "á", "é", "í", "ó", "ú" },
    pt = { "ã", "õ", "ç", "á", "é", "ê", "ó" },
    it = { "à", "è", "ì", "ò", "ù" },
    pl = { "ą", "ę", "ł", "ń", "ś", "ź", "ż", "ć", "Ł", "Ś", "Ż" },
    tr = { "ğ", "ı", "ş", "İ", "Ğ", "Ş" },
    cs = { "ě", "š", "č", "ř", "ž", "ý", "ů", "Č", "Š", "Ř", "Ž" },
    hu = { "ő", "ű", "Ő", "Ű" },
    ro = { "ă", "ș", "ț", "â", "î", "Ș", "Ț" },
    nl = { "ĳ" },
}
local LETTER_WEIGHT = 0.6

-- Game shorthand that players of every language type: says nothing about the language.
local JARGON = Set("ty thx gz gg lol ok k kk brb afk inv pls plz lfg lfm lf wts wtb wtt np omw oom rdy r y n gl hf "
    .. "wp bb cya o7 xd dps tank heal healer dd hc nhc rdps mdps aoe cc bg pvp pve res rez buff buffs mana aggro "
    .. "pull wipe loot roll need greed boss trash dungeon raid quest summ sum port mage priest warrior rogue "
    .. "hunter warlock druid paladin shaman link")
local LATIN = { "de", "en", "da", "sv", "no", "nl", "fr", "es", "pt", "it", "pl", "tr", "cs", "fi", "hu", "ro" }
Detect.LATIN = LATIN

-- Upper case letters outside ASCII that occur at the start of the listed words.
local LOWER = {
    ["Ä"] = "ä", ["Ö"] = "ö", ["Ü"] = "ü", ["Æ"] = "æ", ["Ø"] = "ø", ["Å"] = "å", ["É"] = "é", ["Ç"] = "ç",
    ["Ñ"] = "ñ", ["Ş"] = "ş", ["Ğ"] = "ğ", ["İ"] = "i", ["Č"] = "č", ["Š"] = "š", ["Ž"] = "ž", ["Ś"] = "ś",
    ["Ł"] = "ł", ["Ż"] = "ż", ["Ș"] = "ș", ["Ț"] = "ț", ["Ő"] = "ő", ["Ű"] = "ű",
}

-- Chat text without item links, colour codes, raid target icons and web addresses.
local function Plain(text)
    text = text:gsub("|H.-|h(.-)|h", " "):gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")
    text = text:gsub("|T.-|t", " "):gsub("{%a+%d?}", " "):gsub("%S+://%S+", " "):gsub("%S+%.%a%a%a?/%S*", " ")
    return text
end

local function Lower(text)
    text = text:gsub("[A-Z]", function(c) return string.char(c:byte() + 32) end)
    return (text:gsub("[\195-\200][\128-\191]", LOWER))
end

-- Writing systems: counts the letters of each. Returns the language of the most frequent one, or nil.
local function Script(text)
    local counts, total = {}, 0
    local function add(code, n)
        if n > 0 then counts[code] = (counts[code] or 0) + n; total = total + n end
    end
    local _, cyrillic = text:gsub("[\208-\211][\128-\191]", "")
    add("ru", cyrillic)
    add("el", select(2, text:gsub("[\206\207][\128-\191]", "")))
    add("he", select(2, text:gsub("\215[\128-\191]", "")))
    add("ar", select(2, text:gsub("[\216-\219][\128-\191]", "")))
    add("th", select(2, text:gsub("\224[\184\185][\128-\191]", "")))
    add("ja", select(2, text:gsub("\227[\129-\131][\128-\191]", "")))
    add("ko", select(2, text:gsub("[\234-\237][\128-\191][\128-\191]", "")))
    add("zh-CN", select(2, text:gsub("[\228-\233][\128-\191][\128-\191]", "")))
    if total == 0 then return nil, 0 end
    local best, bestCount
    for code, n in pairs(counts) do
        if not bestCount or n > bestCount then best, bestCount = code, n end
    end
    if best == "zh-CN" and counts.ja then best = "ja" end        -- kana next to Han characters: Japanese
    if best == "ru" then
        -- Letters that Russian does not have: і ї є ґ (Ukrainian); Bulgarian has no ы э ё and uses ъ as a vowel.
        if text:find("\209\150", 1, true) or text:find("\209\151", 1, true) or text:find("\209\148", 1, true)
            or text:find("\210\145", 1, true) then
            best = "uk"
        elseif text:find("\209\138", 1, true) and not (text:find("\209\139", 1, true) or text:find("\209\141", 1, true)
            or text:find("\209\145", 1, true)) then
            best = "bg"
        end
    end
    return best, bestCount
end

-- Guesses the language of a chat line.
-- Returns: language code or nil (no clue), sure (true when the evidence is clear), number of words.
function Detect.Language(text)
    if type(text) ~= "string" then return nil, false, 0 end
    text = Plain(text)
    local script, letters = Script(text)
    local words = {}
    for word in Lower(text):gmatch("[%a\128-\255][%a\128-\255']*") do
        if not JARGON[word] then words[#words + 1] = word end
    end
    if script and letters >= 2 then return script, true, #words end

    local scores = {}
    for _, lang in ipairs(LATIN) do
        local score, set = 0, WORDS[lang]
        for _, word in ipairs(words) do
            if set[word] then score = score + 1 end
        end
        for _, letter in ipairs(LETTERS[lang] or {}) do
            if text:find(letter, 1, true) then score = score + LETTER_WEIGHT end
        end
        scores[lang] = score
    end
    local best, bestScore, runner, second = nil, 0, nil, 0
    for _, lang in ipairs(LATIN) do
        local score = scores[lang]
        if score > bestScore then
            runner, second = best, bestScore
            best, bestScore = lang, score
        elseif score > second then
            runner, second = lang, score
        end
    end
    if not best or bestScore < 1 then return nil, false, #words end
    if bestScore - second < 0.5 then
        -- Close call. Between related languages (Danish and Norwegian share most short words) the first
        -- is offered as an unsure guess; German or English against something else stays undecided.
        local open = { de = true, en = true }
        if open[best] or open[runner] then return nil, false, #words end
        return best, false, #words
    end
    local sure = bestScore >= 2 and bestScore - second >= 1
    return best, sure, #words
end

-- Score of one language alone (how many of its common words and letters the text has).
function Detect.Score(text, lang)
    if type(text) ~= "string" or not WORDS[lang] then return 0 end
    text = Plain(text)
    local score = 0
    for word in Lower(text):gmatch("[%a\128-\255][%a\128-\255']*") do
        if WORDS[lang][word] and not JARGON[word] then score = score + 1 end
    end
    for _, letter in ipairs(LETTERS[lang] or {}) do
        if text:find(letter, 1, true) then score = score + LETTER_WEIGHT end
    end
    return score
end
