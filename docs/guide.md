<p align="center"><img src="logo/projektlogo.png" width="220" alt="Polyglot Chat Translator logo"></p>

# Guide

[Deutsche Fassung](anleitung.md) · [Back to the overview (German)](../README.md)

This guide is for version 1.0.58 and later. The pictures show the real windows with example messages. Fonts and sizes can look slightly different on your screen.

- [1. Start with the addon alone](#1-start-with-the-addon-alone)
- [2. What the dictionary can and cannot do](#2-what-the-dictionary-can-and-cannot-do)
- [3. Everything, with the Windows program](#3-everything-with-the-windows-program)
- [4. Writing messages](#4-writing-messages)
- [5. The menu in the game](#5-the-menu-in-the-game)
- [6. The Windows program](#6-the-windows-program)
- [7. All commands](#7-all-commands)
- [8. If something does not work](#8-if-something-does-not-work)

## 1. Start with the addon alone

1. Install the addon with the CurseForge app, or unpack the folder `PolyglotChatTranslator` from the [release](https://github.com/Eifellayer/PolyglotChatTranslator/releases/latest) into `Interface/AddOns`.
2. Restart WoW completely. After an update from 1.0.57 or older, `/reload` is not enough because the addon has new files.
3. The first time, the setup opens. In three steps it asks for your language, the language you write in, and who translates.
4. Done. Messages in other languages are now translated by themselves.

![Setup, step 1: Which is your language?](screenshots/menue-einrichtung-en.png)

You can skip the setup, then the language of your game client counts. Start it again with `/pct setup` or on the page "Help". To change only a language, type `/pct` and use the first page.

![Start page of the menu: languages, who translates, messages from others](screenshots/menue-start-en.png)

Translations appear in a small window of their own. It hides after 20 seconds without a new translation and comes back with the next one. With "Show the extra window only under the mouse" (page "Messages from others") it stays away until you move the mouse to its place. You can move it, resize it and scroll back with the mouse wheel. To read translations between the chat lines instead, switch off "Show translations in an extra window" on the page "Messages from others".

## 2. What the dictionary can and cannot do

Without the Windows program, a dictionary inside the addon does the translating. It needs no internet and answers at once.

**Languages:** English, German, French, Spanish, Italian, Portuguese, Russian and Turkish.

**Usually works:** group search, trade, dungeons, professions, guilds, greetings and common abbreviations.

**Often does not work:** free conversation and whole sentences with their own grammar. If the dictionary knows only part of a line, it shows the known words instead of a sentence, for example "mdr = lol, mort = dead". If it knows too little, the line stays as it is. Sometimes it is wrong.

This is how version 1.0.58 did on our test sentences. Only sentences that were not used while improving the dictionary are counted:

| | whole sentence right | only some words, or nothing | wrong |
| --- | --- | --- | --- |
| Trade and group search (38 sentences) | 33 | 0 | 5 |
| Free conversation (32 sentences) | 13 | 17 | 2 |

The sentences are made up. Real chat can go better or worse.

Look up a word with `/pct dict <word>`. `/pct hear <text>` shows what would become of an incoming message.

## 3. Everything, with the Windows program

The program is free and optional. It exists because addons cannot reach the internet or run an AI.

| | Addon only | With the Windows program |
| --- | --- | --- |
| Languages | 8 | 35 |
| Trade, group search, abbreviations | yes | yes |
| Whole, free sentences | simple ones only | yes |
| Quest translation | no | yes |
| Spell check | no | yes, with an AI |
| Roleplay | no | yes, with an AI |
| Translate text outside the game | no | yes |

1. Download `PolyglotChatTranslator-setup-<version>.exe` from [Releases](https://github.com/Eifellayer/PolyglotChatTranslator/releases/latest) and start it. If Windows says "Windows protected your PC", click "More info" and then "Run anyway". The setup is not signed.
2. At the very first start the setup opens. The program looks at your PC and suggests who should translate. You can also choose something else:

   ![Setup in the program: a suggestion for your PC and the choice of the model](screenshots/programm-willkommen-en.png)

   - **AI on this PC** downloads a language model once, about 3 to 17 GB depending on your choice. The download starts only when you press the button that shows the size. Then the program tests the speed and tells you whether the model is fast enough.
   - **Google Translate** is free and ready at once, but needs internet.
   - **Online AI with your own key** takes you to the settings, where you enter the key.

   If you skip the setup, Google translates. Open it again under Settings > Help > Setup.
3. Leave the program running next to the game and type `/pct test` in the game. If it says that the connection works, everything is ready.

The addon finds the program by itself and switches over. To go back to the dictionary, choose "Only the addon" in the menu or type `/pct solo`. Everything that needs the program is then greyed out, and your settings are kept.

The public channels (Trade, General, Group search) and yells are on with the addon alone and off at first with the program, because they carry a lot of lines. Tick the channels you want on the page "Messages from others".

### Safe downloads

**Download it only here:**

- **Windows program (exe file):** only from the [release page on GitHub](https://github.com/Eifellayer/PolyglotChatTranslator/releases).
- **Addon:** from the same page or from [CurseForge](https://www.curseforge.com/wow/addons/polyglot-chat-translator).

There are no other official sources. Do not download copies or modified versions from other websites, Discord or private messages: nobody can tell you what is inside them.

### Is the program safe?

- The complete source code is public, and GitHub builds the setup from it. Every release has SHA-256 checksums and a build attestation.
- The program reads a small strip of the game window and writes into the chat through the clipboard and key presses. It does not read game memory.
- It talks only to the translation service you chose, to GitHub (updates) and to Hugging Face (one download of the AI model). There are no statistics.
- Blizzard's terms prohibit third-party programs that automate input. A program that sends keys to the game is a grey area, and Blizzard has not approved it. You use it at your own risk. The addon alone does not press any keys.

## 4. Writing messages

A small bar with buttons sits next to the chat. It shows while the mouse is over it or you are typing.

- **Choose a language:** click a language button, for example `DE`. From then on, Enter sends your message translated. Your own language means: send as typed.
- **All settings:** the button “Menu” opens and closes the window with all settings.
- **Bar in the way?** In the menu, "Bar next to the chat" sets it upright. Switch off "Lock its place" there and drag it with the mouse to a free spot.
- **The other way, once:** Shift+Enter does the opposite. While translating is off it sends translated, while it is on it sends as typed.
- **Always as typed:** start the message with `!`.
- **Whispers:** the addon remembers the language somebody wrote to you in and answers in that language.
- **Read first, then send:** the translation waits in the chat box until you press Enter again. Switch it on in the menu or with `/pct review`.

Without the program, a sentence the dictionary does not know well enough goes out exactly as you typed it.

![Page "My messages" of the menu](screenshots/menue-eigene-nachrichten-en.png)

**Check spelling** corrects messages in your own language before they are sent. **Roleplay** rewrites them the way your character would talk. The character comes from Total RP 3 or from your description in the program. Both need the Windows program with an AI.

## 5. The menu in the game

`/pct` opens everything in one window, with the pages on the left.

| Page | What is there |
| --- | --- |
| Start | your language, the language you write in, who translates |
| Messages from others | channels, English messages, extra window |
| My messages | when to translate, read first, spelling, roleplay |
| Ready messages | short sentences for one click, and the wheel |
| Quests | translate quests (with the Windows program) |
| Translate a text | translate your own text and put it into the chat |
| Dictionary | look up words, keep remembered translations |
| Bar next to the chat | flat or upright, new or old look, move it, hide it |
| Appearance | color, language and size of the window, chat font |
| Help | start the setup again, connection test, debug log, bug report |
| Developer tools | collect chat lines, try the addon without the program. Off by default, not needed for playing |

On the page "Appearance" you choose between night blue and dark grey with gold.

![The menu in night blue and in dark grey with gold](screenshots/menue-farben-en.png)

Gold always stands for your own language, blue for the other one.

## 6. The Windows program

The window shows the original and the translation as speech bubbles. You can write at the bottom. Right-click a translation to correct it, and your version is used from then on.

When you close the game, the window goes away after a few seconds. The program waits in the background, and the window is back the next time the game starts. “—” minimizes the window to the taskbar. Without the game, open it with a double-click on the icon. To end the program, right-click the window and choose “Quit”.

![Program window with speech bubbles](screenshots/programm-en.png)

In the settings, the page "Translator" offers three ways:

![Settings, page "Translator"](screenshots/programm-uebersetzer-en.png)

- **AI on this PC:** your chat does not leave the PC if you also switch on "Translate locally only". Otherwise Google Translate steps in when there is a problem.
- **Google Translate:** ready at once, needs internet.
- **Online AI with your own key:** for example ChatGPT, Gemini, Claude or Groq. The provider may charge for it.

A larger AI model usually translates better but needs more memory and time. "Compare models" measures which downloaded models are fast enough on your PC. If the game stutters, choose a smaller model such as Gemma 4 E4B or set "Processor" to Low.

If your PC has two graphics cards, choose the one the game does not use under "Graphics card". The AI then runs there and the game keeps its card for itself. Both cards need a working driver. Once the AI is loaded, the program window says which card it runs on.

## 7. All commands

`/polyglot` and `/tf` work the same as `/pct`.

| Command | What it does |
| --- | --- |
| `/pct` | open the menu |
| `/pct setup` | start the setup again |
| `/pct on`, `/pct off` | translator on or off |
| `/pct to de` | write in this language |
| `/pct incoming` | translate other people's messages on or off |
| `/pct review` | read first, then send on or off |
| `/pct window` | show or close the extra window |
| `/pct show`, `/pct hide` | show or hide the buttons next to the chat |
| `/pct fade` | show the buttons only under the mouse, or always |
| `/pct dict <word>` | look into the dictionary |
| `/pct rp` | roleplay on or off (Windows program) |
| `/pct quest` | translate the open quest (Windows program) |
| `/pct test` | check the connection to the Windows program |
| `/pct solo` | use only the addon, without the program |
| `/pct hear <text>` | show what would become of an incoming message |
| `/pct font` | chat font for Japanese on or off |
| `/pct lang en` | language of the menu (`en`, `de`, `tr`) |
| `/pct debug`, `/pct debug show`, `/pct debug clear` | debug log on or off, show it, clear it |
| `/pct collect`, `/pct collect clear` | development tool, not needed for playing: write down chat lines on or off, delete the collection. It does not improve your dictionary. Off by default, nothing is sent, only on your PC, without senders, whispers and guild chat |
| `/pct bug` | address for bug reports |

## 8. If something does not work

**Nothing is translated.** Check on the start page that the translator is on, and on the page "Messages from others" that the channel is ticked. In battlegrounds, boss fights and Mythic+ the game hides the chat from addons, so nothing can be translated there.

**Only single words instead of sentences.** That is the dictionary. Whole sentences need the Windows program.

**The program does not answer.** It has to be running, the game has to be the window in front, and the program's window must not cover the top left corner of the game. `/pct test` tells you the reason.

**Translations come only after the fight.** With the program this is intended. The last 30 messages from others are translated afterwards.

**Something is missing in the menu after an update.** Close WoW completely and start it again.

**The buttons next to the chat are gone.** Type `/pct show`.

**Something else.** Switch on `/pct debug`, repeat the problem and use the [report page](https://github.com/Eifellayer/PolyglotChatTranslator/issues/new/choose). The output of `/pct debug show` helps a lot. Please do not send keys or passwords.
