-- Fork: entries from free word lists of other addons, all under the MIT licence. Only spellings that
-- OfflineData.lua and OfflineMore.lua do not have take effect: the first entry of a spelling wins.
--
--   Forever Chat Translate  Copyright (c) 2026 jaamdev / miSkoMV
--                           https://www.curseforge.com/wow/addons/forever-chat-translate
--   WoW-Translator          Copyright (c) 2026 Pirson
--                           Copyright (c) 2025-2026 Andrey Yumashev (slang terms from BabelChat)
--                           https://github.com/Pirson-s-Addons/WoW-Translator
--
-- Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
-- documentation files (the "Software"), to deal in the Software without restriction, including without limitation
-- the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and
-- to permit persons to whom the Software is furnished to do so, subject to the following conditions:
-- The above copyright notice and this permission notice shall be included in all copies or substantial portions of
-- the Software.
-- THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO
-- THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
-- AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF
-- CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
-- IN THE SOFTWARE.
--
-- Changed for this addon: a selection, nouns marked, abbreviations written out first, some German corrected.
-- Columns: en, tr, de, fr, es, it, pt, ru.

local data = PolyglotChatTranslatorOfflineData
local COLUMNS = { "en", "tr", "de", "fr", "es", "it", "pt", "ru" }

local function Add(list, row, noun)
    local entry = { n = noun }
    for i, lang in ipairs(COLUMNS) do entry[lang] = row[i] end
    list[#list + 1] = entry
end
local function P(row) Add(data.phrases, row) end
local function N(row) Add(data.phrases, row, true) end
local function T(row) Add(data.templates, row) end


-- Forever Chat Translate
P{ "i don't know what you're talking about|i don't know what you are talking about|idk what you're talking about|i have no idea what you're talking about", "neden bahsettiğini bilmiyorum", "ich weiß nicht wovon du redest", "je ne sais pas de quoi tu parles", "no sé de qué hablas", "non so di cosa parli", "não sei do que você está falando", "я не знаю о чём ты говоришь" }
P{ "don't start without me|dont start without me|do not start without me", "bensiz başlamayın", "fangt nicht ohne mich an", "ne commencez pas sans moi", "no empecéis sin mí", "non iniziate senza di me", "não comecem sem mim", "не начинайте без меня|не начинай без меня" }
P{ "don't kick me|dont kick me|do not kick me", "beni atmayın", "kickt mich nicht", "ne me virez pas", "no me expulséis", "non espelletemi", "não me expulsem", "не кикайте меня|не выгоняйте меня" }
P{ "don't pull until everyone is ready|dont pull until everyone is ready|don't pull until we're all ready|don't pull until all are ready", "herkes hazır olana kadar çekmeyin", "pullt erst wenn alle bereit sind", "ne pullez pas avant que tout le monde soit prêt", "no pulleéis hasta que todos estén listos", "non pullate finché non sono tutti pronti", "não puxem até todos estarem prontos", "не пулите пока все не будут готовы" }
P{ "don't attack until i say go|dont attack until i say go|don't attack until my signal|wait for my signal to attack", "işaretimi bekleyin ve sonra saldırın", "greift erst auf mein Zeichen an", "n'attaquez pas avant mon signal", "no ataquéis hasta que dé la señal", "non attaccate fino al mio segnale", "não ataquem até eu dar o sinal", "не атакуйте до моей команды" }
P{ "i can't see anything|i cant see anything|can't see anything|cant see anything", "hiçbir şey göremiyorum", "ich sehe nichts", "je ne vois rien", "no veo nada", "non vedo niente", "não vejo nada", "я ничего не вижу" }
P{ "don't heal me|dont heal me|do not heal me", "beni iyileştirme", "heil mich nicht", "ne me soigne pas", "no me cures", "non curarmi", "não me cure", "не хиль меня|не лечи меня|не хильте меня" }
P{ "don't follow me|dont follow me|do not follow me", "beni takip etme", "folg mir nicht", "ne me suis pas", "no me sigas", "non seguirmi", "não me siga", "не иди за мной|не идите за мной" }
P{ "don't resurrect me|don't rez me|dont rez me|don't res me|dont res me|do not resurrect me", "beni diriltme", "beleb mich nicht wieder", "ne me ressuscite pas", "no me resucites", "non rianimarmi", "não me ressuscite", "не ресай меня" }
P{ "are you still there|u still there|still there|you still there|are u still there", "hâlâ orada mısın", "bist du noch da", "tu es toujours là", "sigues ahí", "ci sei ancora", "ainda está aí", "ты ещё тут|ты тут|ты ещё здесь" }
P{ "i'm new here|im new here|i am new here", "burada yeniyim", "ich bin neu hier", "je suis nouveau ici", "soy nuevo aquí|soy nueva aquí", "sono nuovo qui", "sou novo aqui", "я тут новичок|я тут новенький" }
P{ "interrupt the boss|kick boss|kick the boss|interrupt boss", "bossun büyüsünü kesin", "unterbrecht den Boss|boss kicken", "interrompez le boss", "interrumpid al jefe", "interrompete il boss", "interrompam o chefe", "сбейте каст боссу|сбейте каст босса" }
P{ "where to go", "nereye gideceğimi", "wohin ich gehen soll", "où aller", "a dónde ir", "dove andare", "para onde ir", "куда идти" }
P{ "need tank|lf tank|lfm tank|need a tank", "tank lazım|tank gerek", "brauchen tank|suche tank|brauche tank|tank gesucht", "besoin d'un tank|cherche tank|besoin tank|manque tank", "necesitamos tanque|falta tanque|falta tank|busco tanque|busco tank|necesito tanque|necesito tank", "serve tank|cerco tank|manca tank|serve un tank", "precisamos de tank|preciso de tank|falta tank|procuro tank", "нужен танк|нид танк|ищем танка|танк нужен" }
P{ "lf tank|lfm tank|need a tank", "tank gerek", "suche tank|brauche tank|tank gesucht", "cherche tank|besoin tank|manque tank", "falta tanque|falta tank|busco tanque|busco tank|necesito tanque|necesito tank", "cerco tank|manca tank|serve un tank", "preciso de tank|falta tank|procuro tank", "нид танк|ищем танка|танк нужен" }
P{ "need dps|lf dps|lfm dps|need dd", "dps lazım|dd lazım", "brauchen dps|suche dps|suche dd|brauche dps|dd gesucht", "besoin de dps|cherche dps|manque dps", "necesitamos dps|falta dps|busco dps|necesito dps", "serve dps|cerco dps|manca dps", "precisamos de dps|preciso de dps|falta dps|procuro dps", "нужен дд|нужны дд|нид дд|ищем дд|нужен дпс|нужны дпс" }
P{ "lf dps|lfm dps|need dd", "dd lazım", "suche dps|suche dd|brauche dps|dd gesucht", "cherche dps|manque dps", "falta dps|busco dps|necesito dps", "cerco dps|manca dps", "preciso de dps|falta dps|procuro dps", "нужны дд|нид дд|ищем дд|нужен дпс|нужны дпс" }
P{ "want to trade|wtt", "takas yapmak istiyorum|takas istiyorum", "tausche", "j'échange|echange", "intercambio|quiero intercambiar", "scambio", "troco", "обменяю|втт" }
P{ "help please|help pls", "yardım et", "hilf mir|hilfe bitte", "aidez-moi|besoin aide", "ayuda por favor", "aiutami|aiuto per favore", "me ajuda|ajuda por favor", "помогите|помоги|помоги пожалуйста" }
P{ "i'm sorry|i am sorry|im sorry|so sorry", "kusura bakma", "tut mir leid|entschuldigung", "je suis désolé|désolé|pardon", "lo siento|perdón", "mi dispiace|scusa|scusate", "desculpa|desculpe|malz", "извини|сорян|извините|прости|простите" }
P{ "that's why|that is why", "o yüzden|bu yüzden|bu nedenle", "deshalb|darum|deswegen", "c'est pour ça", "por eso", "per questo", "por isso", "поэтому|вот почему" }
P{ "i don't speak", "konuşamıyorum|konuşmuyorum", "ich spreche kein", "je ne parle pas", "no hablo", "non parlo", "não falo", "я не говорю" }
P{ "where is", "nerede|nerde", "wo ist", "où est", "dónde está", "dov'è|dove è", "onde está|cadê", "где находится|где" }
P{ "for the horde", "horde için", "für die horde", "pour la horde", "por la horda", "per l'orda", "pela horda", "за орду" }
P{ "for the alliance", "i̇ttifak için", "für die allianz", "pour l'alliance", "por la alianza", "per l'alleanza", "pela aliança", "за альянс" }
P{ "need 2 more|lf2m", "2 kişi daha lazım", "noch 2 plätze", "manque 2 joueurs", "faltan 2 más", "mancano 2 giocatori", "faltam mais 2", "нужны ещё 2|лф2м" }
P{ "need 3 more|lf3m", "3 kişi daha lazım", "noch 3 plätze", "manque 3 joueurs", "faltan 3 más", "mancano 3 giocatori", "faltam mais 3", "нужны ещё 3|лф3м" }
P{ "in spanish", "i̇spanyolca", "auf spanisch", "en espagnol", "en español", "in spagnolo", "em espanhol", "по-испански" }
P{ "in russian", "rusça", "auf russisch", "en russe", "en ruso", "in russo", "em russo", "по-русски" }
P{ "in english", "i̇ngilizce", "auf englisch", "en anglais", "en inglés", "in inglese", "em inglês", "по-английски" }
P{ "in french", "fransızca", "auf französisch", "en français", "en francés", "in francese", "em francês", "по-французски" }
P{ "in german", "almanca", "auf deutsch", "en allemand", "en alemán", "in tedesco", "em alemão", "по-немецки" }
P{ "in italian", "i̇talyanca", "auf italienisch", "en italien", "en italiano", "in italiano", "em italiano", "по-итальянски" }
P{ "in portuguese", "portekizce", "auf portugiesisch", "en portugais", "en portugués", "in portoghese", "em português", "по-португальски" }
P{ "where is it located", "nerede bulunuyor", "wo befindet sich", "où ça se trouve", "dónde se encuentra", "dove si trova", "onde fica", "где это находится" }
P{ "right here", "hemen burada|hemen burda", "direkt hier|genau hier", "juste ici|ici même", "justo aquí|aquí mismo", "proprio qui", "bem aqui|aqui mesmo", "прямо здесь|прямо тут" }
P{ "right there", "hemen orada", "direkt dort|direkt da|genau dort", "juste là", "justo allí|justo ahí|allí mismo", "proprio lì", "bem ali", "прямо там" }
P{ "next to the|by the|next to|close to|near the", "yanında", "neben dem|neben der|bei dem|bei der|in der nähe", "à côté du|près de|à côté de|proche de|près du", "junto al|junto a la|al lado del|al lado de la|cerca del|cerca de la", "accanto al|vicino al|vicino alla|accanto alla|presso il", "perto do|perto da|junto ao|ao lado do|ao lado da", "рядом с|возле|около|у" }
P{ "in front of", "önünde", "vor", "devant", "delante de", "davanti a", "na frente de", "перед" }
P{ "spirit healer", "ruh şifacısı", "geistheiler", "guérisseur des esprits", "ángel de la resurrección", "guaritore degli spiriti", "curandeiro espiritual", "целитель душ" }
P{ "turn in|hand in", "teslim etmek", "abgeben", "rendre", "entregar", "consegnare", "entregar", "сдать" }
P{ "pick up", "almak", "aufheben", "ramasser", "recoger", "raccogliere", "pegar", "взять" }
P{ "there is one", "bir tane var", "es gibt eine|eine ist|es gibt einen", "il y en a une|il y en a un", "hay una|hay uno", "ce n'è una", "tem uma", "одна есть" }
P{ "where are", "nerede", "wo sind", "où sont", "dónde están", "dove sono", "onde estão", "где" }
P{ "whatever", "farketmez|fark etmez", "egal", "peu importe", "me da igual", "fa lo stesso", "tanto faz", "пофиг|пофигу|по фиг" }
P{ "come on", "haydi", "komm schon", "allez", "venga|venga ya", "dai su", "vamos lá", "давай|давайте|давай давай" }
P{ "oh well", "neyse", "na ja", "tant pis", "qué se le va a hacer", "vabbè|vabbene", "fazer o quê", "ну что поделаешь" }
P{ "in a second|in a sec", "bir saniye", "in einer Sekunde", "dans une seconde", "en un segundo", "tra un secondo", "em um segundo|já já", "через секунду|щас|щяс|щаз" }
P{ "likewise", "aynı şekilde|sana da", "gleichfalls|ebenfalls", "pareillement", "igualmente", "altrettanto", "igualmente", "взаимно" }
N{ "elevator", "asansör", "fahrstuhl|aufzug", "ascenseur|ascenseurs", "ascensor|elevador", "ascensore|ascensori", "elevador", "лифт|лифта|лифте|лифту" }
N{ "floor", "kat|zemin", "boden|stock|etage", "étage|sol", "piso|suelo|planta", "piano|pavimento", "andar|chão", "этаж|этаже|пол|полу" }
P{ "directly", "doğrudan|hemen", "direkt", "directement|juste", "directamente|justo", "direttamente|proprio", "diretamente|bem", "прямо|непосредственно" }
P{ "direct", "direkt", "direkte|direkter|direktes", "direct|directe", "directo|directa", "diretto|diretta", "direto|direta", "прямой|прямая" }
P{ "below", "aşağıda", "unten|darunter|unterhalb", "dessous|en bas", "abajo|debajo", "sotto|giù", "abaixo|embaixo", "внизу|ниже" }
P{ "above", "yukarıda", "oben|darüber|oberhalb", "dessus|en haut", "arriba|encima", "sopra|su", "acima|em cima", "наверху|выше" }
P{ "under", "altında", "unter|unterm", "sous|dessous", "debajo|bajo", "sotto", "embaixo|sob", "под" }
P{ "over", "üzerinde", "über", "sur|dessus", "encima|sobre", "sopra", "sobre|acima", "над" }
P{ "beside", "yanında", "neben|daneben", "près|à côté", "junto|al lado", "accanto|vicino", "junto|perto|ao lado", "рядом|возле|около" }
P{ "along", "boyunca", "entlang", "le long", "junto|a lo largo", "lungo", "ao longo", "вдоль" }
P{ "across", "karşısında", "durch|über", "à travers", "a través|cruzando", "attraverso", "através", "через" }
P{ "towards", "doğru", "richtung|gegen", "vers", "hacia", "verso", "em direção|para", "к|в сторону" }
P{ "through", "içinden", "durch|hindurch", "à travers|par", "por|a través", "attraverso", "através|por", "через|сквозь" }
P{ "around", "etrafında", "um|herum|etwa", "autour", "alrededor|cerca", "intorno", "em volta|ao redor", "вокруг|около" }
P{ "ahead", "ileride", "voraus|vorne", "devant", "delante|adelante", "avanti", "à frente|adiante", "впереди" }
P{ "away", "uzak|uzakta", "weg|fort", "loin", "lejos|fuera", "via|lontano", "longe|embora", "прочь|далеко" }
P{ "down", "aşağı", "unten|runter|hinunter", "en bas|bas", "abajo", "giù", "embaixo|abaixo", "вниз|внизу" }
P{ "up", "yukarı", "oben|hoch|rauf", "en haut|haut", "arriba", "su|sopra", "acima|cima", "вверх|наверху" }
N{ "point", "nokta|noktası", "punkt|punkte|punkten", "point|points", "punto|puntos", "punto|punti", "ponto|pontos", "точка|точке|точку|точки|очко" }
N{ "flight", "uçuş", "flug", "vol", "vuelo", "volo", "voo", "полёт|полёта|полёту" }
N{ "corner", "köşe", "ecke", "coin", "esquina|rincón", "angolo", "canto|esquina", "угол|углу" }
N{ "wall", "duvar", "wand|mauer", "mur", "pared|muro", "muro|parete", "parede|muro", "стена|стене|стену" }
N{ "roof", "çatı", "dach", "toit", "techo|tejado", "tetto", "telhado|teto", "крыша|крыше" }
N{ "ground", "yer|zemin", "boden|grund", "sol|terre", "suelo|tierra", "terra|suolo", "chão|solo", "земля|земле" }
N{ "courtyard", "avlu", "hof|innenhof", "cour", "patio", "cortile", "pátio", "двор|дворе" }
N{ "hall", "salon", "halle|saal|gang", "salle|hall", "salón|sala|pasillo", "sala|corridoio", "salão|sala", "зал|зале|холл" }
N{ "tunnel", "tünel", "tunnel", "tunnel", "túnel", "tunnel|galleria", "túnel", "туннель|тоннель" }
N{ "cliff", "uçurum", "klippe", "falaise", "acantilado", "scogliera", "penhasco", "утёс|обрыв" }
N{ "hill", "tepe", "hügel", "colline", "colina", "collina", "colina|morro", "холм" }
N{ "lake", "göl", "see", "lac", "lago", "lago", "lago", "озеро" }
N{ "coast", "kıyı|sahil", "küste", "côte", "costa", "costa", "costa", "берег|побережье" }
N{ "swamp", "bataklık", "sumpf", "marais", "pantano", "palude", "pântano", "болото" }
N{ "desert", "çöl", "wüste", "désert", "desierto", "deserto", "deserto", "пустыня" }
N{ "jungle", "orman", "dschungel", "jungle", "selva|jungla", "giungla", "selva", "джунгли" }
N{ "village", "köy", "dorf", "village", "aldea|pueblo", "villaggio", "aldeia|vila", "деревня|посёлок" }
N{ "harbor", "liman", "hafen", "port", "puerto", "porto", "porto", "порт|гавань" }
N{ "ruins", "harabeler", "ruinen", "ruines", "ruinas", "rovine", "ruínas", "руины" }
N{ "temple", "tapınak", "tempel", "temple", "templo", "tempio", "templo", "храм" }
N{ "fortress", "kale", "festung", "forteresse", "fortaleza|bastión", "fortezza", "fortaleza", "крепость" }
N{ "castle", "şato|kale", "burg|schloss", "château", "castillo", "castello", "castelo", "замок" }
P{ "deliver", "teslim|vermek", "abgeben|gebe|gibst|abliefern|ausliefern", "rendre|livrer|rends|rend", "entregar|entrego|entregas|entrega|entregamos|entregan", "consegnare|consegno|consegni|consegna", "entregar|entrego|entrega|entregamos", "сдать|сдавать|сдаю|сдает|доставить" }
P{ "delivered", "teslim|verdim", "abgegeben|abgeliefert", "rendu|rendue|livré", "entregado|entregada|entregué", "consegnato|consegnata", "entregue|entreguei", "сдал|сдала|сдали" }
N{ "healing", "iyileştirme", "heilung|heil", "soin|soins", "curación", "cura", "cura", "лечение|исцеление" }
N{ "scroll", "parşömen", "schriftrolle", "parchemin", "pergamino", "pergamena", "pergaminho", "свиток" }
N{ "corpse", "ceset", "leiche|leichnam", "cadavre", "cadáver|cuerpo", "cadavere", "cadáver|corpo", "труп|тело" }
N{ "anvil", "örs", "amboss", "enclume", "yunque", "incudine", "bigorna", "наковальня" }
N{ "forge", "ocak", "schmiede", "forge", "forja", "forgia", "forja", "кузница" }
P{ "accept", "kabul|etmek", "annehmen|angenommen|akzeptieren", "accepter|accepte", "aceptar|acepto|acepta", "accettare|accetto", "aceitar|aceito", "принять|принял|принимать" }
P{ "abandon", "bırakmak|iptal", "abbrechen|aufgeben", "abandonner|abandonne", "abandonar|abandona", "abbandonare|abbandona", "abandonar|abandona", "отменить|бросить" }
P{ "collect", "toplamak", "sammeln|gesammelt", "collecter|ramasser", "recoger|recolectar", "raccogliere", "coletar|recolher", "собрать|собирать" }
N{ "hand", "el|eller", "hand|hände", "main|mains", "mano|manos", "mano|mani", "mão|mãos", "рука|руки|руку" }
P{ "turn", "dönmek|sıra", "drehen|abbiegen", "tourner|tour", "girar|turno|gira", "girare|turno", "virar|vez", "повернуть|очередь" }
P{ "bring", "getirmek|getir", "bringen|bringe|mitbringen", "apporter|amener", "traer|trae|traigo", "portare|porta", "trazer|traz", "принести|привести" }
P{ "put", "koymak|koy", "legen|stellen|setzen", "mettre|mets", "poner|pon|pongo", "mettere|metti", "colocar|pôr", "положить|поставить" }
P{ "throw", "atmak|fırlatmak", "werfen|wirf", "jeter|lancer", "tirar|lanzar", "lanciare|gettare", "jogar|lançar", "бросить|кинуть" }
P{ "arrive", "varmak|gelmek", "ankommen|komme an", "arriver|arrive", "llegar|llego|llega", "arrivare|arrivo", "chegar|chego", "прибыть|приехать|прийти" }
P{ "reach", "ulaşmak", "erreichen", "atteindre", "alcanzar|llegar", "raggiungere", "alcançar|chegar", "достичь|добраться" }
P{ "enter", "girmek|gir", "eintreten|betreten|rein", "entrer|entre", "entrar|entra|entro", "entrare|entra", "entrar|entra", "войти|зайти" }
P{ "return", "dönmek", "zurückkehren|zurückkommen", "revenir|retourner", "volver|regresar", "tornare|ritornare", "voltar|retornar", "вернуться|возвращаться" }
P{ "seem", "görünmek", "scheinen|scheint", "sembler|semble", "parecer|parece", "sembrare|sembra", "parecer|parece", "казаться|кажется" }
P{ "become", "olmak", "werden", "devenir", "volverse|convertirse", "diventare", "tornar-se|ficar", "стать|становиться" }
P{ "mean", "demek|anlamına", "bedeuten|meinen", "signifier|veut dire", "significar|significa", "significare", "significar", "значить|означать" }
P{ "happen", "olmak", "passieren|geschehen", "arriver|se passer", "pasar|ocurrir|suceder", "succedere|capitare", "acontecer", "случиться|происходить" }
P{ "cost", "mal olmak", "kosten|kostet", "coûter|coute", "costar|cuesta", "costare|costa", "custar|custa", "стоить|стоит" }
P{ "worth", "değer", "wert", "vaut", "vale|merece", "vale", "vale", "стоит" }
P{ "spend", "harcamak", "ausgeben|verbringen", "dépenser|passer", "gastar|pasar", "spendere", "gastar", "тратить|потратить" }
P{ "earn", "kazanmak", "verdienen", "gagner", "ganar", "guadagnare", "ganhar", "заработать" }
P{ "agree", "katılıyorum|tamam", "zustimmen|einverstanden", "d'accord", "acordar|de acuerdo", "d'accordo", "concordar", "согласен|согласна" }
P{ "decide", "karar vermek", "entscheiden", "décider", "decidir", "decidere", "decidir", "решить" }
P{ "expect", "beklemek", "erwarten", "attendre", "esperar", "aspettare", "esperar", "ожидать" }
P{ "prefer", "tercih ederim", "bevorzugen|lieber", "préfère|preferer", "prefiero|preferir", "preferisco|preferire", "prefiro|preferir", "предпочитаю|предпочесть" }
P{ "worry", "endişelenme", "sorgen|sorge", "inquiéter|inquiète", "preocuparse|preocupes", "preoccupare", "preocupar", "переживать|волноваться" }
P{ "trust", "güvenmek", "vertrauen", "confiance", "confiar|confío", "fidarsi", "confiar", "доверять" }
P{ "guess", "tahmin", "raten|vermuten", "deviner", "supongo|adivinar", "indovinare", "achar|adivinhar", "думаю|угадать" }
P{ "notice", "fark etmek", "bemerken", "remarquer", "notar|aviso", "notare", "notar|perceber", "заметить" }
P{ "confirm", "onaylamak", "bestätigen", "confirmer", "confirmar|confirma", "confermare", "confirmar", "подтвердить" }
P{ "hit", "vurmak|vur", "schlagen|treffen|schlag", "frapper|coup", "golpear|pegar|golpe", "colpire", "bater|acertar", "ударить|бить|удар" }
P{ "build", "inşa etmek|yapmak", "bauen", "construire", "construir", "costruire", "construir", "строить|построить" }
P{ "destroy", "yok etmek", "zerstören", "détruire", "destruir", "distruggere", "destruir", "уничтожить" }
P{ "burn", "yakmak", "brennen|verbrennen", "brûler", "quemar", "bruciare", "queimar", "жечь|сжечь" }
P{ "freeze", "dondurmak", "einfrieren", "geler", "congelar", "congelare", "congelar", "заморозить" }
P{ "clean", "temiz|temizlemek", "sauber|putzen|säubern", "nettoyer|propre", "limpiar|limpio", "pulire|pulito", "limpar|limpo", "чистить|очистить|чистый" }
P{ "clear", "temizle|açık", "klar|räumen|leeren", "clair|vider", "limpiar|despejar|claro", "chiaro|pulire", "claro|limpar", "чистый|очистить|понятно" }
P{ "equip", "kuşanmak|donatmak", "ausrüsten", "équiper", "equipar|equipa", "equipaggiare", "equipar", "надеть|экипировать" }
P{ "defeat", "yenmek", "besiegen", "vaincre", "derrotar", "sconfiggere", "derrotar", "победить" }
P{ "escape", "kaçmak", "entkommen|fliehen", "fuir|échapper", "escapar|huir", "scappare|fuggire", "escapar|fugir", "сбежать|убежать" }
P{ "survive", "hayatta kalmak", "überleben", "survivre", "sobrevivir", "sopravvivere", "sobreviver", "выжить" }
P{ "rescue", "kurtarmak", "retten", "sauver", "rescatar", "salvare", "resgatar|salvar", "спасти" }
P{ "fight", "savaşmak|kavga", "kämpfen|kampf", "combattre|combat", "pelear|luchar|pelea", "combattere|lotta", "lutar|luta", "драться|бой|биться" }
P{ "shoot", "ateş etmek|vurmak", "schießen", "tirer", "disparar|dispara", "sparare", "atirar", "стрелять" }
P{ "teleport", "ışınlan|tp", "teleportieren|porten", "téléporter|tp", "teletransportar|tp", "teletrasportare", "teletransportar|tp", "телепорт|тп" }
P{ "warn", "uyarmak", "warnen", "avertir|prévenir", "avisar|advertir", "avvisare|avvertire", "avisar|alertar", "предупредить" }
P{ "remind", "hatırlatmak", "erinnern", "rappeler", "recordar", "ricordare", "lembrar", "напомнить" }
N{ "guide", "rehber", "führer|anleitung|guide", "guide|guider", "guía|guiar", "guida|guidare", "guia|guiar", "гайд|гид" }
P{ "receive", "almak", "erhalten|bekommen", "recevoir", "recibir", "ricevere", "receber", "получить" }
P{ "swap", "değiştirmek|takas", "tauschen|wechseln", "échanger", "cambiar|intercambiar", "scambiare", "trocar", "поменять|обменять" }
P{ "dodge", "kaçınmak", "ausweichen", "esquiver", "esquivar", "schivare", "desviar|esquivar", "уклониться|доджить" }
P{ "split", "bölmek|paylaş", "teilen|aufteilen", "partager|diviser", "repartir|dividir", "dividere", "dividir", "разделить|поделить" }
N{ "queue", "sıra", "warteschlange|anmelden", "file|tag", "cola", "coda", "fila", "очередь|рег" }
N{ "arena", "arena", "arena", "arène", "arena", "arena", "arena", "арена" }
N{ "faction", "taraf", "fraktion", "faction", "facción", "fazione", "facção", "фракция" }
P{ "honored", "onurlu", "wohlwollend", "honoré", "honorable", "onorato", "honrado", "уважение" }
P{ "revered", "saygın", "respektvoll", "révéré", "venerado", "riverito", "reverenciado", "почтение" }
P{ "exalted", "yüce", "ehrfürchtig", "exalté", "exaltado", "osannato", "exaltado", "превознесение" }
P{ "actually", "aslında", "eigentlich|tatsächlich", "en fait|vraiment", "en realidad|realmente", "in realtà|davvero", "na verdade|realmente", "на самом деле|вообще" }
P{ "enough", "yeter|yeterli", "genug", "assez|suffisant", "suficiente|bastante", "abbastanza", "suficiente|bastante", "достаточно|хватит" }
P{ "both", "ikisi", "beide", "les deux|tous deux", "ambos|ambas|los dos", "entrambi|entrambe", "ambos|ambas", "оба|обе" }
P{ "either", "ya da|hiçbiri", "entweder|auch nicht", "non plus|soit", "cualquiera|tampoco", "neanche|o", "também não|qualquer", "либо|тоже нет" }
P{ "neither", "ne|hiçbiri", "weder|auch nicht", "ni|non plus", "tampoco|ninguno", "neppure|nessuno", "nem|nenhum", "ни|тоже нет" }
P{ "another", "başka|diğer", "anderer|andere|noch ein", "autre|un autre", "otro|otra", "altro|un altro", "outro|outra", "другой|ещё один" }
P{ "every", "her", "jeder|jede|alle", "chaque|tous", "cada|todos", "ogni", "cada|todo", "каждый|все" }
P{ "several", "birkaç", "mehrere", "plusieurs", "varios|varias", "diversi|parecchi", "vários", "несколько" }
P{ "few", "az", "wenige", "peu", "pocos|pocas", "pochi|poche", "poucos|poucas", "мало|несколько" }
P{ "most", "çoğu|en", "meisten", "plupart|plus", "mayoría|más", "maggior parte|più", "maioria|mais", "большинство|самый" }
P{ "least", "en az", "wenigsten|mindestens", "moins", "menos|mínimo", "meno|minimo", "menos|mínimo", "меньше|минимум" }
P{ "whole", "tüm|bütün", "ganz|ganze", "entier", "entero|toda", "intero", "inteiro", "весь|целый" }
P{ "single", "tek", "einzelner|einzig", "seul|unique", "solo|único", "singolo|unico", "único|simples", "один|единственный" }
N{ "half", "yarım", "hälfte|halb", "moitié|demi", "mitad|medio", "metà|mezzo", "metade|meio", "половина|пол" }
P{ "until", "kadar", "bis", "jusqu'à", "hasta", "fino", "até", "пока|до" }
P{ "since", "beri", "seit|seitdem", "depuis", "desde|ya que", "da|siccome", "desde", "с|поскольку" }
P{ "while", "iken", "während", "pendant", "mientras", "mentre", "enquanto", "пока" }
P{ "during", "sırasında", "während", "pendant", "durante", "durante", "durante", "во время" }
P{ "often", "sık sık", "oft", "souvent", "a menudo|frecuentemente", "spesso", "frequentemente", "часто" }
P{ "sometimes", "bazen", "manchmal", "parfois", "a veces", "a volte", "às vezes", "иногда" }
P{ "immediately", "hemen", "sofort|gleich", "tout de suite|immédiatement", "enseguida|inmediatamente", "subito|immediatamente", "imediatamente|já", "сразу|сейчас же" }
P{ "quickly", "hızlıca|çabuk", "schnell", "vite|rapidement", "rápido|rápidamente", "velocemente|subito", "rapidamente|rápido", "быстро" }
P{ "slowly", "yavaşça", "langsam", "lentement", "despacio|lentamente", "lentamente|piano", "devagar|lentamente", "медленно" }
P{ "finally", "sonunda", "endlich", "enfin", "por fin|finalmente", "finalmente", "finalmente", "наконец" }
P{ "alone", "yalnız|tek", "allein|alleine", "seul|seule", "solo|sola", "solo|sola", "sozinho|sozinha", "один|одна" }
P{ "everywhere", "her yerde", "überall", "partout", "en todas partes", "ovunque", "em todo lugar", "везде" }
P{ "somewhere", "bir yerde", "irgendwo", "quelque part", "algún lugar|por ahí", "da qualche parte", "em algum lugar", "где-то" }
P{ "nowhere", "hiçbir yerde", "nirgendwo", "nulle part", "ningún lugar", "da nessuna parte", "lugar nenhum", "нигде" }
P{ "even", "bile", "sogar|selbst", "même", "incluso|aun", "anche|perfino", "até|mesmo", "даже" }
P{ "instead", "yerine", "stattdessen", "à la place", "en su lugar", "invece", "em vez", "вместо" }
P{ "however", "ancak", "jedoch", "cependant", "sin embargo", "tuttavia", "porém", "однако" }
P{ "although", "rağmen", "obwohl", "bien que", "aunque", "sebbene", "embora", "хотя" }
P{ "unless", "olmadıkça", "außer wenn", "à moins que", "a menos que", "a meno che", "a menos que", "если не" }
P{ "translate", "çevirmek|çevir|çeviriyorum", "übersetzen|übersetze|übersetzt", "traduire|traduis|traduit|traduisons|traduites", "traducir|traduzco|traduces|traduce|traducimos|traducen|traduciendo|traducido", "tradurre|traduco|traduci|traduce|tradotto", "traduzir|traduzo|traduz|traduzimos|traduzindo|traduzido", "переводить|перевести|перевожу|переводит|переведи|перевел" }
N{ "translation", "çeviri|tercüme", "übersetzung|übersetzungen", "traduction|traductions", "traducción|traducciones", "traduzione|traduzioni", "tradução|traduções", "перевод|перевода|переводом|переводы" }
N{ "settings", "ayarlar|ayarları", "einstellungen|optionen", "paramètres|options|réglages", "configuración|ajustes|opciones", "impostazioni|opzioni|configurazione", "configurações|opções|ajustes", "настройки|настроек|опции|конфиг" }
N{ "option", "seçenek|opsiyon", "option|optionen", "option|options", "opción|opciones", "opzione|opzioni", "opção|opções", "опция|вариант|настройка" }
N{ "button", "düğme|buton", "knopf|taste|button", "bouton|boutons", "botón|botones", "pulsante|bottone", "botão|botões", "кнопка|кнопку|кнопки" }
N{ "window", "pencere|panel", "fenster|panel", "fenêtre|panneau", "ventana|panel", "finestra|pannello", "janela|painel", "окно|окне|панель" }
N{ "screen", "ekran|ekranda", "bildschirm", "écran", "pantalla", "schermo", "tela", "экран|экране" }
N{ "icon", "simge|ikon", "symbol|icon", "icône", "icono|iconos", "icona", "ícone", "иконка|значок|иконку" }
N{ "minimap", "minimap|küçük harita", "minikarte", "minicarte", "minimapa", "minimappa", "minimapa", "миникарта|миникарте|миникарты" }
N{ "update", "güncelleme|güncelle", "aktualisierung|update|aktualisieren", "mise à jour|actualiser", "actualización|actualizar|actualizado", "aggiornamento|aggiornare", "atualização|atualizar", "обновление|обновить|апдейт" }
N{ "version", "sürüm|versiyon", "version", "version", "versión", "versione", "versão", "версия|версии|версию" }
N{ "patch", "yama|patch", "patch", "patch", "parche", "patch", "patch", "патч|патча" }
P{ "download", "indir|indirmek", "herunterladen|downloaden", "télécharger", "descargar|descargo|descarga", "scaricare|scarica", "baixar|download", "скачать|скачал|загрузить" }
P{ "install", "kur|kurmak|yükle", "installieren|installiert", "installer|installé", "instalar|instalo|instalado", "installare|installato", "instalar|instalado", "установить|установил|установка" }
P{ "reload", "yenile|reload", "neuladen|reload", "recharger", "recargar|recarga", "ricaricare", "recarregar", "перезагрузить|релоад" }
P{ "restart", "yeniden başlat", "neustarten", "redémarrer", "reiniciar|reinicio", "riavviare", "reiniciar", "перезапустить|рестарт" }
P{ "connect", "bağlan|bağlandı", "verbinden|verbunden", "connecter|connecté", "conectar|conectarse|conectado", "connettere|connesso", "conectar|conectado", "подключить|подключиться|коннект" }
N{ "error", "hata|hatalar", "fehler", "erreur|erreurs", "error|errores|fallo|fallos", "errore|errori", "erro|erros", "ошибка|ошибки|ошибку" }
P{ "fix", "düzelt|çözüm", "beheben|reparieren|fixen", "corriger|réparer|fix", "arreglar|corregir|arreglado|solución", "risolvere|sistemare", "corrigir|consertar", "исправить|починить|фикс" }
N{ "test", "test|deneme", "test|testen|probe", "test|tester|essai", "prueba|probar|probando|test", "prova|provare|test", "teste|testar|prova", "тест|тестить|проверка|проверить" }
P{ "reply", "yanıtla|cevapla", "antworten|antwort", "répondre|réponse", "responder|respuesta|contestar|contesto", "rispondere|risposta", "responder|resposta", "ответить|ответ|отвечаю" }
N{ "prefix", "önek", "präfix", "préfixe", "prefijo", "prefisso", "prefixo", "префикс" }
P{ "original", "orijinal|asıl", "original", "original", "original", "originale", "original", "оригинал|оригинальный" }
P{ "automatic", "otomatik", "automatisch", "automatique|automatiquement", "automático|automáticamente", "automatico", "automático", "автоматически|автоматический" }
P{ "manual", "manuel|elle", "manuell", "manuel|manuellement", "manual|manualmente", "manuale", "manual", "вручную|ручной" }
N{ "command", "komut|komutlar", "befehl|befehle", "commande|commandes", "comando|comandos", "comando|comandi", "comando|comandos", "команда|команды" }
P{ "copy", "kopyala", "kopieren", "copier", "copiar|copia", "copiare", "copiar", "копировать|скопировать" }
P{ "paste", "yapıştır", "einfügen", "coller", "pegar", "incollare", "colar", "вставить" }
P{ "enable", "etkinleştir|aç|acik", "aktivieren|aktiviert|aktiv", "activer|activé|actif", "activar|activado|activo", "attivare|attivo", "ativar|ativado|ativo", "включить|включен|активен" }
P{ "disable", "devre dışı|kapat|kapalı", "deaktivieren|deaktiviert", "désactiver|désactivé", "desactivar|desactivado|inactivo", "disattivare|disattivo", "desativar|desativado", "выключить|выключен|отключить" }
N{ "house", "ev|evler", "haus|häuser", "maison|maisons", "casa|casas", "casa|case", "casa|casas", "дом|дома|доме" }
P{ "home", "ev|eve", "zuhause|heim", "maison|chez moi", "casa|hogar", "casa", "casa|lar", "домой|дома" }
N{ "car", "araba|otomobil", "auto|wagen", "voiture", "coche|carro|auto", "macchina|auto", "carro", "машина|машину|авто" }
N{ "phone", "telefon", "telefon|handy", "téléphone|portable", "teléfono|móvil|celular", "telefono|cellulare", "telefone|celular", "телефон|телефоне" }
N{ "computer", "bilgisayar|pc", "computer|rechner|pc", "ordinateur|pc", "ordenador|computadora|pc", "computer|pc", "computador|pc", "компьютер|комп|пк" }
N{ "music", "müzik", "musik", "musique", "música", "musica", "música", "музыка|музыку|музыки" }
N{ "movie", "film|sinema", "film", "film", "película|peli", "film", "filme", "фильм|кино" }
N{ "song", "şarkı", "lied|song", "chanson", "canción", "canzone", "música|canção", "песня|песню" }
N{ "book", "kitap|kitaplar", "buch|bücher", "livre|livres", "libro|libros", "libro|libri", "livro|livros", "книга|книгу|книги" }
N{ "coffee", "kahve", "kaffee", "café", "café", "caffè", "café", "кофе" }
N{ "tea", "çay", "tee", "thé", "té", "tè", "chá", "чай|чая" }
N{ "beer", "bira", "bier", "bière", "cerveza|birra", "birra", "cerveja", "пиво|пива" }
N{ "wine", "şarap", "wein", "vin", "vino", "vino", "vinho", "вино|вина" }
N{ "bread", "ekmek", "brot", "pain", "pan", "pane", "pão", "хлеб|хлеба" }
N{ "meat", "et", "fleisch", "viande", "carne", "carne", "carne", "мясо|мяса" }
N{ "cigarette", "sigara", "zigarette|kippe", "cigarette|clope", "cigarrillo|cigarro|piti", "sigaretta", "cigarro", "сигарета|сигарету|сигареты" }
P{ "smoke", "sigara içmek|duman", "rauchen|rauch", "fumer|fumée", "fumar|fumo|humo", "fumare|fumo", "fumar|fumaça", "курить|курю|дым" }
N{ "rain", "yağmur", "regen|regnet", "pluie|pleut", "lluvia|llueve|llover", "pioggia|piove", "chuva|chove", "дождь|дождя" }
N{ "sun", "güneş", "sonne", "soleil", "sol", "sole", "sol", "солнце" }
P{ "hot", "sıcak", "heiß|warm", "chaud", "caliente|calor", "caldo", "quente|calor", "жарко|горячий" }
P{ "cold", "soğuk", "kalt", "froid", "frío", "freddo", "frio", "холодно|холодный" }
P{ "afternoon", "öğleden sonra", "nachmittag", "après-midi", "tarde", "pomeriggio", "tarde", "днем" }
N{ "night", "gece", "nacht", "nuit", "noche", "notte", "noite", "ночь|ночью" }
N{ "month", "ay", "monat|monate", "mois", "mes|meses", "mese|mesi", "mês", "месяц|месяца" }
N{ "year", "yıl|sene", "jahr|jahre", "an|année|ans", "año|años", "anno|anni", "ano|anos", "год|года|лет" }
N{ "job", "iş|meslek", "arbeit|job", "travail|boulot", "trabajo|curro", "lavoro", "trabalho|emprego", "работа|работе|работу" }
N{ "family", "aile", "familie", "famille", "familia", "famiglia", "família", "семья|семьи" }
N{ "mother", "anne", "mutter|mama", "mère|maman", "madre|mamá", "madre|mamma", "mãe", "мама|мать" }
N{ "father", "baba", "vater|papa", "père|papa", "padre|papá", "padre|papà", "pai", "папа|отец" }
N{ "sister", "kız kardeş|abla", "schwester", "sœur|soeur", "hermana", "sorella", "irmã", "сестра" }
N{ "dog", "köpek", "hund", "chien", "perro|perros", "cane", "cachorro|cão", "собака|пес" }
N{ "cat", "kedi", "katze", "chat", "gato|gatos", "gatto", "gato", "кот|кошка" }
P{ "happy", "mutlu|sevinçli", "glücklich|froh", "heureux|heureuse|content", "feliz|contento|contenta|alegre", "felice|contento", "feliz|contente", "счастливый|рад|рада|счастлив" }
P{ "sad", "üzgün|hüzünlü", "traurig", "triste", "triste|tristes", "triste", "triste", "грустный|грустно|печально" }
P{ "angry", "kızgın|sinirli", "wütend|sauer|böse", "fâché|en colère|énervé", "enfadado|enojado|cabreado|furioso", "arrabbiato", "bravo|irritado|zangado", "злой|зол|сердитый" }
P{ "hungry", "aç|acıktım", "hungrig|hunger", "faim", "hambriento|hambre", "affamato|fame", "fome|faminto", "голодный|голоден" }
P{ "funny", "komik|eğlenceli", "lustig|witzig", "drôle|marrant", "gracioso|divertido|chistoso", "divertente", "engraçado", "смешной|смешно|забавно" }
P{ "crazy", "çılgın|deli", "verrückt", "fou|folle|dingue", "loco|loca|locura", "pazzo|matto", "louco|doido", "сумасшедший|безумный|псих" }
P{ "weird", "garip|tuhaf", "seltsam|komisch|merkwürdig", "bizarre|étrange", "raro|extraño|rara", "strano|bizzarro", "estranho|esquisito", "странный|странно" }
P{ "stupid", "aptal|salak", "dumm|blöd|idiot", "stupide|bête|idiot", "estúpido|tonto|idiota", "stupido|scemo", "estúpido|bobo|idiota", "глупый|тупой|идиот" }
P{ "smart", "akıllı|zeki", "klug|schlau", "intelligent|malin", "listo|inteligente", "intelligente|furbo", "esperto|inteligente", "умный|умно" }
P{ "beautiful", "güzel", "schön|hübsch", "beau|belle|joli", "bonito|hermoso|guapo|precioso", "bello|bella", "bonito|lindo|bela", "красивый|красиво|прекрасный" }
P{ "important", "önemli", "wichtig", "important", "importante", "importante", "importante", "важно|важный" }
P{ "possible", "mümkün", "möglich", "possible", "posible", "possibile", "possível", "возможно|возможный" }
P{ "impossible", "imkansız", "unmöglich", "impossible", "imposible", "impossibile", "impossível", "невозможно" }
P{ "different", "farklı", "anders|verschieden", "différent", "diferente|distinto", "diverso|differente", "diferente", "другой|разный" }
P{ "late", "geç", "spät", "tard|en retard", "tarde", "tardi", "tarde|atrasado", "поздно|опоздал" }
P{ "early", "erken", "früh", "tôt", "temprano|pronto", "presto", "cedo", "рано" }
P{ "forget", "unutmak|unuttum|unut", "vergessen|vergesse", "oublier|oublie", "olvidar|olvido|olvidé|olvidado", "dimenticare|dimentico|dimenticato", "esquecer|esqueci|esqueço", "забыть|забыл|забыла|забывать" }
P{ "remember", "hatırlamak|hatirliyorum|hatırla", "erinnern|erinnere", "rappeler|souvenir|souviens", "recordar|recuerdo|acuerdo", "ricordare|ricordo", "lembrar|lembro", "помнить|помню|вспомнить" }
P{ "teach", "öğretmek", "lehren|beibringen", "enseigner|apprendre", "enseñar|enseño", "insegnare", "ensinar", "учить|обучать|научить" }
P{ "explain", "açıklamak|acikla", "erklären|erkläre", "expliquer|explique", "explicar|explico|explica", "spiegare|spiego", "explicar|explico", "объяснить|объясни|объясняю" }
P{ "change", "değiştirmek|degistir", "ändern|wechseln", "changer|change", "cambiar|cambio|cambia|cambiado", "cambiare|cambio", "mudar|trocar|mudo", "менять|поменять|изменить" }
P{ "choose", "seçmek|sec", "wählen|auswählen", "choisir|choisis", "elegir|elijo|escoger|seleccionar", "scegliere|scelgo", "escolher|escolho", "выбрать|выбираю|выбирать" }
P{ "add", "ekle|eklemek", "hinzufügen", "ajouter|ajoute", "añadir|agregar|añado", "aggiungere|aggiungo", "adicionar|adiciono", "добавить|добавь|добавляю" }
P{ "remove", "kaldır|sil", "entfernen|löschen", "supprimer|enlever|retirer", "quitar|eliminar|borrar|quito", "rimuovere|togliere|eliminare", "remover|apagar|tirar", "удалить|убрать|убери" }
P{ "show", "göster", "zeigen|zeige", "montrer|montre|afficher", "mostrar|muestra|enseñar", "mostrare|mostra", "mostrar|mostra", "показать|покажи|показывает" }
P{ "hide", "gizle|sakla", "verstecken|ausblenden", "cacher|masquer", "ocultar|esconder|oculta", "nascondere", "ocultar|esconder", "скрыть|спрятать" }
P{ "watch", "izle|izlemek", "anschauen|schauen|gucken", "regarder|regarde", "ver|mirar|observa", "guardare|guardo", "assistir|olhar", "смотреть|смотрю" }
P{ "listen", "dinle|dinlemek", "hören|zuhören|hore", "écouter|écoute", "escuchar|escucho|escucha", "ascoltare|ascolto", "ouvir|escutar", "слушать|слушаю" }
P{ "hear", "duymak|duyuyorum", "hören|höre", "entendre|entends", "oír|oigo|escucho", "sentire|sento", "ouvir|ouço", "слышать|слышу|слышишь" }
P{ "hope", "umarım|umuyorum", "hoffen|hoffe", "espérer|espère", "esperar|espero", "sperare|spero", "esperar|espero", "надеяться|надеюсь" }
P{ "believe", "inanmak|inanıyorum", "glauben|glaube", "croire|crois", "creer|creo|crees", "credere|credo", "acreditar|acredito", "верить|верю" }
P{ "hate", "nefret ediyorum", "hassen|hasse", "détester|hais", "odiar|odio|odias", "odiare|odio", "odiar|odeio", "ненавидеть|ненавижу" }
P{ "miss", "kaçırmak|özlemek", "verpassen|vermissen", "manquer|rater", "fallar|extrañar|perder", "mancare|perdere", "errar|sentir falta", "промахнуться|скучать|пропустить" }
P{ "laugh", "gülmek|gülüyorum", "lachen|lache", "rire|ris", "reír|río|risa", "ridere|rido", "rir|rio", "смеяться|смеюсь" }
P{ "move", "hareket et|kımılda", "bewegen|beweg", "bouger|bouge|déplacer", "mover|moverse|muévete", "muovere|muoviti", "mover|mexer", "двигаться|двигайся|отойди" }
N{ "Zephras Isle|zephras", "Zephras Adası|zephras", "Insel Zephras", "Île de Zephras", "Isla Zephras|isla de zephras", "Isola di Zephras", "Ilha de Zephras", "Остров Зефрас|зефрас|остров зефраса" }
N{ "The Riverglades|riverglades", "Nehir Açıklıkları", "Die Flusslichtungen", "Les Clairières-du-Fleuve", "Los Claros del Río|claros del rio", "Le Radure del Fiume", "As Clareiras do Rio", "Речные Поляны|речных полянах" }
N{ "Powderfuse Port", "Barutfitili Limanı", "Pulverzündhafen", "Port Mèchepoudre", "Puerto Mechapólvora", "Porto Micciapolvere", "Porto Pólvora", "Порт Порохового Фитиля" }
N{ "Shen'dralas|shendralas", "Shen'dralas|shendralas", "Shen'dralas", "Shen'dralas", "Shen'dralas", "Shen'dralas", "Shen'dralas", "Шен'дралас|шендралас" }
N{ "Valley of Bones", "Kemikler Vadisi", "Tal der Knochen", "Vallée des Ossements", "Valle de los Huesos", "Valle delle Ossa", "Vale dos Ossos", "Долина Костей" }
N{ "Mount Hyjal|hyjal", "Hyjal Dağı|hyjal", "Berg Hyjal", "Mont Hyjal", "Monte Hyjal", "Monte Hyjal", "Monte Hyjal", "Гора Хиджал|хиджал|хиджале|хиджала" }
N{ "Darkwhisper Gorge", "Karanlıkfısıltı Geçidi", "Flüsterschlucht", "Gorge du Sombre-Murmure", "Garganta Susurro Oscuro", "Gola del Sussurro Oscuro", "Desfiladeiro Sussurro Sombrio", "Теснина Темного Шепота" }
N{ "The Hall of Thanes|hall of thanes", "Thanlar Salonu", "Halle der Thane", "Salle des Thanes", "Salón de los Thanes|salón de thanes", "Sala dei Thane", "Salão dos Thanes", "Зал Танов|зале танов|зала танов" }
N{ "Ruins of Lordaeron", "Lordaeron Harabeleri", "Ruinen von Lordaeron", "Ruines de Lordaeron", "Ruinas de Lordaeron", "Rovine di Lordaeron", "Ruínas de Lordaeron", "Руины Лордерона" }
N{ "Excavation Site", "Kazı Alanı", "Ausgrabungsstätte", "Site de fouilles", "Zona de Excavación", "Sito di Scavo", "Local de Escavação", "Место Раскопок" }
N{ "City of Dalaran|dalaran", "Dalaran Şehri|dalaran", "Stadt Dalaran", "Cité de Dalaran", "Ciudad de Dalaran", "Città di Dalaran", "Cidade de Dalaran", "Город Даларан|даларан|даларане|даларана" }
N{ "The Drowned City|drowned city|tdc", "Batık Şehir", "Die Versunkene Stadt", "La Cité Engloutie", "La Ciudad Sumergida|ciudad sumergida", "La Città Sommersa", "A Cidade Submersa", "Затонувший Город" }
N{ "Krol'dok Stronghold|kroldok stronghold|kroldok|kds", "Krol'dok Kalesi", "Festung Krol'dok", "Forteresse de Krol'dok", "Fortaleza Krol'dok|fortaleza kroldok", "Roccaforte di Krol'dok", "Fortaleza Krol'dok", "Крепость Крол'дока|кролдок|крепость кролдока" }
N{ "Alcaz Prison|alcaz", "Alcaz Hapishanesi|alcaz", "Gefängnis von Alcaz", "Prison d'Alcaz", "Prisión de Alcaz", "Prigione di Alcaz", "Prisão de Alcaz", "Тюрьма Альказа|альказ|тюрьма альказ" }
N{ "Blackmaw Hold|blackmaw|bmh", "Karapençe Kalesi", "Schwarzschlundfestung", "Bastion Gueule-Noire", "Bastión Fauce Negra|fauce negra", "Forte Fauce Nera", "Forte Gorja Negra", "Крепость Черной Пасти|черная пасть|черной пасти" }
N{ "Shaper's Terrace|shapers terrace|sht", "Şekillendirici Terası", "Terrasse der Schöpfer", "Terrasse du Façonneur", "Bancal del Creador|terraza del creador", "Terrazza del Plasmatore", "Terraço do Moldador", "Терраса Творца|террасу творца" }
N{ "The Barrow Deeps|barrow deeps", "Höyük Derinlikleri", "Die Tiefen der Grabhügel", "Les Profondeurs des Galeries", "Las Profundidades del Túmulo|profundidades del tumulo", "Le Profondità del Tumulo", "As Profundezas do Túmulo", "Глубины Курганов" }
N{ "Hyjal Summit", "Hyjal Zirvesi", "Hyjalgipfel", "Sommet d'Hyjal", "Cima de Hyjal", "Vetta di Hyjal", "Pico Hyjal", "Вершина Хиджала" }
N{ "Onyxia's Lair|onyxias lair|ony", "Onyxia'nın İni", "Onyxias Hort", "Repaire d'Onyxia", "Guarida de Onyxia", "Antro di Onyxia", "Covil de Onyxia", "Логово Ониксии" }
N{ "Molten Core", "Erimiş Çekirdek|mc", "Geschmolzener Kern", "Cœur du Magma", "Núcleo de Magma", "Nucleo Ardente", "Núcleo Derretido", "Огненные Недра|мк" }
N{ "Blackwing Lair", "Karakanat İni|bwl", "Pechschwingenhort", "Repaire de l'Aile noire", "Guarida Alanegra", "Fortezza dell'Ala Nera", "Covil Asa Negra", "Логово Крыла Тьмы|лкт" }
N{ "Feralas", "Feralas", "Feralas", "Féralas", "Feralas", "Feralas", "Feralas", "Фералас|фераласе|фераласа|фераласу" }
N{ "Tanaris", "Tanaris", "Tanaris", "Tanaris", "Tanaris", "Tanaris", "Tanaris", "Танарис|танарисе|танариса" }
N{ "Un'Goro Crater|ungoro|un'goro", "Un'Goro Krateri", "Krater von Un'Goro|ungoro|un'goro", "Cratère d'Un'Goro", "Cráter de Un'Goro|ungoro|un'goro|crater de ungoro", "Cratere di Un'Goro", "Cratera Un'Goro", "Кратер Ун'Горо|унгоро|ун'горо" }
N{ "Winterspring", "Kışbaharı", "Winterquell", "Berceau-de-l'Hiver", "Cuna del Invierno", "Fontefredda", "Hibérnia", "Зимние Ключи|зимних ключах" }
N{ "Silithus", "Silithus", "Silithus", "Silithus", "Silithus", "Silitus", "Silithus", "Силитус|силитусе" }
N{ "Thousand Needles", "Bin İğne", "Tausend Nadeln", "Mille Pointes", "Las Mil Agujas|mil agujas", "Millepicchi", "Mil Agulhas", "Тысяча Игл|тысяче игл" }
N{ "Desolace", "Desolace", "Desolace", "Désolace", "Desolace", "Desolanda", "Desolação", "Пустоши|пустошах" }
N{ "Felwood", "Felwood", "Teufelswald", "Gangrebois", "Frondavil", "Vilbosco", "Selva Maleva", "Оскверненный лес" }
N{ "Azshara", "Azshara", "Azshara", "Azshara", "Azshara", "Azshara", "Azshara", "Азшара|азшаре" }
N{ "Redridge Mountains|redridge", "Kızılsırt Dağları", "Rotkammgebirge", "Les Carmines", "Montañas Crestagrana|crestagrana", "Montagne Crestarossa", "Montanhas Cristarrubra", "Красногорье" }
N{ "Plaguelands", "Veba Toprakları", "Pestländer", "Maleterres", "Tierras de la Peste", "Terre Infette", "Terras Pestilentas", "Чумные земли|чумных землях" }
N{ "Arathi Highlands|arathi", "Arathi Yaylası", "Arathihochland", "Hautes-terres Arathies", "Tierras Altas de Arathi", "Altopiani d'Arathi", "Planalto Arathi", "Нагорье Арати|арати" }
N{ "Hillsbrad Foothills|hillsbrad", "Hillsbrad Etekleri", "Vorgebirge des Hügellands", "Contreforts de Hautebrande", "Laderas de Trabalomas|trabalomas", "Alture di Colletorto", "Contraforte de Eira dos Montes", "Предгорья Хилсбрада|хилсбрад|хилсбраде" }
N{ "The Hinterlands|hinterlands", "İç Topraklar", "Hinterland", "Les Hinterlands", "Tierras del Interior", "Entroterra", "Terras Agrestes", "Внутренние земли|внутренних землях" }
N{ "Searing Gorge", "Kavurucu Geçit", "Sengende Schlucht", "Gorge des Vents brûlants", "La Garganta de Fuego", "Gorgia Rovente", "Garganta Abrasadora", "Тлеющее ущелье" }
N{ "Burning Steppes", "Yanan Bozkırlar", "Brennende Steppe", "Steppes ardentes", "Las Estepas Ardientes", "Steppe Ardenti", "Estepes Ardentes", "Пылающие степи" }
N{ "Badlands", "Çorak Diyarlar", "Ödland", "Terres Ingrates", "Tierras Inhóspitas", "Maleterre", "Ermos", "Бесплодные земли" }
N{ "Dustwallow Marsh|dustwallow", "Dustwallow Bataklığı", "Düstermarschen", "Marécage d'Âprefange", "Marjal Revolcafango", "Acquitrini di Dustwallow", "Pântano Vadeoso", "Пылевые топи" }
N{ "Stonetalon Mountains|stonetalon", "Taşpençe Dağları", "Steinkrallengebirge", "Les Serres-Rocheuses", "Sierra Espolón", "Vette di Pietragrigia", "Cordilheira das Torres de Pedra", "Когтистые горы" }
N{ "Darkshore", "Karanlık Kıyı", "Dunkelküste", "Sombrivage", "Costa Oscura", "Rivafosca", "Costa Negra", "Темные берега" }
N{ "Wetlands", "Sulak Alanlar", "Sumpfland", "Les Paluns", "Los Humedales", "Paludi Grigie", "Pantanal", "Болотина" }
N{ "Loch Modan", "Loch Modan", "Loch Modan", "Loch Modan", "Loch Modan", "Loch Modan", "Loch Modan", "Лок Модан" }
N{ "Tirisfal Glades|tirisfal", "Tirisfal Açıklıkları", "Tirisfal", "Clairières de Tirisfal", "Claros de Tirisfal", "Radure di Tirisfal", "Clareiras de Tirisfal", "Тирисфальские леса" }
N{ "Silverpine Forest|silverpine", "Gümüşçam Ormanı", "Silberwald", "Forêt des Pins-Argentés", "Bosque de Argénteos", "Selva di Pinargento", "Floresta de Pinhaprata", "Серебряный бор" }
N{ "Dun Morogh", "Dun Morogh", "Dun Morogh", "Dun Morogh", "Dun Morogh", "Dun Morogh", "Dun Morogh", "Дун Морог" }
N{ "Durotar", "Durotar", "Durotar", "Durotar", "Durotar", "Durotar", "Durotar", "Дуротар" }
N{ "Mulgore", "Mulgore", "Mulgore", "Mulgore", "Mulgore", "Mulgore", "Mulgore", "Мулгор" }
N{ "Teldrassil", "Teldrassil", "Teldrassil", "Teldrassil", "Teldrassil", "Teldrassil", "Teldrassil", "Тельдрассил" }
P{ "what the hell|wth|what the heck", "ne oluyor lan", "was zur hölle", "c'est quoi ce délire", "qué demonios|que diablos", "che diavolo", "que diabos", "какого черта" }
P{ "to be honest|tbh|ngl|not gonna lie", "dürüst olmak gerekirse|açıkçası", "ehrlich gesagt", "pour être honnête|franchement|honnêtement", "para ser sincero|sinceramente", "a dire il vero", "para ser sincero|pra ser sincero", "честно говоря|если честно" }
P{ "in my opinion|imo|imho", "bence|bana göre", "meiner meinung nach", "à mon avis", "en mi opinión", "secondo me", "na minha opinião", "по моему мнению|имхо|по-моему" }
P{ "by the way|btw", "bu arada", "übrigens", "au fait", "por cierto", "a proposito", "aliás", "кстати|кст" }
P{ "for your information|fyi", "bilgin olsun", "zu deiner information|zur info", "pour info", "para tu información|que sepas", "per tua informazione", "para sua informação", "к твоему сведению" }
P{ "right now|rn", "hemen şimdi", "jetzt sofort", "tout de suite", "ahora mismo", "proprio adesso", "agora mesmo", "прямо сейчас" }
P{ "in real life|irl", "gerçek hayatta", "im echten leben", "dans la vraie vie", "en la vida real", "nella vita reale", "na vida real", "в реальной жизни|в реале|ирл" }
P{ "shaking my head|smh", "başımı iki yana sallıyorum", "ich schüttle den kopf", "je secoue la tête", "negando con la cabeza", "scuoto la testa", "negando com a cabeça", "качаю головой" }
P{ "hard reserve|hr|hard res", "sabit rezerv|hr", "hard reserve", "réserve fixe", "reserva fija", "riserva fissa", "reserva fixa", "хард резерв|хр|хард рез" }
P{ "soft reserve|sr|soft res", "soft rezerv|sr", "soft reserve", "réserve souple", "reserva blanda", "riserva soft", "reserva soft", "софт резерв|софт рез" }
P{ "main spec", "ana uzmanlık", "hauptskillung", "spé principale", "spec principal", "spec principale", "spec principal", "мейн спек" }
P{ "off spec|os", "yan uzmanlık|os", "nebenskillung", "spé secondaire", "spec secundaria", "spec secondaria", "spec secundária", "офф спек|ос" }
P{ "pickup group|pug", "rastgele grup|pug", "zufallsgruppe", "groupe aléatoire", "grupo aleatorio", "gruppo casuale", "grupo aleatório", "пуг группа|пуг|пуги" }
P{ "bind on equip|boe", "kuşanınca bağlanır|boe", "beim anlegen gebunden", "lié quand équipé", "se liga al equipar", "vincolato quando equipaggiato", "vinculado ao equipar", "персональный при надевании|бое" }
P{ "bind on pickup|bop", "alınca bağlanır|bop", "beim aufheben gebunden", "lié quand ramassé", "se liga al recoger", "vincolato quando raccolto", "vinculado ao pegar", "персональный при получении|боп" }
P{ "best in slot|bis", "en iyi eşya|bis", "beste ausrüstung", "meilleur équipement", "mejor equipo", "miglior equipaggiamento", "melhor equipamento", "лучший предмет|бис" }
P{ "we are together", "birlikteyiz", "wir sind zusammen", "on est ensemble", "estamos juntos", "siamo insieme", "tamo junto|tmj", "мы вместе" }
P{ "resurrect me", "beni diriltir misin|beni diriltebilir misin|beni diriltebilir mi", "mich wiederbeleben", "me ressusciter", "revivirme", "resuscitarmi", "me ressuscitar", "меня воскресить" }
P{ "i'm going to turn it in|im going to turn it in|going to turn it in|i'm going to hand it in", "teslim etmeye gidiyorum", "ich gebe es gleich ab", "je vais le rendre", "voy a entregarlo", "vado a consegnarlo", "vou entregar isso", "иду сдавать" }
P{ "i already completed it|i've already completed it|already completed it", "onu zaten tamamladım", "ich habe es schon abgeschlossen", "je l'ai déjà terminé", "ya lo he completado", "l'ho già completato", "já terminei", "я уже это выполнил" }
P{ "i love you very much|i love you so much", "seni çok seviyorum", "ich liebe dich sehr", "je t'aime beaucoup", "te quiero mucho|te amo mucho", "ti amo molto", "eu te amo muito", "я тебя очень люблю|я очень тебя люблю" }
P{ "do you still need me|still need me|you still need me", "hâlâ bana ihtiyacın var mı", "brauchst du mich noch", "tu as encore besoin de moi", "todavía me necesitas", "hai ancora bisogno di me", "ainda precisa de mim", "я вам ещё нужен" }
P{ "i'm far away|im far away|i am far away|i'm far|im far", "uzaktayım", "ich bin weit weg", "je suis loin", "estoy lejos", "sono lontano", "estou longe", "я далеко" }
P{ "i'm too far away|im too far away|i am too far away|im too far|i'm too far", "çok uzaktayım", "ich bin zu weit weg", "je suis trop loin", "estoy demasiado lejos", "sono troppo lontano", "estou longe demais", "я слишком далеко" }
P{ "i'm out of range|im out of range|i am out of range", "menzil dışındayım", "ich bin außer Reichweite", "je suis hors de portée", "estoy fuera de alcance|estoy fuera del alcance", "sono fuori portata", "estou fora de alcance", "я вне зоны действия" }
P{ "how long do we have to wait|how long do we need to wait|how long should we wait", "ne kadar beklememiz gerekiyor", "wie lange müssen wir warten", "combien de temps faut-il attendre", "cuánto tenemos que esperar", "quanto dobbiamo aspettare", "quanto tempo temos que esperar", "сколько нам ждать" }
P{ "invite me when you're ready|invite me when you are ready|inv me when ur rdy|invite me when ready", "hazır olduğunda beni davet et", "lad mich ein wenn du bereit bist|ladet mich ein wenn ihr bereit seid", "invite-moi quand tu es prêt", "invítame cuando estés listo", "invitami quando sei pronto", "me convide quando estiver pronto|me convidem quando estiverem prontos", "пригласите меня когда будете готовы|пригласите когда будете готовы|пригласи когда будешь готов" }
P{ "let me know when you're ready|let me know when you are ready|tell me when you're ready|tell me when ready|lmk when ready", "hazır olunca haber ver", "sag Bescheid wenn du bereit bist", "préviens-moi quand tu es prêt", "avísame cuando estés listo", "avvisami quando sei pronto", "me avise quando estiver pronto", "дайте знать когда будете готовы" }
P{ "don't pull until i'm ready|don't pull till i'm ready|don't pull until i am ready|don't pull until im ready", "ben hazır olana kadar çekmeyin", "pullt erst wenn ich bereit bin", "ne pullez pas avant que je sois prêt", "no pulleéis hasta que esté listo", "non pullate finché non sono pronto", "não puxem até eu estar pronto", "не пулите пока я не готов" }
P{ "all the time", "sürekli", "die ganze zeit", "tout le temps", "todo el rato|todo el tiempo", "tutto il tempo", "o tempo todo|toda hora", "всё время" }

-- Forever Chat Translate: more spellings
P{ "do you need help|you need help|do u need help|do you need any help", "yardıma ihtiyacın var mı", "brauchst du Hilfe", "tu as besoin d'aide", "necesitas ayuda", "ti serve aiuto", "precisa de ajuda", "тебе нужна помощь" }
P{ "i'm out of mana|im out of mana|i am out of mana|im oom|i'm oom|i have no mana", "manam bitti", "ich habe kein Mana mehr", "je n'ai plus de mana", "no tengo maná", "ho finito il mana", "estou sem mana", "у меня нет маны" }
P{ "i'm on my way|im on my way|i am on my way", "yoldayım", "ich bin unterwegs", "je suis en route", "estoy en camino", "sto arrivando", "estou a caminho", "я уже иду" }
P{ "do you have room|got room|any room|any spots left|any spots|got a spot|room for one more|do you have a spot", "yer var mı", "habt ihr noch Platz|platz frei|noch platz|noch platz frei", "vous avez de la place|il reste une place|une place|encore une place", "tenéis sitio|hay sitio|queda hueco|queda sitio", "avete posto|c'è posto", "tem vaga|ainda tem vaga", "есть место|место есть|есть места|места есть|есть слот" }
P{ "can you invite me|can i get an invite|can i get inv|can u inv me|can you inv me|can u invite me", "beni davet eder misin", "kannst du mich einladen", "tu peux m'inviter|tu m'invites|vous pouvez m'inviter|pouvez-vous m'inviter", "puedes invitarme|me invitas|me puedes invitar", "puoi invitarmi", "pode me convidar|vc pode me convidar", "можешь меня пригласить|можно инв|можно инвайт|кинете инв" }
P{ "not ready yet|not ready|not rdy|not rdy yet|i'm not ready yet|im not ready yet|i am not ready yet", "henüz hazır değilim", "noch nicht bereit", "pas encore prêt", "aún no estoy listo", "non sono ancora pronto", "ainda não estou pronto", "ещё не готов" }
P{ "thanks everyone|ty all|thx all|thanks all|ty everyone", "herkese teşekkürler", "danke an alle", "merci à tous", "gracias a todos", "grazie a tutti", "obrigado a todos", "всем спасибо|спс всем|всем спс" }
P{ "invite me please|inv me pls|inv me plz|invite me pls|inv me please|pls inv me|please invite me", "lütfen beni davet et", "lad mich bitte ein", "invite-moi s'il te plaît", "invítame por favor", "invitami per favore", "me convida por favor", "пригласи меня пожалуйста" }
P{ "resurrect me please|res pls|rez pls|ress pls|res plz|rez plz|ress plz|res please|rez please|ress please|res me|rez me|ress me|res me pls|rez me pls|ress me pls", "lütfen beni dirilt", "beleb mich bitte wieder|bitte rezzen|rezz bitte|wiederbeleben bitte", "ressuscite-moi s'il te plaît|rez stp|res stp", "resucítame por favor|res porfa|reviveme|revivir por favor", "rianimami per favore", "me ressuscita por favor|ress pf|me revive", "воскреси меня пожалуйста|рес плз|рес плиз|ресните|ресни|воскреси пожалуйста" }
P{ "away from keyboard|afk", "bilgisayar başında değilim", "kurz weg vom PC", "absent", "ausente", "assente", "ausente", "отошёл|афк" }
P{ "thanks for the group|ty for group|ty for grp|ty for the group|thanks for group|thx for group|thx for grp|tyfg", "grup için teşekkürler", "danke für die Gruppe|danke für gruppe", "merci pour le groupe", "gracias por el grupo", "grazie per il gruppo", "obrigado pelo grupo", "спасибо за группу|спс за пати|спасибо за пати" }
P{ "don't pull yet|dont pull yet|no pull yet|wait before pulling", "henüz çekmeyin", "noch nicht pullen", "ne pullez pas encore", "no pulleéis todavía", "non pullate ancora", "não puxem ainda", "пока не пуллить|пока не пулите|не пульте пока|пока не пульте" }
P{ "what level are you|what lvl are you|what lvl are u|what level are u|what lvl r u|what level r u|what lvl|what level", "kaç levelsin", "welches Level hast du|welches lvl|welches level", "tu es niveau combien", "qué nivel tienes", "che livello sei", "qual é o seu nível", "какой у тебя уровень|какой лвл|какой уровень" }
P{ "i need help|i need some help|need help pls", "yardıma ihtiyacım var", "ich brauche Hilfe|ich brauch hilfe", "j'ai besoin d'aide", "necesito ayuda", "ho bisogno di aiuto", "preciso de ajuda", "мне нужна помощь|помогите плиз" }
P{ "how to get there", "oraya nasıl gideceğimi", "wie ich dorthin komme", "comment y aller", "cómo llegar ahí", "come arrivarci", "como chegar lá", "как туда добраться" }
P{ "looking for group|lfg|lf group", "grup arıyorum|parti arıyorum|lfg", "suche gruppe|ich suche eine gruppe|suche eine gruppe", "cherche groupe|je cherche un groupe|cherche un groupe", "busco grupo|buscando grupo|busco party", "cerco gruppo|cerco un gruppo", "procuro grupo|procurando grupo", "ищу группу|ищу пати|ищу гр|нужна пати|нужна группа" }
P{ "lfg|lf group", "parti arıyorum|lfg", "ich suche eine gruppe|suche eine gruppe", "je cherche un groupe|cherche un groupe", "buscando grupo|busco party", "cerco un gruppo", "procurando grupo", "ищу пати|ищу гр|нужна пати|нужна группа" }
P{ "looking for more|lfm|lf more", "oyuncu arıyorum|adam lazım|lfm", "suche spieler|suche leute", "cherche joueurs|cherche du monde", "busco gente|busco jugadores|faltan jugadores|buscamos gente", "cerco giocatori|cerco gente|cerchiamo giocatori", "procuro jogadores|procuro gente|faltam jogadores", "нужны люди|нужен народ|добор в пати|нужны еще" }
P{ "lfm|lf more", "adam lazım|lfm", "suche leute", "cherche du monde", "busco jugadores|faltan jugadores|buscamos gente", "cerco gente|cerchiamo giocatori", "procuro gente|faltam jogadores", "нужен народ|добор в пати|нужны еще" }
P{ "need healer|lf healer|lf heal|lfm healer|need heal|need a healer", "healer lazım|şifacı lazım", "brauchen heiler|suche heiler|suche heal|brauche heiler|heiler gesucht", "besoin d'un soigneur|cherche heal|cherche healer|besoin heal|besoin healer|manque heal", "necesitamos sanador|falta healer|falta heal|falta sanador|busco healer|busco heal|necesito heal|necesito healer", "serve curatore|cerco healer|cerco heal|manca healer|serve heal|serve un healer", "precisamos de curador|preciso de healer|preciso de heal|falta healer|falta heal|procuro healer", "нужен хил|нужен хилер|нид хил|ищем хила|хил нужен|нужен лекарь" }
P{ "lf healer|lf heal|lfm healer|need heal|need a healer", "healer lazim|şifacı lazım", "suche heiler|suche heal|brauche heiler|heiler gesucht", "cherche heal|cherche healer|besoin heal|besoin healer|manque heal", "falta healer|falta heal|falta sanador|busco healer|busco heal|necesito heal|necesito healer", "cerco healer|cerco heal|manca healer|serve heal|serve un healer", "preciso de healer|preciso de heal|falta healer|falta heal|procuro healer", "нужен хилер|нид хил|ищем хила|хил нужен|нужен лекарь" }
P{ "last spot|1 spot left|one spot left", "son yer|1 yer|son slot", "letzter platz", "dernière place", "último hueco|ultimo puesto|ultimo lugar|queda 1 hueco", "ultimo posto", "última vaga|1 vaga", "последнее место|1 слот|одно место|последний слот" }
P{ "invite please|inv pls|inv plz|inv please|invite pls|invite plz", "davet lütfen|inv pls", "einladen bitte|inv bitte|bitte einladen", "invite s'il te plaît|inv stp|inv svp|invite stp|invite svp", "invítame por favor|inv porfa|invita porfa|inv por favor|invita por favor|invítame porfa", "invita per favore|inv per favore|inv pls", "convida por favor|inv pf|inv pfv|convida pf", "инвайт пожалуйста|инв плз|инв пожалуйста|пригласи пожалуйста|инвайт плз" }
P{ "inv pls|inv plz|inv please|invite pls|invite plz", "inv pls", "inv bitte|bitte einladen", "inv stp|inv svp|invite stp|invite svp", "inv porfa|invita porfa|inv por favor|invita por favor|invítame porfa", "inv per favore|inv pls", "inv pf|inv pfv|convida pf", "инв плз|инв пожалуйста|пригласи пожалуйста|инвайт плз" }
P{ "can i join|may i join", "katılabilir miyim", "kann ich mitkommen|darf ich mitkommen", "je peux vous rejoindre|puis je rejoindre", "puedo unirme|me puedo unir", "posso unirmi", "posso entrar", "можно с вами|возьмете меня|можно в пати|можно к вам" }
P{ "share quest|share quest please|share q|pls share", "görevi paylaş|quest paylaş", "teile die quest|quest teilen|bitte teilen", "partage la quête|partage quete", "comparte la misión|comparte mision|comparte quest|compartir mision|pasa la mision", "condividi la missione|condividi quest|condividi missione", "compartilha a missão|compartilha quest|compartilha missao", "поделись квестом|шарни квест|кинь квест|поделитесь квестом|дайте квест" }
P{ "share quest please|share q|pls share", "gorevi paylas|quest paylaş", "quest teilen|bitte teilen", "partage quete", "comparte mision|comparte quest|compartir mision|pasa la mision", "condividi quest|condividi missione", "compartilha quest|compartilha missao", "шарни квест|кинь квест|поделитесь квестом|дайте квест" }
P{ "summon please|summon pls|summon plz|sum pls|sum plz|need summon|summ pls|summon me pls|summon me please", "summon lütfen|sum pls", "port bitte|bitte porten|kann wer porten", "invocation s'il te plaît|sum stp|sum svp", "invócame por favor|sum porfa|invoca por favor|necesito sum|invocación por favor", "evocazione per favore", "invocação por favor|sum pf", "суммон пожалуйста|сум плз|сумон плз|суммон плз|дайте сум|можно сум" }
P{ "want to buy|wtb", "satın almak istiyorum|alınır", "kaufe|ich will kaufen", "j'achète|achete|je veux acheter", "compro|quiero comprar", "compro|voglio comprare", "compro|quero comprar", "куплю|втб" }
P{ "wtb", "alınır", "ich will kaufen", "achete|je veux acheter", "quiero comprar", "voglio comprare", "quero comprar", "втб" }
P{ "want to sell|wts", "satmak istiyorum|satılık", "verkaufe|ich will verkaufen", "je vends|vends|je veux vendre", "vendo|quiero vender", "vendo|voglio vendere", "vendo|quero vender", "продам|втс" }
P{ "wts", "satılık", "ich will verkaufen", "vends|je veux vendre", "quiero vender", "voglio vendere", "quero vender", "втс" }
P{ "how much does it cost|how much is it|how much is that|how much is this|what price|what is the price", "kaç para|ne kadar tutar", "wie viel kostet|was kostet", "combien ça coûte|c'est combien", "cuánto cuesta|cuanto vale|cuanto es", "quanto costa|quanto viene", "quanto custa|quanto e|quanto tá|qual o preço", "сколько стоит|почем|какая цена|цена какая" }
P{ "how much is it|how much is that|how much is this|what price|what is the price", "ne kadar tutar", "was kostet", "c'est combien", "cuanto vale|cuanto es", "quanto viene", "quanto e|quanto tá|qual o preço", "почем|какая цена|цена какая" }
P{ "for free", "ücretsiz|bedava", "kostenlos|umsonst|gratis", "gratuitement|gratuit", "gratis|de gratis", "gratis", "de graça|gratis", "бесплатно|даром|на халяву" }
P{ "auction house", "müzayede evi", "auktionshaus", "hôtel des ventes|hdv", "casa de subastas|subasta", "casa d'aste", "casa de leilões", "аукцион|аук" }
P{ "out of mana|oom|no mana", "manam bitti|oom", "kein mana|habe kein mana", "plus de mana|j'ai plus de mana|pas de mana", "sin maná|no tengo mana", "senza mana|finito il mana|non ho mana", "sem mana|estou sem mana|acabou a mana", "нет маны|маны нет|оом" }
P{ "oom|no mana", "oom", "habe kein mana", "j'ai plus de mana|pas de mana", "no tengo mana", "finito il mana|non ho mana", "estou sem mana|acabou a mana", "маны нет|оом" }
P{ "on my way|omw|coming now", "yoldayım|geliyorum", "bin unterwegs|ich komme", "j'arrive|en route|j'y vais", "en camino|voy para alla|ya voy|estoy yendo", "sto arrivando|in arrivo", "a caminho|estou indo|ja vou|to indo", "уже иду|бегу|в пути|лечу|уже бегу|иду к вам" }
P{ "omw|coming now", "geliyorum", "ich komme", "en route|j'y vais", "voy para alla|ya voy|estoy yendo", "in arrivo", "estou indo|ja vou|to indo", "бегу|в пути|лечу|уже бегу|иду к вам" }
P{ "wait a second|wait a sec|one sec|1 sec|wait please|wait pls|hold on|hang on", "bir saniye bekle|bi saniye|bi dk", "warte kurz|einen moment|warte mal|kurz warten", "attends une seconde|attends un peu", "espera un segundo|espera un momento", "aspetta un secondo|aspetta un attimo", "espera um segundo|espera um pouco", "подожди секунду|минутку|подождите немного" }
P{ "wait a sec|one sec|1 sec|wait please|wait pls|hold on|hang on", "bi saniye|bi dk", "einen moment|warte mal|kurz warten", "attends un peu", "espera un momento", "aspetta un attimo", "espera um pouco", "минутку|подождите немного" }
P{ "watch out|be careful", "dikkat et", "pass auf|vorsicht|passt auf", "fais attention|attention", "ten cuidado|cuidado", "fai attenzione|attenzione", "toma cuidado|cuidado", "осторожно|аккуратно|берегись|осторожнее" }
P{ "run away|flee", "kaçın", "lauf weg|lauft weg", "fuis|fuyez", "huye|huid|corred", "scappa|scappate", "foge|fujam", "беги|бегите|убегай" }
P{ "follow me", "beni takip et|beni takip edin", "folg mir|folgt mir|folge mir|mir nach", "suis-moi|suivez-moi", "sígueme|seguidme", "seguimi|seguitemi", "me segue|siga-me|sigam-me", "иди за мной|за мной|идите за мной" }
P{ "let's go|lets go|go go|go go go|gogo|gogogo", "hadi gidelim|gidelim|hadi", "los geht's|los gehts|auf gehts|auf geht's", "allons-y|on y va|c'est parti", "vamos|vamonos", "andiamo|dai andiamo|partiamo", "vamos lá|bora|partiu", "погнали|поехали|гоу|го|го го|пошли" }
P{ "lets go|go go|go go go|gogo|gogogo", "gidelim|hadi", "los gehts|auf gehts|auf geht's", "on y va|c'est parti", "vamonos", "dai andiamo|partiamo", "bora|partiu", "поехали|гоу|го|го го|пошли" }
P{ "come here", "buraya gel|gel buraya", "komm her|kommt her", "viens ici|venez ici", "ven aquí|venid aqui", "vieni qui|venite qui", "vem aqui|vem ca|venham aqui", "иди сюда|идите сюда" }
P{ "don't pull|stop pulling|dont pull|no pull|do not pull", "pull yapma|pull atma|pull etme|çekme", "nicht pullen", "ne pull pas", "no pullees|no jales", "non pullare", "não pulla|não puxa|não puxe", "не пуллить|не пулить|не агри|не пуль|не пулите|не пульте" }
P{ "need help|help please|help pls", "yardım lazım|yardım et", "brauche hilfe|hilf mir|hilfe bitte", "besoin d'aide|aidez-moi|besoin aide", "necesito ayuda|ayuda por favor", "ho bisogno di aiuto|aiutami|aiuto per favore", "preciso de ajuda|me ajuda|ajuda por favor", "нужна помощь|помогите|помоги|помоги пожалуйста" }
P{ "need resurrection|need res|need rez|need ress", "diriltme lazım|res lazım", "brauche wiederbelebung", "besoin de résurrection", "necesito resurrección", "serve resurrezione", "preciso de ressurreição", "нужен рес" }
P{ "need water|water please|water pls", "su lazım", "brauche wasser", "besoin d'eau", "necesito agua|agua por favor|agua porfa", "serve acqua", "preciso de água|água por favor|água pf", "нужна вода|дай воды|воды пожалуйста|воды плз" }
P{ "need food|food please|food pls", "yemek lazım", "brauche essen", "besoin de nourriture", "necesito comida|comida por favor", "serve cibo", "preciso de comida", "нужна еда|дай еды|еды пожалуйста" }
P{ "need buff|buff please|buff pls|buffs please", "buff lazım", "brauche buff", "besoin de buff", "necesito buff|necesito bufo|bufos por favor|bufo porfa|buff porfa", "serve buff", "preciso de buff", "нужен баф|баф плз|бафни|дайте баф|бафы пожалуйста" }
P{ "thank you|thanks|thx|ty|tysm|thank you very much|thanks a lot", "teşekkür ederim|teşekkürler|sağol", "danke|vielen dank|danke schön|danke sehr", "merci|merci beaucoup|mrc", "gracias|muchas gracias|mil gracias|grx", "grazie|grazie mille|molte grazie", "obrigado|muito obrigado|obrigada|valeu|vlw|obg", "спасибо|спс|спасибо большое|благодарю|сяб" }
P{ "thanks|thx|ty|tysm|thank you very much|thanks a lot", "teşekkürler|sağol", "vielen dank|danke schön|danke sehr", "merci beaucoup|mrc", "muchas gracias|mil gracias|grx", "grazie mille|molte grazie", "muito obrigado|obrigada|valeu|vlw|obg", "спс|спасибо большое|благодарю|сяб" }
P{ "you're welcome|you are welcome|yw", "rica ederim", "gern geschehen|bitte schön", "de rien|derien", "de nada", "di niente|prego", "de nada", "не за что" }
P{ "no problem|np|no worries", "sorun değil|sıkıntı yok", "kein problem|passt schon|alles gut|kein ding", "pas de problème|t'inquiète|pas de souci", "no hay problema|sin problema|no pasa nada", "nessun problema|non c'è problema", "sem problema|sem problemas", "без проблем|ничего страшного|не проблема" }
P{ "np|no worries", "sıkıntı yok", "passt schon|alles gut|kein ding", "t'inquiète|pas de souci", "sin problema|no pasa nada", "non c'è problema", "sem problemas", "ничего страшного|не проблема" }
P{ "my bad|my fault", "benim hatam|hatam", "mein fehler", "c'est ma faute|ma faute", "culpa mía|mala mia", "colpa mia", "foi mal", "моя вина|мой косяк" }
P{ "good job|well done|nice job|gj", "iyi iş|aferin|eline sağlık", "gute arbeit|gut gemacht", "bien joué|bon travail", "buen trabajo|bien hecho", "ottimo lavoro|ben fatto|bravi", "bom trabalho|mandou bem", "хорошая работа|молодцы|молодец|красавцы|отлично сработано" }
P{ "well done|nice job|gj", "aferin|eline sağlık", "gut gemacht", "bon travail", "bien hecho", "ben fatto|bravi", "mandou bem", "молодцы|молодец|красавцы|отлично сработано" }
P{ "good luck|gl", "iyi şanslar|bol şans", "viel glück|viel erfolg", "bonne chance", "buena suerte", "buona fortuna", "boa sorte", "удачи|гл" }
P{ "see you later|cya|see ya|good bye|goodbye", "sonra görüşürüz|görüşürüz", "bis später|bis dann|tschüss|mach's gut", "à plus tard|à plus|au revoir", "hasta luego|nos vemos|hasta pronto|adios", "a dopo|ci vediamo|ci vediamo dopo|arrivederci", "até mais|flw|tchau", "увидимся позже|до встречи|бб" }
P{ "cya|see ya|good bye|goodbye", "görüşürüz", "bis dann|tschüss|mach's gut", "à plus|au revoir", "nos vemos|hasta pronto|adios", "ci vediamo|ci vediamo dopo|arrivederci", "flw|tchau", "до встречи|бб" }
P{ "be right back|back in a sec|one minute|brb", "hemen döneceğim|az sonra geliyorum", "bin gleich wieder da|bin gleich da|kurz weg", "je reviens tout de suite|je reviens|re", "vuelvo enseguida|ya vuelvo|ahora vuelvo", "torno subito", "já volto|volto ja", "скоро вернусь|сейчас вернусь|отойду на минуту|отошел" }
P{ "i am back|i'm back|back now", "geri döndüm|geldim", "bin wieder da", "je suis de retour|me revoilà", "ya volví|ya estoy|volvi", "sono tornato", "voltei", "я вернулся|я тут|вернулся" }
P{ "i have to go|gotta go|gtg|have to go", "gitmem lazım|gitmem gerek|gitmem gerekiyor", "ich muss gehen|ich muss los", "je dois y aller|je dois partir", "me tengo que ir|tengo que irme", "devo andare", "preciso ir|tenho que ir", "мне пора идти|мне надо идти|пора уходить" }
P{ "i don't know|idk|no idea", "bilmiyorum|bilmem", "ich weiß nicht|keine ahnung", "je ne sais pas|je sais pas|jsp|aucune idée", "no lo sé|ni idea", "non lo so|non so|nessuna idea", "não sei|sei lá", "я не знаю|не знаю|хз|без понятия|понятия не имею" }
P{ "idk|no idea", "bilmem", "ich weiss nicht|keine ahnung", "je sais pas|jsp|aucune idée", "ni idea", "non so|nessuna idea", "sei lá", "не знаю|хз|без понятия|понятия не имею" }
P{ "where are you|where are u|where r u|where r you|where u at", "neredesin|nerdesin|neredesiniz", "wo bist du|wo seid ihr", "où es-tu|t'es où|vous êtes où|tu es où", "dónde estás|donde estais", "dove sei|dove siete", "onde você está|onde vc ta|cadê você", "где ты|где вы|ты где|вы где" }
P{ "where are u|where r u|where r you|where u at", "nerdesin|neredesiniz", "wo seid ihr", "t'es où|vous êtes où|tu es où", "donde estais", "dove siete", "onde vc ta|cadê você", "где вы|ты где|вы где" }
P{ "what happened", "ne oldu|noldu", "was ist passiert", "qu'est-ce qui s'est passé|que s'est-il passé", "qué pasó|que ha pasado", "cosa è successo|cos'è successo", "o que aconteceu|oq aconteceu", "что случилось|что произошло" }
P{ "how are you|how r u|how are u", "nasılsın|naber|nasılsınız", "wie geht es dir|wie gehts|wie geht's", "comment ça va|comment vas-tu|comment allez-vous", "cómo estás|cómo vas", "come stai|come va", "como vai", "как дела|как сам|че как|как поживаешь" }
P{ "how r u|how are u", "naber|nasılsınız", "wie gehts|wie geht's", "comment vas-tu|comment allez-vous", "cómo vas", "come va", "como vai", "как сам|че как|как поживаешь" }
P{ "nice to meet you", "tanıştığımıza memnun oldum", "freut mich", "enchanté|enchantée", "encantado de conocerte|encantada de conocerte|mucho gusto", "piacere di conoscerti", "prazer em te conhecer|prazer em conhecer", "приятно познакомиться" }
P{ "are you ready|are u ready|r u ready|r u rdy|are you rdy|u ready", "hazır mısın|hazır mısınız", "bist du bereit|seid ihr bereit", "tu es prêt|vous êtes prêts|tu es prête", "estás listo|estais listos|estás lista", "sei pronto|siete pronti|sei pronta", "você está pronto|você está pronta|vocês estão prontos", "ты готов|вы готовы|ты готова" }
P{ "are u ready|r u ready|r u rdy|are you rdy|u ready", "hazır mısınız", "seid ihr bereit", "vous êtes prêts|tu es prête", "estais listos|estás lista", "siete pronti|sei pronta", "você está pronta|vocês estão prontos", "вы готовы|ты готова" }
P{ "need 1 more|lf1m", "1 kişi daha lazım", "noch 1 platz", "manque 1 joueur", "falta 1 más", "manca 1 giocatore", "falta mais 1", "нужен ещё 1|лф1м" }
P{ "too many", "çok fazla", "zu viele", "trop de", "demasiados|demasiadas", "troppi|troppe", "muitos demais|muitas demais", "слишком много" }
P{ "too much", "çok fazla", "zu viel", "trop", "demasiado", "troppo", "muito demais", "слишком много" }
P{ "where are you from", "nerelisin", "woher kommst du", "d'où viens-tu", "de dónde eres", "di dove sei", "de onde você é", "ты откуда|откуда ты|вы откуда|откуда вы" }
P{ "right down here|down here", "hemen burada aşağıda|burada aşağıda", "direkt hier unten|hier unten|gleich hier unten", "juste ici en bas|juste en bas|ici en bas", "justo aquí abajo|aquí abajo", "proprio qui sotto|qui sotto", "bem aqui embaixo|aqui embaixo|logo aqui embaixo", "прямо здесь внизу|прямо тут внизу|здесь внизу|тут внизу" }
P{ "down here", "hemen burada asagida|burada aşağıda", "hier unten|gleich hier unten", "juste en bas|ici en bas", "aquí abajo", "qui sotto", "aqui embaixo|logo aqui embaixo", "прямо тут внизу|здесь внизу|тут внизу" }
P{ "right up here|up here", "hemen burada yukarıda|burada yukarıda", "direkt hier oben|hier oben", "juste ici en haut|juste en haut|ici en haut", "justo aquí arriba|aquí arriba", "proprio qui sopra|qui sopra", "bem aqui em cima|aqui em cima", "прямо здесь наверху|здесь наверху|тут наверху" }
P{ "up here", "burada yukarıda", "hier oben", "juste en haut|ici en haut", "aquí arriba", "qui sopra", "aqui em cima", "здесь наверху|тут наверху" }
P{ "over here", "bu tarafta", "hier drüben", "par ici", "por aquí", "da questa parte", "por aqui", "сюда" }
P{ "over there", "şu tarafta", "dort drüben", "par là", "por allí", "da quella parte", "por ali", "вон там" }
P{ "straight ahead", "dümdüz ileri", "geradeaus", "tout droit", "todo recto", "sempre dritto", "em frente", "прямо вперед" }
P{ "on the left", "solda", "auf der linken seite", "à gauche", "a la izquierda", "a sinistra", "à esquerda", "слева" }
P{ "on the right", "sağda", "auf der rechten seite", "à droite", "a la derecha", "a destra", "à direita", "справа" }
P{ "flight point|flight path|fp", "uçuş noktası|uçuş noktasında|uçuş noktasına", "flugpunkt", "point de vol", "punto de vuelo", "punto di volo", "ponto de voo", "точка полёта|точке полёта|точку полёта" }
P{ "flight master", "uçuş ustası|uçuş ustasının|uçuş ustasına|uçuş ustasında|uçuş ustasından", "flugmeister", "maître de vol", "maestro de vuelo", "maestro di volo", "mestre de voo", "распорядитель полётов|мастер полётов|мастера полётов|распорядителя полётов|распорядителю полётов|распорядителем полётов" }
P{ "summoning stone|meeting stone", "çağırma taşı", "versammlungsstein", "pierre de rencontre", "piedra de encuentro", "pietra d'evocazione", "pedra de encontro", "камень призыва" }
P{ "there is|there are", "var", "es gibt", "il y a", "hay", "c'è|ci sono", "tem", "есть" }
P{ "not yet", "henüz değil", "noch nicht", "pas encore", "todavía no|aún no", "non ancora", "ainda não", "ещё не" }
P{ "don't worry", "merak etme", "keine sorge", "t'inquiète pas|tkt|ne t'inquiète pas", "no te preocupes", "non ti preoccupare", "não se preocupe", "не волнуйся" }
P{ "almost there", "neredeyse geldim", "fast da", "j'y suis presque", "casi llego", "ci sono quasi", "quase lá", "почти на месте" }
P{ "my bags are full", "çantalarım dolu", "meine taschen sind voll", "mes sacs sont pleins", "tengo las bolsas llenas", "ho le borse piene", "minhas bolsas estão cheias", "сумки полные" }
P{ "how much", "ne kadar", "wie viel|wieviel", "combien", "cuánto|cuánta", "quanto|quanta", "quanto|quanta", "сколько" }
P{ "how many", "kaç tane", "wie viele", "combien", "cuántos|cuántas", "quanti|quante", "quantos|quantas", "сколько" }
P{ "what do you need", "neye ihtiyacın var", "was brauchst du", "de quoi as-tu besoin", "qué necesitas", "di cosa hai bisogno", "o que você precisa", "что тебе нужно" }
P{ "i need to repair|i have to repair|i must repair", "tamir etmem lazım", "ich muss reparieren", "je dois réparer", "necesito reparar", "devo riparare", "preciso consertar", "мне нужно починить|мне надо починить" }
P{ "one moment", "bir dakika", "einen moment", "un instant", "un momento|momentito", "un attimo|un momentino", "um momento|um momentinho", "минутку|минуточку|секундочку" }
P{ "okay", "tamam|tamamdır", "in Ordnung|passt schon|alles klar", "d'accord|dac", "vale|okey", "va bene", "beleza|blz|tá bom", "ладно|окей" }
P{ "exactly", "aynen|aynen öyle", "genau|genau so", "exactement|exact", "exacto|exactamente", "esatto|esattamente", "exato|exatamente", "именно|именно так" }
P{ "absolutely", "kesinlikle", "absolut", "carrément|tout à fait", "totalmente", "assolutamente", "absolutamente", "абсолютно" }
P{ "dunno|idk|i dunno", "bilmem", "keine Ahnung", "sais pas", "ni idea", "boh", "sei lá", "хз" }
N{ "stairs", "merdiven|merdivenler", "treppe|treppen", "escalier|escaliers", "escaleras|escalera", "scale|scala", "escada|escadas", "лестница|лестнице|лестницы|лестницу" }
P{ "straight", "düz", "gerade|geradeaus", "droit", "recto|derecho", "dritto|diritto", "reto|em frente", "прямо|ровно" }
P{ "upstairs", "yukarıda", "oben", "en haut", "arriba", "sopra", "lá em cima|em cima", "наверху" }
P{ "downstairs", "aşağıda", "unten", "en bas", "abajo", "giù", "lá embaixo|embaixo", "внизу" }
P{ "back", "geri|arka", "zurück|hinten", "retour|arrière", "atrás|vuelta", "indietro|dietro", "volta|atrás", "назад|обратно" }
N{ "gate", "kapı", "tor", "porte|portail", "puerta|portón", "cancello|porta", "portão", "ворота|ворот" }
N{ "camp", "kamp", "lager", "camp|campement", "campamento", "accampamento|campo", "acampamento", "лагерь|лагере" }
P{ "repair", "tamir|onarmak", "reparieren|repariere|repariert", "réparer|répare", "reparar|reparo|repara|reparado", "riparare|riparo|ripara|riparato", "consertar|reparar|conserto|consertado", "починить|чинить|починил|ремонт" }
P{ "trash", "çöp", "müll|schrott|abfall", "camelote|ordures|poubelle", "basura|chatarra", "spazzatura|rottame", "lixo|sucata", "хлам|мусор" }
N{ "vendor", "satıcı|tüccar", "händler|verkäufer", "marchand|vendeur", "vendedor|mercader|comerciante", "mercante|venditore", "vendedor|comerciante", "торговец|торговцу|торговца|торговцем|вендор" }
N{ "gear", "ekipman|teçhizat", "ausrüstung", "équipement", "equipo|equipamiento", "equipaggiamento", "equipamento", "снаряжение|экипировка|шмот" }
N{ "armor", "zırh", "rüstung", "armure", "armadura", "armatura", "armadura", "броня|броню|брони|броне" }
N{ "potion", "iksir|iksirler", "trank|tränke", "potion|potions", "poción|pociones", "pozione|pozioni", "poção|poções", "зелье|зелья|зелий|банка|банки" }
N{ "flask", "şişe", "fläschchen", "flacon", "frasco", "fiasco", "frasco", "настой|фласка" }
N{ "bandage", "bandaj|sargı", "verband|verbände", "bandage|bandages", "venda|vendas", "benda|bende", "atadura|bandagem", "бинт|бинты" }
N{ "gem", "mücevher|taş", "edelstein|edelsteine", "gemme|gemmes", "gema|gemas", "gemma|gemme", "gema|gemas", "камень|самоцвет" }
N{ "hearthstone", "ocak taşı|hs", "ruhestein", "pierre de foyer", "piedra de hogar", "pietra del ritorno", "pedra de regresso", "камень возвращения|хс" }
N{ "auction", "müzayede|ah", "auktion|auktionshaus", "enchères|hv", "subasta", "asta", "leilão", "аукцион|аук" }
N{ "mailbox", "posta kutusu|posta kutusunun|posta kutusuna|posta kutusunda", "briefkasten", "boîte aux lettres", "buzón", "cassetta postale", "caixa de correio", "почта|почтовый ящик|почтового ящика|почтовом ящике|почтовому ящику|почтовым ящиком" }
P{ "pick", "seçmek|almak", "aufheben|wählen", "ramasser|choisir", "recoger|elegir", "raccogliere|scegliere", "pegar|escolher", "подобрать|выбрать" }
P{ "take", "almak|al", "nehmen|genommen|nimm", "prendre|pris|prise", "tomar|coger|llevo", "prendere|preso", "pegar|tomar", "взять|взял|взяла|брать" }
P{ "carry", "taşımak", "tragen|trägt", "porter", "llevar|cargar", "portare", "carregar|levar", "нести" }
P{ "continue", "devam|sürdürmek", "weitermachen|fortsetzen", "continuer", "continuar|seguir", "continuare", "continuar", "продолжить|продолжать" }
P{ "offer", "teklif", "anbieten|angebot", "offrir|offre", "ofrecer|oferta", "offrire|offerta", "oferecer|oferta", "предложить|предложение" }
P{ "break", "kırmak|mola", "brechen|kaputtmachen|pause", "casser|pause", "romper|descanso", "rompere|pausa", "quebrar|pausa", "сломать|перерыв" }
P{ "lead", "lider|yönetmek", "führen|anführen|leiter", "mener|chef", "liderar|guiar|líder", "guidare|capo", "liderar|guiar|líder", "вести|лидер" }
P{ "interrupt", "kes|engelle", "unterbrechen|kicken", "interrompre|couper", "cortar|interrumpir", "interrompere", "interromper|cortar", "сбить|прервать|кик" }
P{ "stack", "toplanın|yığın", "stapeln|zusammenstehen", "empiler|pack", "juntarse|apilar|montón", "ammassare|pila", "juntar|pilha", "стакаться|стак" }
P{ "spread", "dağılın|yayıl", "verteilen|auseinander", "disperser|écarter", "separarse|dispersar", "sparpagliare", "espalhar|separar", "разойтись|спред" }
P{ "probably", "muhtemelen", "wahrscheinlich", "probablement", "probablemente", "probabilmente", "provavelmente", "наверное|вероятно" }
P{ "almost", "neredeyse", "fast|beinahe", "presque", "casi", "quasi", "quase", "почти" }
P{ "each", "her", "jeder|jede|jedes", "chaque", "cada", "ogni|ciascuno", "cada", "каждый|каждая" }
P{ "before", "önce", "bevor|vorher|vor", "avant", "antes", "prima", "antes", "до|раньше|прежде" }
P{ "after", "sonra", "nachdem|nachher|danach", "après", "después|luego", "dopo", "depois|após", "после|потом" }
P{ "together", "birlikte|beraber", "zusammen|gemeinsam", "ensemble", "juntos|juntas", "insieme", "juntos", "вместе" }
N{ "translator", "çevirmen|tercüman", "übersetzer", "traducteur|traductrice", "traductor|traductora|traductores", "traduttore|traduttrice", "tradutor|tradutora", "переводчик|переводчика|переводчиком" }
N{ "addon", "eklenti|addon|eklentiler", "addon|mod|addons", "addon|mod|addons", "addon|accesorio|mod|addons", "addon|mod|addons", "addon|mod|addons", "аддон|аддона|аддоны|мод" }
P{ "disconnect", "bağlantı kesildi|düştü|dc", "trennen|getrennt", "déconnecter|déconnecté", "desconectar|desconectado|desconexión", "disconnettere|disconnesso", "desconectar|desconectado", "отключить|отключиться|вылетел|дисконнект" }
N{ "bug", "hata|bug", "bug|fehler", "bug|bogue", "bug|error|fallo|bugs", "bug", "bug", "баг|баги|глюк" }
N{ "realm", "diyar|realm|sunucu", "realm|königreich", "royaume", "reino", "reame", "reino", "реалм|мир|королевство" }
P{ "stuck", "takıldı|dondu", "festgesteckt|hängt|blockiert", "bloqué|coincé", "atascado|pillado|bloqueado|trabado", "bloccato", "preso|travado", "застрял|зависло|завис" }
N{ "room", "oda|yer", "zimmer|raum", "chambre|salle", "habitación|sala|cuarto", "stanza|camera", "quarto|sala", "комната|комнате" }
N{ "door", "kapı", "tür", "porte", "puerta", "porta", "porta", "дверь|двери" }
P{ "tired", "yorgun", "müde", "fatigué|crevé", "cansado|cansada|agotado", "stanco|stanca", "cansado|cansada", "устал|устала|уставший" }
P{ "bored", "sıkıldım|sıkıcı", "gelangweilt|langweilig", "ennuyé|ennuyeux", "aburrido|aburrida", "annoiato", "entediado|chato", "скучно|скучный" }
P{ "cool", "havalı|süper|efsane", "cool|geil|super", "cool|génial|sympa", "genial|guay|chulo|mola", "figo|forte|cool", "legal|massa|maneiro", "круто|крутой|классно" }
P{ "awesome", "müthiş|harika", "hammer|großartig|mega", "incroyable|génial", "increíble|brutal|genial", "fantastico|incredibile", "incrível|show", "потрясающе|круто|огонь" }
P{ "rare", "nadir|ender", "selten", "rare", "raro|poco común", "raro", "raro", "редкий|редко" }
P{ "perfect", "mükemmel", "perfekt", "parfait|parfaite", "perfecto|perfecta", "perfetto", "perfeito", "идеально|отлично" }
P{ "learn", "öğrenmek|öğreniyorum", "lernen|lerne", "apprendre|apprends", "aprender|aprendo|aprendiendo", "imparare|imparo", "aprender|aprendo", "учить|учу|выучить|учиться" }
N{ "Stormwind|sw", "Stormwind|sw", "Sturmwind", "Hurlevent", "Ventormenta", "Roccavento", "Ventobravo", "Штормград|штормграде|штормграда" }
N{ "Ironforge", "Ironforge", "Eisenschmiede", "Forgefer", "Forjaz", "Forgiardente", "Altaforja", "Стальгорн|стальгорне|стальгорна|иф" }
N{ "Undercity|uc", "Undercity", "Unterstadt", "Fossoyeuse", "Entrañas", "Sepulcra", "Cidade Baixa", "Подгород|подгороде|подгорода" }
N{ "Thunder Bluff|tb", "Thunder Bluff|tb", "Donnerfels", "Pitons-du-Tonnerre", "Cima del Trueno", "Picco del Tuono", "Penhasco do Trovão", "Громовой Утес|громовом утесе" }
N{ "Orgrimmar|org", "Orgrimmar|org", "Orgrimmar", "Orgrimmar", "Orgrimmar", "Orgrimmar", "Orgrimmar", "Оргриммар|оргри|оргриммаре|оргриммара|орг" }
N{ "Darnassus", "Darnassus", "Darnassus", "Darnassus", "Darnassus", "Darnassus", "Darnassus", "Дарнас|дарнасе|дарнасс" }
N{ "Deadmines", "Ölüm Madenleri|dm", "Todesminen", "Mortemines", "Minas de la Muerte", "Miniere della Morte", "Minas Mortas", "Мертвые Копи|дм" }
N{ "Wailing Caverns", "İnleyen Mağaralar", "Höhlen des Wehklagens", "Cavernes des Lamentations", "Cuevas de los Lamentos", "Caverne dei Lamenti", "Caverna Ululante", "Пещеры Стенаний|пс" }
N{ "Shadowfang Keep|sfk", "Gölgediş Kalesi|sfk", "Burg Schattenfang|schattenfang|sfk", "Donjon d'Ombrecroc", "Castillo de Colmillo Oscuro", "Forte Zannascura", "Bastilha da Presa Negra", "Крепость Темного Клыка|ктк" }
N{ "Scarlet Monastery", "Kızıl Manastır|sm", "Scharlachrotes Kloster", "Monastère Écarlate", "Monasterio Escarlata", "Monastero Scarlatto", "Monastério Escarlate", "Монастырь Алого Ордена|алый монастырь" }
N{ "Blackrock Depths", "Karataş Derinlikleri|brd", "Schwarzfelstiefen", "Profondeurs de Rochenoire", "Profundidades de Roca Negra", "Sotterranei di Roccianera", "Abismo Rocha Negra", "Глубины Черной Горы|гчг" }
N{ "Dire Maul", "Korkunç Çekiç|dmw|dme|dmn", "Düsterbruch", "Hache-Tripes", "La Masacre", "Maglio Infausto", "Gládio Cruel", "Забытый Город|зг" }
N{ "Stranglethorn Vale|stv", "Boğazıdiken Vadisi|stv", "Schlingendorntal", "Vallée de Strangleronce", "Vega de Tuercespina", "Valle di Rovotorto", "Selva do Espinhaço", "Тернистая Долина|тернистой долине" }
N{ "The Barrens|barrens", "Çorak Topraklar|barrens", "Das Brachland", "Les Tarides", "Los Baldíos|baldios", "Savane", "Sertões", "Степи|степях" }
N{ "Ashenvale", "Külvadi", "Eschental", "Orneval", "Vallefresno", "Valtetra", "Vale Gris", "Ясеневый лес|ясеневом лесу" }
N{ "Westfall", "Westfall", "Westfall", "Marche de l'Ouest", "Páramos de Poniente", "Marche Occidentali", "Cerro Oeste", "Западный Край|западном крае" }
N{ "Duskwood", "Alacakaranlık Ormanı", "Dämmerwald", "Bois de la Pénombre", "Bosque del Ocaso", "Boscovespro", "Floresta do Crepúsculo", "Сумеречный лес|сумеречном лесу" }
N{ "Elwynn Forest|elwynn", "Elwynn Ormanı", "Wald von Elwynn", "Forêt d'Elwynn", "Bosque de Elwynn", "Foresta di Elwynn", "Floresta de Elwynn", "Элвиннский лес" }
P{ "what the fuck|wtf", "bu ne lan", "was soll der scheiß", "c'est quoi ce bordel", "qué carajo|que coño", "che cazzo", "que porra|q porra", "что за хрень|втф|че за хрень|что за фигня|что за херня" }
P{ "oh my god|omg|omfg", "aman tanrım|allahım", "oh mein gott", "oh mon dieu", "dios mío|madre mía", "oh mio dio", "meu deus|mds|meu deus do ceu", "боже мой|омг|о боже" }
P{ "as soon as possible|asap", "en kısa sürede", "so schnell wie möglich", "dès que possible", "lo antes posible|cuanto antes", "il prima possibile", "o mais rápido possível", "как можно скорее" }
P{ "what do you mean|wdym|wym", "ne demek istiyorsun", "was meinst du", "qu'est-ce que tu veux dire|tu veux dire quoi", "qué quieres decir|a que te refieres", "cosa intendi", "como assim", "что ты имеешь в виду|в смысле|ты о чем" }
P{ "just kidding|jk|j/k", "sadece şaka yapıyorum", "nur spaß", "je rigole|je blague", "es broma|bromeo", "sto scherzando", "só brincando|tô brincando", "просто шучу|шучу" }
P{ "welcome back|wb", "tekrar hoşgeldin", "willkommen zurück", "bon retour", "bienvenido de vuelta", "bentornato", "bem-vindo de volta", "с возвращением" }
P{ "congratulations|congrats", "tebrikler|tebrik", "glückwunsch", "félicitations", "felicidades|enhorabuena", "complimenti", "parabéns", "поздравляю|гц|грац|поздравления" }
P{ "whisper me|pm me|dm me|wisp me|pst|whisp me", "bana fısılda|bana yaz|pm at", "flüster mich an|wisp mich", "chuchote-moi|mp moi|wisp moi", "susúrrame|manda susurro", "sussurrami", "me manda um sussurro|me manda pm|manda pm", "пиши в лс|пиши в пм|в лс|в пм|шепни мне" }
P{ "no worries", "endişelenme|sorun yok|rahat ol", "keine sorge|kein ding|kp", "t'inquiète pas|tkt|tkt pas", "no te preocupes|ntp", "non ti preoccupare", "não se preocupe|rlx|relaxa", "не переживай|не парься|все ок" }
P{ "what are you doing|wyd", "ne yapıyorsun|napıyorsun", "was machst du", "tu fais quoi", "qué estás haciendo|que haces|q haces", "cosa stai facendo", "o que você está fazendo", "что ты делаешь|чд|че делаешь" }
P{ "wait for the tank to pull|let the tank pull|wait for tank to pull|let tank pull", "tankın çekmesini bekleyin", "wartet bis der Tank pullt", "attendez que le tank engage", "esperad a que el tanque inicie el combate", "aspettate che il tank attacchi", "esperem o tanque puxar", "подождите пока танк начнёт бой" }
P{ "i'm coming|im coming|i am coming|coming now", "geliyorum", "ich komme", "j'arrive", "ya voy", "sto arrivando", "já estou indo", "я иду|уже иду" }
P{ "please wait|pls wait|plz wait", "lütfen bekle", "warte bitte", "attends s'il te plaît", "espera por favor", "aspetta per favore", "espere por favor", "подожди пожалуйста" }
P{ "i need mana|need mana", "manaya ihtiyacım var", "ich brauche Mana|brauche mana", "j'ai besoin de mana", "necesito maná", "mi serve mana", "preciso de mana", "мне нужна мана" }
P{ "i'm stuck|im stuck|i am stuck|i got stuck", "sıkıştım", "ich stecke fest", "je suis bloqué", "estoy atascado", "sono bloccato", "estou preso", "я застрял" }
P{ "i can't find the entrance|i cant find the entrance|cant find entrance|can't find the entrance", "girişi bulamıyorum", "ich finde den Eingang nicht", "je ne trouve pas l'entrée", "no encuentro la entrada", "non trovo l'ingresso", "não acho a entrada|não consigo encontrar a entrada", "не могу найти вход|я не могу найти вход" }
P{ "i'm ready when you are|ready when you are|i am ready when you are|im ready when u are", "sen hazırsan ben de hazırım", "ich bin bereit wenn du es bist", "quand tu veux je suis prêt", "cuando quieras estoy listo", "quando vuoi sono pronto", "quando quiser estou pronto", "я готов когда будешь готов" }
P{ "sorry i'm late|sorry i am late|sorry for being late|sry im late", "geciktiğim için özür dilerim", "sorry für die Verspätung", "désolé pour le retard", "perdón por llegar tarde", "scusate il ritardo", "desculpem o atraso", "извините за опоздание" }

-- WoW-Translator
P{ "protection|prot", "Koruma", "Schutz", "Protection", "Protección", "Protezione", "Proteção", "Защита" }
P{ "retribution|ret", "Ceza", "Vergeltung", "Vindicte", "Reprensión", "Castigo", "Retribuição", "Воздаяние" }
P{ "retribution|retry", "Ceza", "Vergeltung", "Vindicte", "Reprensión", "Castigo", "Retribuição", "Воздаяние" }
P{ "beast mastery|hunt bm", "Canavar Terbiyesi", "Tierherrschaft", "Maîtrise des bêtes", "Bestias", "Affinità Animale", "Domínio das Feras", "Повелитель зверей" }
P{ "beast mastery|bm hunt", "Canavar Terbiyesi", "Tierherrschaft", "Maîtrise des bêtes", "Bestias", "Affinità Animale", "Domínio das Feras", "Повелитель зверей" }
P{ "affliction|affli", "Istırap", "Gebrechen", "Affliction", "Aflicción", "Afflizione", "Suplício", "Колдовство" }
P{ "destruction|destro", "Yıkım", "Zerstörung", "Destruction", "Destrucción", "Distruzione", "Destruição", "Разрушение" }
P{ "restoration|resto", "Yenileme", "Wiederherstellung", "Restauration", "Restauración", "Rigenerazione", "Restauração", "Исцеление" }
P{ "enhancement|enh", "Güçlendirme", "Verstärkung", "Amélioration", "Mejora", "Potenziamento", "Aperfeiçoamento", "Совершенствование" }
P{ "assassination|assa", "Suikast", "Meucheln", "Assassinat", "Asesinato", "Assassinio", "Assassinato", "Ликвидация" }
P{ "assassination|assass", "Suikast", "Meucheln", "Assassinat", "Asesinato", "Assassinio", "Assassinato", "Ликвидация" }
P{ "global cooldown|gcd", "Küresel Bekleme Süresi", "Globaler Cooldown", "Temps de recharge global", "Reutilización Global", "Recupero globale", "Recarga Global", "ГКД" }
P{ "damage over time|dot", "Zamanla Hasar", "Schaden über Zeit", "Dégâts sur la durée", "Daño en el tiempo", "Danni nel tempo", "Dano por tempo", "ДоТ" }
P{ "heal over time|hot", "Zamanla İyileşme", "Heilung über Zeit", "Soin sur la durée", "Sana en el tiempo", "Cure nel tempo", "Cura por tempo", "ХоТ" }
N{ "debuff", "Zayıflatma", "Schwächungszauber", "Affaiblissement", "Disminución de poder", "Depotenziamento", "Penalidade", "Дебафф" }
P{ "crowd control|cc", "Kalabalık Kontrolü", "Crowd Control", "Contrôle de foule", "Control de masas", "Controllo folla", "Controle de multidão", "СС" }
P{ "enrage", "Öfkelenme", "Wutanfall", "Enrager", "Enfurecer", "Furia", "Enfurecer", "Энрейдж|Берса" }
P{ "heal per second|hps", "Saniye Başına İyileşme", "Heilung pro Sekunde", "Soin par seconde", "Sanación por segundo", "Cure al secondo", "Cura por segundo", "ХПС" }
P{ "bloodlust|lust|Heroism", "Kan Arzusu", "Kampfrausch", "Héroïsme", "Ansia de sangre", "Brama di Sangue", "Sede de Sangue", "Героизм|Гера" }
P{ "battle resurrection|brez", "Savaşta diriltme", "Kampfwiederbelebung", "Résurrection en combat", "Resurrección en combate", "Resurrezione in combattimento", "Ressurreição em combate", "Боевое воскрешение" }
P{ "potion before pull|prepot", "Pull öncesi iksir", "Trank vor dem Pull", "Potion avant le pull", "Poción antes del pull", "Pozione prima del pull", "Poção antes do pull", "Препот" }
P{ "wall-to-wall pull|w2w", "Hepsini çek", "Alles pullen", "Pull massif", "Tirar todo de golpe", "Pull totale", "Pull gigante", "Тянем всё" }
N{ "gank", "Pusu", "Hinterhalt", "Gank", "Emboscada", "Imboscata", "Emboscada", "Ганк" }
N{ "soulstone", "Ruh taşı", "Seelenstein", "Pierre d'âme", "Piedra de alma", "Pietra dell'anima", "Pedra da alma", "Камень души" }
P{ "heroism|bloodlust", "Kan Hırsı|Kahramanlık", "Kampfrausch|Heldentum", "Furie sanguinaire|Héroïsme", "Ansia de sangre|Heroísmo", "Brama di sangue|Eroismo", "Sede de Sangue|Heroísmo", "Жажда крови|Героизм" }
P{ "bloodlust|heroism", "Kan Hırsı|Kahramanlık", "Kampfrausch|Heldentum", "Furie sanguinaire|Héroïsme", "Ansia de sangre|Heroísmo", "Brama di sangue|Eroismo", "Sede de Sangue|Heroísmo", "Жажда крови|Героизм" }
P{ "innervate", "Canlandır", "Anregen", "Innervation", "Estimular", "Innervazione", "Ativar", "Озарение" }
P{ "rage quit|ragequit", "Öfkeyle çıkmak", "Rage-Quit", "Quitter de rage", "Abandonar furioso", "Abbandono per rabbia", "Sair com raiva", "Выход в гневе" }
P{ "rage quit|rq", "Öfkeyle çıkmak", "Rage-Quit", "Quitter de rage", "Abandonar furioso", "Abbandono per rabbia", "Sair com raiva", "Выход в гневе" }
P{ "honorable kills|hk", "Onurlu öldürme", "Ehrenhafte Siege", "Victoires honorables", "Golpes de honor", "Uccisioni onorevoli", "Mortes honrosas", "Почётные победы" }
P{ "honorable kills|hks", "Onurlu öldürme", "Ehrenhafte Siege", "Victoires honorables", "Golpes de honor", "Uccisioni onorevoli", "Mortes honrosas", "Почётные победы" }
P{ "want to trade|wtt", "Takas etmek istiyorum", "Tausche", "Échange", "Cambio", "Scambio", "Troco", "Обменяю" }
P{ "cash on delivery|cod", "Kapıda ödeme", "Nachnahme", "Contre remboursement", "Pago contra reembolso", "Pagamento alla consegna", "Pagamento na entrega", "Наложка" }
P{ "best in slot|bis", "En İyi Eşya", "Am besten für den Slot", "Le meilleur par emplacement", "Lo mejor por ranura", "Il meglio per slot", "Melhor por espaço", "Бис" }
P{ "bind on use|bou", "Kullanınca bağlanır", "Beim Benutzen gebunden", "Lié quand utilisé", "Ligado al usarse", "Vincolato all'uso", "Vinculado ao usar", "Привязывается при использовании" }
N{ "tabard", "Tabard", "Wappenrock", "Tabard", "Tabardo", "Tabarro", "Tabardo", "Накидка" }
P{ "gray items|greys", "Gri eşyalar", "Graue Gegenstände", "Objets gris", "Objetos grises", "Oggetti grigi", "Itens cinzas", "Серые предметы" }
P{ "gray items|grays", "Gri eşyalar", "Graue Gegenstände", "Objets gris", "Objetos grises", "Oggetti grigi", "Itens cinzas", "Серые предметы" }
P{ "pre-bis|prebis", "Pre-BiS", "Vor-BiS", "Pré-BiS", "Mejor equipo previo", "Pre-BiS", "Pré-BiS", "Пре-БиС" }
N{ "critical strike|crit", "Kritik Vuruş", "Kritischer Trefferwert", "Critique", "Crítico", "Critico", "Crítico", "Крит" }
N{ "haste", "Acele", "Tempo", "Hâte", "Celeridad", "Celerità", "Aceleração", "Хаста|Скорость" }
N{ "avoidance", "Sakınma", "Vermeidung", "Évitement", "Evasión física", "Evitamento", "Evasão", "Избежание" }
N{ "expertise", "Uzmanlık", "Waffenkunde", "Expertise", "Pericia", "Perizia", "Aptidão", "Мастерство" }
N{ "dodge", "Kaçınma", "Ausweichen", "Esquive", "Esquiva", "Schivata", "Esquiva", "Uклонение" }
N{ "parry", "Savuşturma", "Parieren", "Parade", "Parada", "Parata", "Aparo", "Парирование" }
P{ "low mana|low mp", "Düşük Mana", "Wenig Mana", "Peu de mana", "Maná bajo", "Poco mana", "Pouco mana", "Мало маны" }
P{ "resurrection|ress", "Diriliş", "Wiederbelebung", "Résurrection", "Resurrección", "Risurrezione", "Ressurreição", "Рес" }
P{ "resurrection|rezz", "Diriliş", "Wiederbelebung", "Résurrection", "Resurrección", "Risurrezione", "Ressurreição", "Рес" }
P{ "release spirit|repop", "Ruhu Serbest Bırak", "Geist freilassen", "Libérer l'esprit", "Liberar espíritu", "Rilascia spirito", "Liberar espírito", "Респ|Освободить дух" }
P{ "out of combat|ooc", "Savaş dışı", "Außerhalb des Kampfes", "Hors combat", "Fuera de combate", "Fuori combattimento", "Fora de combate", "Вне боя" }
P{ "frames per second|fps", "Saniyedeki kare", "Bilder pro Sekunde", "Images par seconde", "Fotogramas por segundo", "Fotogrammi al secondo", "Quadros por segundo", "Кадры в секунду" }
P{ "looking for 1 more|lf1m", "1 Kişi Daha Aranıyor", "Suche 1 weiteren für", "Cherche 1 de plus pour", "Busco 1 más para", "Cerca último per", "Procuro mais 1 para", "Нужен +1 в" }
P{ "looking for 2 more|lf2m", "2 Kişi Daha Aranıyor", "Suche 2 weitere für", "Cherche 2 de plus pour", "Busco 2 más para", "Cerca 2 altri per", "Procuro mais 2 para", "Нужны +2 в" }
P{ "looking for 3 more|lf3m", "3 Kişi Daha Aranıyor", "Suche 3 weitere für", "Cherche 3 de plus pour", "Busco 3 más para", "Cerca 3 altri per", "Procuro más 3 para", "Нужны +3 в" }
N{ "item level|ilvl", "Eşya Seviyesi", "Gegenstandsstufe", "Niveau d'objet", "Nivel de objeto", "Livello oggetto", "Nível de Item", "Илвл" }
P{ "achievement|achiev", "Başarım", "Erfolg", "Haut fait", "Logro", "Impresa", "Conquista", "Ачив" }
P{ "achievement|achieve", "Başarım", "Erfolg", "Haut fait", "Logro", "Impresa", "Conquista", "Ачив" }
P{ "achievement|achv", "Başarım", "Erfolg", "Haut fait", "Logro", "Impresa", "Conquista", "Ачив" }
P{ "pick-up group|pug", "Rastgele grup", "Zufallsgruppe", "Groupe aléatoire", "Grupo de desconocidos", "Gruppo casuale", "Grupo aleatório", "Паг" }
P{ "level|lvs", "Seviye", "Stufe", "Niveau", "Nivel", "Livello", "Nível", "Лвл" }
P{ "level|lvls", "Seviye", "Stufe", "Niveau", "Nivel", "Livello", "Nível", "Лвл" }
N{ "dungeon|dg", "Zindan", "Dungeon", "Donjon", "Mazmorra", "Dungeon", "Masmorra", "Подземелье" }
N{ "off-tank|otank", "Yardımcı tank", "Offtank", "Tank secondaire", "Tanque secundario", "Off-tank", "Tanque secundário", "Второй танк" }
N{ "off-tank|offtank", "Yardımcı tank", "Offtank", "Tank secondaire", "Tanque secundario", "Off-tank", "Tanque secundário", "Второй танк" }
N{ "lockout", "Kilit", "Sperre", "Verrouillage", "Bloqueo de banda", "Blocco", "Bloqueio", "Блокировка" }
N{ "priority|prio", "Öncelik", "Priorität", "Priorité", "Prioridad", "Priorità", "Prioridade", "Приоритет" }
P{ "need before greed|nbg", "İhtiyaç açgözlülükten önce", "Bedarf vor Gier", "Besoin avant cupidité", "Necesidad antes que codicia", "Bisogno prima di cupidigia", "Necessidade antes de ganância", "Нужно перед жадностью" }
P{ "powerleveling|powerlevel", "Hızlı seviye atlatma", "Powerleveln", "Gros bill", "Subir de nivel rápido", "Power leveling", "Power leveling", "Прокачка" }
P{ "powerleveling", "Hızlı seviye atlatma", "Powerleveln", "Gros bill", "Subir de nivel rápido", "Power leveling", "Power leveling", "Прокачка" }
N{ "item level|ilevel", "Eşya Seviyesi", "Gegenstandsstufe", "Niveau d'objet", "Nivel de objeto", "Livello oggetto", "Nível de Item", "Илвл" }
P{ "battle resurrection|bres", "Savaşta diriltme", "Kampfwiederbelebung", "Résurrection en combat", "Resurrección en combate", "Resurrezione in combattimento", "Ressurreição em combate", "Боевое воскрешение" }
N{ "officer", "Subay", "Offizier", "Officier", "Oficial", "Ufficiale", "Oficial", "Офицер" }
N{ "recruiting|recruit", "Alım Yapılıyor", "Rekrutierung", "Recrutement", "Recluta", "Reclutamento", "Recrutando", "Набор" }
N{ "guild bank|gbank", "Lonca Bankası", "Gildenbank", "Banque de guilde", "Banco de hermandad", "Banca di gilda", "Banco da guilda", "ГБ" }
N{ "the deadmines|tdm", "Ölü Madenler", "Die Todesminen", "Les Mortemines", "Minas de la Muerte", "Miniere della Morte", "Minas da Morte", "Мертвые копи" }
P{ "nerf", "Güç Azaltma", "Nerf", "Nerf", "Reducción de poder", "Nerf", "Nerf", "Нерф" }
P{ "ninja looter|ninja", "Eşya Hırsızı", "Ninja-Looter", "Ninja looteur", "Ladrón de botín", "Predatore", "Ninja Looter", "Ниндзя-лутер" }
P{ "repair|repp", "Tamir Çıkma", "Reparieren", "Réparer", "Reparar", "Riparazione", "Reparar", "Ремонт" }
P{ "the drowned city|drowned city", "The Drowned City", "The Drowned City", "The Drowned City", "Ciudad Sumergida", "The Drowned City", "The Drowned City", "The Drowned City" }
P{ "shaper's terrace|shaper's", "Shaper's Terrace", "Shaper's Terrace", "Terrasse du Façonneur", "Terraza del Modelador", "Terrazza del Modellatore", "Terraço do Moldador", "Терраса Создателя" }
P{ "blacksmithing|bs", "Demircilik", "Schmiedekunst", "Forge", "Herrería", "Forgiatura", "Ferraria", "Кузнечное дело" }
N{ "skill-up|skillup", "Beceri artışı", "Fertigkeitsanstieg", "Gain de compétence", "Subida de habilidad", "Aumento di abilità", "Aumento de habilidade", "Повышение навыка" }
P{ "healer|healers", "Şifacılar", "Heiler", "Soigneur", "Sanador", "Guaritore", "Cura", "Хил" }
P{ "melee dps|mdps", "Yakın dövüş DPS", "Nahkampf-DPS", "DPS mêlée", "DPS cuerpo a cuerpo", "DPS corpo a corpo", "DPS corpo a corpo", "Мили ДД" }
P{ "ranged dps|rdps", "Menzilli DPS", "Fernkampf-DPS", "DPS distance", "DPS a distancia", "DPS a distanza", "DPS à distância", "Рейндж ДД" }
P{ "you're welcome|uw", "Rica ederim", "Gern geschehen", "De rien", "De nada", "Prego", "De nada", "Пожалуйста" }
P{ "faction vs faction|fvf", "Grup Karşı Karşıya", "Fraktion gegen Fraktion", "Faction contre Faction", "Facción contra Facción", "Fazione contro Fazione", "Facção contra Facção", "Фракция против фракции" }
N{ "non-player character|npc", "NPC", "Nicht-Spieler-Charakter", "Personnage non-joueur", "Personaje No Jugador", "Personaggio no-giocatore", "Personagem Não Jogável", "НИП" }
N{ "transmog|mog", "Görünüm Değiştirme", "Transmog", "Transmogrification", "Transfiguración", "Trasmogrificazione", "Transmog", "Трансмог" }
P{ "good duel|gd", "İyi düello", "Gutes Duell", "Bon duel", "Buen duelo", "Bel duello", "Bom duelo", "Хорошая дуэль" }
P{ "by the way|btw", "Bu Arada", "Übrigens", "Au fait", "Por cierto", "A proposito", "Aliás", "Кстати" }
P{ "nice try|nt", "İyi Deneme", "Guter Versuch", "Bien tenté", "Buen intento", "Bel tentativo", "Boa tentativa", "Хорошая попытка" }
P{ "gratz", "Tebrikler", "Glückwunsch", "Félicitations", "Felicidades", "Congratulazioni", "Parabéns", "Поздравляю" }
P{ "random number generator|rng", "Şans Faktörü", "Zufallsgenerator", "Générateur aléatoire", "Suerte aleatoria", "Generatore casuale", "Gerador aleatório", "ГСЧ" }
P{ "indeed|idd", "Kesinlikle", "in der tat", "En effet", "Cierto", "Infatti", "De fato", "Действительно" }
P{ "i don't care|idc", "Umrumda Değil", "Ist mir egal", "Je m'en fiche", "Me da igual", "Non mi importa", "Não me importo", "Мне всё равно" }
P{ "i don't mind|idm", "Benim İçin Sorun Değil", "Macht mir nichts aus", "Ça ne me dérange pas", "No me importa", "Non mi dispiace", "Não me importo", "Я не против" }
P{ "for the win|ftw", "Zafer İçin", "für den sieg", "Pour la victoire", "¡A por la victoria!", "Per la vittoria", "Pela vitória", "К победе" }
P{ "at the moment|atm", "Şu Anda", "im moment|momentan", "En ce moment", "Ahora mismo", "Al momento", "No momento", "В данный момент" }
P{ "no worries|nw", "Sorun Yok", "Kein Problem", "Pas de souci", "No te preocupes", "Nessun problema", "Sem problema", "Не переживай" }
P{ "amazing|pog", "Harika", "Wahnsinn", "Génial", "Increíble", "Incredibile", "Incrível", "Пог" }
P{ "suspicious|sus", "Şüpheli", "Verdächtig", "Suspect", "Sospechoso", "Sospetto", "Suspeito", "Стрёмно" }
P{ "sorry|soz", "Pardon", "Sorry", "Désolé", "Perdón", "Scusa", "Desculpa", "Сори" }
P{ "not gonna lie|ngl", "Açıkçası", "Ehrlich gesagt", "Sans mentir", "Sinceramente", "Sinceramente", "Sem mentira", "Честно говоря" }
P{ "shaking my head|smh", "Hayal kırıklığı", "ich schüttle den kopf", "Consterné", "Qué decepción", "Che delusione", "Que decepção", "Фейспалм" }
P{ "salute|o7", "Selam", "Salut", "Salut militaire", "Saludo militar", "Saluto militare", "Continência", "Отдаю честь" }
P{ "move on|go next", "Sıradaki", "Weiter", "On passe au suivant", "A por el siguiente", "Avanti il prossimo", "Bora próximo", "Некст" }
P{ "go outside|touch grass", "Biraz dışarı çık", "Geh mal raus", "Va prendre l'air", "Sal a tomar el aire", "Esci un po'", "Vai tomar um ar", "Выйди на улицу" }
N{ "newbie", "Acemi", "Neuling", "Débutant", "Novato", "Principiante", "Novato", "Новичок" }
P{ "to be fair|tbf", "Açıkçası", "Fairerweise", "Pour être honnête", "La verdad", "A dire il vero", "Pra ser justo", "Если честно" }
P{ "in my opinion|imo", "Bence", "Meiner Meinung nach", "À mon avis", "En mi opinión", "Secondo me", "Na minha opinião", "По-моему" }
P{ "already|alr", "Zaten", "Schon", "Déjà", "Ya", "Già", "Já", "Уже" }
P{ "right now|rn", "Şu an", "Gerade", "Là maintenant", "Ahora mismo", "Adesso", "Agora", "Прямо сейчас" }
P{ "mate|m8", "Kanka", "Kumpel", "Pote", "Colega", "Amico", "Parceiro", "Дружище" }
N{ "transmog|xmog", "Transmog", "Transmogrifikation", "Transmogrification", "Transfiguración", "Trasmogrificazione", "Transmogrificação", "Трансмогрификация" }
N{ "transmog", "Transmog", "Transmogrifikation", "Transmogrification", "Transfiguración", "Trasmogrificazione", "Transmogrificação", "Трансмогрификация" }
P{ "thanks a lot|tyty", "Çok teşekkürler", "Vielen Dank", "Merci beaucoup", "Muchas gracias", "Grazie mille", "Muito obrigado", "Большое спасибо" }
P{ "good job|gjgj", "İyi iş", "Gute Arbeit", "Bien joué", "Buen trabajo", "Bel lavoro", "Bom trabalho", "Молодцы" }
P{ "nice try|ntnt", "İyi deneme", "Netter Versuch", "Bien essayé", "Buen intento", "Bel tentativo", "Boa tentativa", "Хорошая попытка" }
P{ "see you later|l8r", "Sonra görüşürüz", "Bis später", "À plus tard", "Hasta luego", "A più tardi", "Até mais tarde", "Увидимся позже" }
P{ "be back later|bbl", "Sonra döneceğim", "Bin später zurück", "Je reviens plus tard", "Vuelvo más tarde", "Torno dopo", "Volto mais tarde", "Вернусь позже" }
P{ "be back later|bbs", "Sonra döneceğim", "Bin später zurück", "Je reviens plus tard", "Vuelvo más tarde", "Torno dopo", "Volto mais tarde", "Вернусь позже" }
P{ "before|b4", "Önce", "Vorher", "Avant", "Antes", "Prima", "Antes", "Раньше" }
P{ "today|2day", "Bugün", "Heute", "Aujourd'hui", "Hoy", "Oggi", "Hoje", "Сегодня" }
P{ "tonight|tonite", "Bu gece", "Heute Abend", "Ce soir", "Esta noche", "Stasera", "Hoje à noite", "Сегодня вечером" }
P{ "tonight|2nite", "Bu gece", "Heute Abend", "Ce soir", "Esta noche", "Stasera", "Hoje à noite", "Сегодня вечером" }
P{ "tomorrow|tmr", "Yarın", "Morgen", "Demain", "Mañana", "Domani", "Amanhã", "Завтра" }
P{ "tomorrow|tmw", "Yarın", "Morgen", "Demain", "Mañana", "Domani", "Amanhã", "Завтра" }
P{ "tomorrow|2moro", "Yarın", "Morgen", "Demain", "Mañana", "Domani", "Amanhã", "Завтра" }
P{ "good night|gnite", "İyi geceler", "Gute Nacht", "Bonne nuit", "Buenas noches", "Buonanotte", "Boa noite", "Спокойной ночи" }
P{ "good morning|gmorning", "Günaydın", "Guten Morgen", "Bonjour", "Buenos días", "Buongiorno", "Bom dia", "Доброе утро" }
P{ "alright|aight", "Tamam", "Alles klar", "D'accord", "Vale", "Va bene", "Beleza", "Ладно" }
P{ "alright|aite", "Tamam", "Alles klar", "D'accord", "Vale", "Va bene", "Beleza", "Ладно" }
P{ "laughing my ass off|lmfao", "Gülmekten ölüyorum", "Ich lach mich tot", "Mort de rire", "Muerto de risa", "Morto dal ridere", "Morrendo de rir", "Умираю со смеху" }
P{ "disgusting|eww", "İğrenç", "Igitt", "Beurk", "Qué asco", "Che schifo", "Que nojo", "Фу" }
P{ "ouch|oof", "Of", "Autsch", "Aïe", "Ay", "Ahi", "Ai", "Ох" }
P{ "to be honest|tbh", "Dürüst olmak gerekirse", "Ehrlich gesagt", "Honnêtement", "Sinceramente", "Onestamente", "Sinceramente", "Честно говоря" }
P{ "i know, right|ikr", "Bilirim, değil mi", "Ich weiß, oder", "Je sais, non", "Ya te digo", "Lo so, vero", "Pois é", "Вот именно" }
P{ "in my humble opinion|imho", "Bence", "Meiner bescheidenen Meinung nach", "À mon humble avis", "En mi humilde opinión", "A mio modesto parere", "Na minha humilde opinião", "По моему скромному мнению" }
P{ "get the f*** out|gtfo", "Defol", "Verpiss dich", "Dégage", "Lárgate", "Sparisci", "Sai daqui", "Пошёл вон" }
P{ "shut the f*** up|stfu", "Kapa çeneni", "Halt die Klappe", "Ferme-la", "Cállate", "Stai zitto", "Cala a boca", "Заткнись" }
P{ "what the f***|wth", "Ne oluyor", "Was zum Teufel", "C'est quoi ce bordel", "¿Qué demonios?", "Che diavolo", "Que diabos", "Какого чёрта" }
P{ "great|gr8", "Harika", "Großartig", "Génial", "Genial", "Ottimo", "Ótimo", "Отлично" }
P{ "gold seller", "Altın satıcısı", "Goldverkäufer", "Vendeur d'or", "Vendedor de oro", "Venditore di oro", "Vendedor de ouro", "Продавец золота" }
P{ "gold seller|goldseller", "Altın satıcısı", "Goldverkäufer", "Vendeur d'or", "Vendedor de oro", "Venditore di oro", "Vendedor de ouro", "Продавец золота" }
P{ "gold seller|gold-seller", "Altın satıcısı", "Goldverkäufer", "Vendeur d'or", "Vendedor de oro", "Venditore di oro", "Vendedor de ouro", "Продавец золота" }
N{ "cheater", "Hileci", "Betrüger", "Tricheur", "Tramposo", "Imbroglione", "Trapaceiro", "Читер" }
N{ "cheater|hacker", "Hileci", "Betrüger", "Tricheur", "Tramposo", "Imbroglione", "Trapaceiro", "Читер" }

-- Forever Chat Translate: sentence patterns
T{ "i'll be back in %s min|i'll be back in %s minutes|ill be back in %s min|i will be back in %s mins|brb %s min|brb %s mins|back in %s min", "%s dakika sonra döneceğim", "bin in %s Min zurück", "je reviens dans %s min", "vuelvo en %s min", "torno tra %s min", "volto em %s min", "вернусь через %s мин|вернусь через %s минут|вернусь через %s минуты" }
T{ "i'll be there in %s min|ill be there in %s min|i'll be there in %s minutes|omw %s min|there in %s mins", "%s dakika içinde oradayım|%s dk sonra oradayım", "bin in %s Min da|bin in %s minuten da", "j'arrive dans %s min|j'arrive dans %s minutes", "llego en %s min|llego en %s minutos|estoy allí en %s minutos", "arrivo tra %s min|arrivo tra %s minuti", "chego em %s min|chego em %s minutos", "буду через %s мин|буду через %s минут|буду через %s минуты|буду через %s минуту|я буду через %s минут|через %s мин буду" }
T{ "ill be there in %s min|i'll be there in %s minutes|omw %s min|there in %s mins", "%s dk sonra oradayım", "bin in %s minuten da", "j'arrive dans %s minutes", "llego en %s minutos|estoy allí en %s minutos", "arrivo tra %s minuti", "chego em %s minutos", "буду через %s минут|буду через %s минуты|буду через %s минуту|я буду через %s минут|через %s мин буду" }
T{ "%s when you're ready", "hazır olduğunda %s", "%s wenn du bereit bist", "%s quand tu es prêt", "%s cuando estés listo", "%s quando sei pronto", "%s quando estiver pronto", "%s когда будешь готов" }
T{ "do you still need a %s|still need a %s|still need %s|do you still need %s|you still need a %s", "hâlâ %s ihtiyacın var mı", "brauchst du noch einen %s|braucht ihr noch einen %s|braucht ihr noch %s", "tu as encore besoin d'un %s", "todavía necesitas un %s", "ti serve ancora un %s", "ainda precisa de um %s", "вам ещё нужен %s|ещё нужен %s" }
T{ "can i join as a %s|can i join as %s|can i come as a %s|can i come as %s|can i go as %s", "%s olarak katılabilir miyim", "kann ich als %s mitkommen", "je peux venir en tant que %s", "puedo unirme como %s", "posso unirmi come %s", "posso entrar como %s", "можно к вам %s" }
T{ "do you need one more %s|do you need another %s|need another %s|do you need 1 more %s", "bir %s daha ihtiyacın var mı", "brauchst du noch einen weiteren %s", "il te faut encore un %s", "necesitas un %s más", "ti serve un altro %s", "precisa de mais um %s", "вам нужен ещё один %s" }
T{ "are you still looking for a %s|still looking for a %s|still looking for %s|still lf %s|you still looking for a %s", "hâlâ %s arıyor musun", "suchst du noch einen %s", "tu cherches encore un %s", "sigues buscando un %s", "cerchi ancora un %s", "ainda está procurando um %s", "вы ещё ищете %s" }
T{ "congrats on level %s|grats on level %s|grats on lvl %s|gz on %s|congrats on %s|gratz on %s", "%s seviye için tebrikler", "Glückwunsch zu Stufe %s|gz zu level %s", "bravo pour le niveau %s", "felicidades por llegar al nivel %s|felicidades por el nivel %s|felicidades por el %s", "complimenti per il livello %s", "parabéns pelo nível %s", "поздравляю с уровнем %s" }
T{ "i just hit level %s|just hit %s|just hit level %s|ding %s|i just hit %s|just hit lvl %s", "az önce %s seviye oldum", "ich habe gerade Stufe %s erreicht", "je viens de passer niveau %s", "acabo de subir al nivel %s|acabo de subir al %s|acabo de llegar al nivel %s", "ho appena raggiunto il livello %s", "acabei de chegar ao nível %s", "я только что достиг уровня %s" }
T{ "selling %s slot bags|wts %s slot bags|i sell %s slot bags|i'm selling %s slot bags", "%s gözlü çantalar satıyorum", "verkaufe Taschen mit %s Plätzen", "je vends des sacs de %s places", "vendo bolsas de %s huecos|vendo bolsas de %s espacios|vendo bolsas de %s casillas", "vendo borse da %s slot", "vendo bolsas de %s espaços", "продаю сумки на %s ячеек" }
T{ "buying %s slot bags|wtb %s slot bags|i'm buying %s slot bags", "%s gözlü çantalar alıyorum", "kaufe Taschen mit %s Plätzen", "j'achète des sacs de %s places", "compro bolsas de %s huecos|compro bolsas de %s espacios|compro bolsas de %s casillas", "compro borse da %s slot", "compro bolsas de %s espaços", "покупаю сумки на %s ячеек" }
T{ "give me %s min|give me %s minutes|give me %s mins|gimme %s mins|gimme %s min", "bana %s dakika ver", "gib mir %s Min|gib mir %s minuten", "donne-moi %s min", "dame %s min", "dammi %s min", "me dá %s min", "дай мне %s мин|дай мне %s минут|дайте мне %s минут" }
T{ "we need %s more people|need %s more people|we need %s more players|need %s more players", "%s kişiye daha ihtiyacımız var", "uns fehlen noch %s Leute", "il nous manque %s personnes", "nos faltan %s personas", "ci mancano altre %s persone", "precisamos de mais %s pessoas|preciso de mais %s pessoas", "нам нужно ещё %s человек|нужно еще %s человек|нужно ещё %s человека" }
T{ "i need %s more minutes|i need %s more mins|i need %s more min|need %s more minutes", "%s dakika daha lazım", "ich brauche noch %s Minuten", "il me faut encore %s min|j'ai besoin de %s minutes de plus", "necesito %s min más", "mi servono altri %s min", "preciso de mais %s min|preciso de mais %s minutos", "мне нужно ещё %s мин" }
T{ "the raid starts at %s server time|raid starts at %s server time|raid at %s server time|raid at %s st|raid starts at %s st", "baskın sunucu saatiyle %s itibarıyla başlıyor", "der Raid beginnt um %s Uhr Serverzeit|raid um %s uhr serverzeit", "le raid commence à %s heure du serveur", "la banda empieza a las %s hora del servidor", "il raid inizia alle %s ora del server", "a raide começa às %s no horário do servidor", "рейд начнётся в %s по серверному времени|рейд в %s по серверу|рейд в %s по серверному времени" }
T{ "my ping is %s ms|i have %s ms ping|i have %s ms latency", "pingim %s ms", "mein Ping beträgt %s ms", "j'ai %s ms de latence", "tengo %s ms de latencia", "ho %s ms di latenza", "meu ping é de %s ms", "у меня пинг %s мс" }
