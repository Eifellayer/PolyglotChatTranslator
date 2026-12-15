# TranslateForever 1.7.1: yapılanlar ve CurseForge'a konacaklar

Bu belge, CurseForge sayfasını güncelleyecek kişi ya da ajan içindir. Ne değişti, sayfaya ne konacak ve ne **yapılmayacak**, hepsi burada. Sayfanın tam metni [curseforge.md](curseforge.md) dosyasındadır.

| | |
|---|---|
| Proje | TranslateForever, CurseForge numarası **1844802** |
| Sayfa | https://www.curseforge.com/wow/addons/translateforever |
| Sürüm | **1.7.1**, 15 Aralık 2026 |
| GitHub sürümü | https://github.com/aktalaybilisim/TranslateForever/releases/tag/v1.7.1 |
| Commit'ler | `8d4c982` görev metni, `aae0584` kanal seçici, `a0588fe` sürüm |
| Oyun sürümleri | Forever 1.60.1, Classic Era 1.15.9, Retail 12.1.7 |

## 1. Önce bunu oku: dosya zaten yüklendi

- `TranslateForever-v1.7.1.zip`, GitHub sürümü yayınlanınca `CurseForge` iş akışı tarafından 15 Aralık 2026'da **yüklendi** (iş akışı "Success!" yazdı). Listede henüz görünmüyorsa CurseForge incelemesini bekliyordur.
- **Dosyayı elle yeniden yükleme, iş akışını yeniden çalıştırma.** Aynı sürüm iki kez görünür.
- **Görev paketlerine (TranslateQuest Forever TR, DA, SV, HR, PL, RO) dokunma.** İçerikleri değişmedi, yalnızca sürüm satırları 1.7.1 oldu; bilerek yüklenmediler. CurseForge bu paketler için yüklemelerin aralıklı yapılmasını istiyor.

## 2. Sayfada yapılacaklar

1. **Özet (Summary):** CurseForge'daki cümle eski, yalnızca Forever'ı anıyor. [curseforge.md](curseforge.md) içindeki `# Summary` satırıyla değiştir:

   > Translate World of Warcraft chat in both directions (Forever, Classic Era, Retail): 35 languages, Google Translate or your own AI service.

2. **Tanıtım yazısı (Description):** [curseforge.md](curseforge.md) içinde `# Description` başlığının **altındaki her şeyi** kopyala, düzenleyiciyi Markdown kipine al, eski metnin tamamının yerine yapıştır. Tek tek madde eklemeye çalışma: sayfa birkaç sürüm geride (bkz. bölüm 5).
3. **Dosyanın değişiklik notu (isteğe bağlı):** İş akışı nota ham commit iletilerini koydu. 1.7.1 dosyası düzenlenebiliyorsa notu bölüm 4'teki metinle değiştir.
4. **Kontrol:** Kaydettikten sonra sayfayı aç. "Typing in the desktop window" maddesi Features altında görünmeli, dört resim yüklenmeli, tablolar bozulmamış olmalı, Türkçe bölüm en sonda kalmalı.

Ad, kategori, lisans, logo, kaynak bağlantısı ve bağış ayarı değişmiyor.

## 3. 1.7.1'de ne yapıldı

### 3.1 Masaüstü penceresinde kanal seçici (yeni özellik)

**Sorun:** Masaüstü programının penceresinden yazan oyuncu, mesajın nereye gideceğini her seferinde elle yazmak zorundaydı: `/p ...`, `/cw Ad Soyad ...`. Yazmazsa mesaj, oyunun sohbet kutusunda o an seçili olan kanala gidiyordu.

**Çözüm:** Yazı kutusunun soluna, seçili kanalı gösteren bir düğme geldi. Tıklanınca menü açılır:

| Türkçe arayüz | İngilizce arayüz | Giden önek |
|---|---|---|
| Oyundaki kanal (varsayılan) | Game's channel | yok; oyunda seçili kanal |
| Say | Say | `/s` |
| Grup | Party | `/p` |
| Raid | Raid | `/raid` |
| Instance | Instance | `/i` |
| Lonca | Guild | `/g` |
| Genel | General | `/1` |
| Fısıltı… | Whisper… | `/w Ad` ya da `/cw Ad Soyad` |
| son beş alıcı | last five recipients | o kişiye fısıltı |

