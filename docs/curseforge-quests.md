<!--
TranslateQuest Forever görev paketlerinin CurseForge projeleri. Her dilin kendi projesi ve kendi sayfası vardır:
  - Name, Logo, Summary: aşağıdaki tablodan (logoları docs/logo/make_pack_logos.py üretir). Özet tek satır ve yalnızca
                 İngilizcedir: CurseForge başka dil kabul etmiyor
  - Description: docs/curseforge-quests/<dil>.md. Elle düzenlenmez; kaynağı docs/curseforge-quests/src altındadır
                 (en.md altı sayfanın ortak İngilizce yarısı, <dil>.md o dilin yarısı), tools/build_quest_pages.py üretir.
                 CurseForge editöründe Markdown kipine yapıştırılır
  - Resimler:    media/gallery/quests/<dil> (tools/gallery/quest_cards.py üretir). Galeri başlığı kartın kendi dilindeki
                 başlığı, açıklaması İngilizcesidir; sayfadaki resimler GitHub'daki main dalından gelir
  - Category:    Chat & Communication (ek olarak: Quests & Leveling)
  - License:     MIT
  - Source:      https://github.com/aktalaybilisim/TranslateForever
  - Relations:   TranslateForever (1844802) -> Required Dependency
Proje numarası addon/TranslateForever_Quests_<dil>/TranslateForever_Quests_<dil>.toc içinde "## X-Curse-Project-ID"
satırındadır (tools/build_quest_packs.py bu satırı korur); GitHub iş akışı paketi oraya kendisi yükler.
CurseForge'un önizlemesi tek satır sonlarını da satır sonu sayar; her paragraf tek satırdır.
Metin veya sayı değişince: python tools/build_quest_pages.py --preview (önizleme .release/quest-pages-preview.html)
-->

# TranslateQuest Forever on CurseForge

| Name | Project | Page | Description | Logo | Summary |
|---|---|---|---|---|---|
| TranslateQuest Forever TR | 1852580 | [translatequest-forever-tr](https://www.curseforge.com/wow/addons/translatequest-forever-tr) | [tr.md](curseforge-quests/tr.md) | docs/logo/quests/translatequest-forever-tr.png | 6,886 WoW Forever quests in Turkish, right in the quest window and offline. Quest pack for TranslateForever. |
| TranslateQuest Forever DA | 1852584 | [translatequest-forever-da](https://www.curseforge.com/wow/addons/translatequest-forever-da) | [da.md](curseforge-quests/da.md) | docs/logo/quests/translatequest-forever-da.png | 6,855 WoW Forever quests in Danish, right in the quest window and offline. Quest pack for TranslateForever. |
| TranslateQuest Forever SV | 1852591 | [translatequest-forever-sv](https://www.curseforge.com/wow/addons/translatequest-forever-sv) | [sv.md](curseforge-quests/sv.md) | docs/logo/quests/translatequest-forever-sv.png | 6,855 WoW Forever quests in Swedish, right in the quest window and offline. Quest pack for TranslateForever. |
| TranslateQuest Forever HR | 1852593 | [translatequest-forever-hr](https://www.curseforge.com/wow/addons/translatequest-forever-hr) | [hr.md](curseforge-quests/hr.md) | docs/logo/quests/translatequest-forever-hr.png | 6,855 WoW Forever quests in Croatian, right in the quest window and offline. Quest pack for TranslateForever. |
| TranslateQuest Forever PL | 1852599 | [translatequest-forever-pl](https://www.curseforge.com/wow/addons/translatequest-forever-pl) | [pl.md](curseforge-quests/pl.md) | docs/logo/quests/translatequest-forever-pl.png | 6,845 WoW Forever quests in Polish, right in the quest window and offline. Quest pack for TranslateForever. |
| TranslateQuest Forever RO | 1852601 | [translatequest-forever-ro](https://www.curseforge.com/wow/addons/translatequest-forever-ro) | [ro.md](curseforge-quests/ro.md) | docs/logo/quests/translatequest-forever-ro.png | 6,853 WoW Forever quests in Romanian, right in the quest window and offline. Quest pack for TranslateForever. |