**Ayrıntılar:**

- **Fısıltı:** "Fısıltı…" seçilince kutu "Kime?" diye sorar. Adı yazıp Enter'a basmak yalnızca alıcıyı kaydeder, mesaj göndermez; sıradaki mesaj o kişiye gider.
- **İki kelimelik adlar:** WoW Forever'da adlar iki kelime olabilir. Böyle adlar `/cw`, tek kelimelikler `/w` ile gider. İkiden çok kelime yazılırsa program uyarır ve alıcı değişmez.
- **Hatırlama:** Seçim ve son beş alıcı hemen kaydedilir, program yeniden açılınca aynı kalır. Aynı ad listede bir kez durur, en yenisi başta.
- **Elle yazılan önek:** Mesajın başına `/1`, `/p` ya da `/w Ad` yazılırsa yalnızca o mesaj oraya gider; düğmedeki seçim değişmez. Elle yazılan fısıltı adı da son alıcılara eklenir.
- **Yalnızca panoya kopyalama:** Pencereden yazılanların oyuna gönderilmesi kapalıysa düğme sönük görünür ve kanal kullanılmaz.
- **Oyun içi yazma değişmedi:** Enter, Shift+Enter ve sohbet düğmeleri eskisi gibi çalışır.

Bu özellik **masaüstü programındadır**. Oyuncunun görmesi için eklentiyi değil, masaüstü programını (`TranslateForever-setup-1.7.1.exe`, GitHub) güncellemesi gerekir.

Değişen dosyalar: `app/main.pyw`, `app/i18n.py`, `README.md`, `docs/curseforge.md`, `tests/test_addon.py`.

### 3.2 Görev metinlerinde sayılar ve yer tutucular (düzeltme)

**Sorun 1:** Çevrimdışı görev paketlerinde bazı hedefler "Hyjal Dağı'nın eteklerinden `$1oa` Kirlenmemiş Toprak örneği topla" biçiminde görünüyordu. `$1oa`, oyunun "1. hedefin sayısı" yer tutucusudur. Her pakette 72-73 görevde geçer. Sayılar çeviri verisinde yoktur, yalnızca oyun bilir.

**Çözüm:** Eklenti sayıyı sırayla şuralardan alır:

1. Oyunun görev hedefi bilgisi (`C_QuestLog.GetQuestObjectives`).
2. Görev günlüğünde seçili görevin hedef satırları.
3. Görev henüz alınmadıysa penceredeki özgün hedef metni. Çeviride zaten yazılı olan sayılar ("Hazine Malası 3000" gibi) hedef sayısı sanılmaz.

Sayı hiçbirinde bulunamazsa yer tutucu silinir; ekranda `$` kalmaz.

**Sorun 2:** Karakterin adı, sınıfı ve ırkı (`$N`, `$C`, `$R`) tırnak işaretinin ya da Türkçe harfin yanındayken bazen doldurulmuyor, metinde `$N` kalıyordu. Nedeni, Türkçe Windows'ta bu işaretlerin baytlarının harf sayılmasıydı.

**Çözüm:** Yer tutucu, ardından ne gelirse gelsin doldurulur. `$B` de artık satır sonu olur.

Bu düzeltme **eklentidedir** ve altı görev paketinin hepsinde geçerlidir; paketleri güncellemek gerekmez.

Değişen dosyalar: `addon/TranslateForever/Quest.lua`, `tests/test_addon.py`.

### 3.3 Doğrulama

- 97 otomatik testin hepsi geçti; üçü bu sürümde eklendi (ikisi kanal seçici, biri görev metni).
- Kanal seçici, programın gerçek penceresinde menü seçilip mesaj yazılarak denendi: altı mesajın altısı doğru önekle çıktı. Bu denemede oyuna yazma adımı devre dışıydı; o adımın kodu 1.7.1'de değişmedi.
- Kurulum dosyası ve zip'ler GitHub'da bu deponun kodundan derlendi; parmak izleri (`SHA256SUMS.txt`) ve derleme kanıtı sürümdedir.

## 4. Değişiklik notu (yapıştırmaya hazır)

### English

**Pick the channel when typing in the desktop window** (desktop program)
- The button left of the text box picks where your translated message goes: the game's channel, Say, Party, Raid, Instance, Guild, General or **Whisper…**. There is no need to start every message with `/p` or `/cw First Last`.
- For a whisper you type the name once; two-word WoW Forever names work. Your choice and the last five recipients are remembered.
- A `/1`, `/p` or `/w Name` at the start of a message sends just that message there; your choice stays.

**Quest translation** (addon)
- Offline quest texts now show the objective's amount where they used to show `$1oa`. The amount comes from the game; if it is not known, the placeholder is left out.
- Your name, class and race are also filled in next to quotation marks and Turkish letters, where `$N` could stay on screen before.

**Updating:** update the addon for the quest fix, and the desktop program (GitHub) for the channel button. Quest packs are unchanged.

### Türkçe

**Masaüstü penceresinden yazarken kanal seçimi** (masaüstü programı)
- Yazı kutusunun solundaki düğme, çevrilen mesajın nereye gideceğini seçiyor: Oyundaki kanal, Say, Grup, Raid, Instance, Lonca, Genel ya da **Fısıltı…**. Her mesajın başına `/p` ya da `/cw Ad Soyad` yazmanız gerekmiyor.
- Fısıltıda alıcının adını bir kez yazıyorsunuz; WoW Forever'ın iki kelimelik adları da olur. Seçiminiz ve son beş alıcı hatırlanıyor.
- Mesajın başına `/1`, `/p` ya da `/w Ad` yazarsanız yalnızca o mesaj oraya gidiyor; seçim değişmiyor.

**Görev çevirisi** (eklenti)
- Çevrimdışı görev metinlerinde `$1oa` yazan yerlerde artık hedefin sayısı görünüyor. Sayı oyundan alınıyor; bulunamazsa yer tutucu hiç gösterilmiyor.
- Adınız, sınıfınız ve ırkınız tırnak işaretinin ya da Türkçe harfin yanında da doğru yazılıyor; önceden bazı yerlerde `$N` kalabiliyordu.

**Güncelleme:** görev düzeltmesi için eklentiyi, kanal düğmesi için masaüstü programını (GitHub) güncelleyin. Görev paketleri değişmedi.

## 5. Sayfanın geride kaldığı yerler

15 Aralık 2026'da canlı sayfa [curseforge.md](curseforge.md) ile karşılaştırıldı. Tam metin yapıştırılınca hepsi birden düzelir; liste, sonradan kontrol etmek içindir.

| Bölüm | Sayfada eksik ya da eski olan | Sürüm |
|---|---|---|
| Features | "Typing in the desktop window" maddesi yok | 1.7.1 |
| Quest translation | Hedef sayılarının oyundan alındığı yazmıyor | 1.7.1 |
| Türkçe | Kanal seçici paragrafı ve dillerin oyunda seçildiği yok | 1.7.1, 1.7.0 |
| Türkçe | "ş, ğ, ı doğru görünür" yanlış: oyunun yazı tipi korunur, bu harfler s, g, i yazılır | 1.7.1'de düzeltildi |
| Features | "35 languages" maddesinde dillerin oyunda seçildiği ve programın onlara uyduğu yok | 1.7.0 |
| Offline translation | "Languages are chosen in the game, the desktop program follows" maddesi yok; gri dillerin açıklaması yok | 1.7.0 |
| Commands | `/tf service` ve `/tf offline en tr` satırlarının açıklaması eski | 1.7.0 |
| Known limits | Savaş alanında ve boss savaşında oyunun sohbeti eklentilerden gizlediği yazmıyor | 1.6.10 |
| Offline translation | "Fewer service calls" (sözlük cümleleri ve çeviri belleği) maddesi yok | 1.6.7 |
| Summary | Yalnızca Forever'ı anıyor; Classic Era ve Retail yok | 1.6.0 |
