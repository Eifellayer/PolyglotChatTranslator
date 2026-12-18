; PolyglotChatTranslator masaüstü köprüsünün kurulum programı (Inno Setup 6).
; tools/build_installer.py derler: önce tools/build_bridge.py ile dist/PolyglotChatTranslator klasörü oluşmalı.
;   ISCC /DAppVersion=1.6.1 installer\PolyglotChatTranslator.iss
; Kurulum yeri: "Tüm kullanıcılar" seçilirse Program Files (yönetici izni ister), "Yalnızca benim için"
; seçilirse kullanıcının AppData\Local\Programs klasörü. Ayarlar her iki durumda da %APPDATA%\PolyglotChatTranslator
; klasöründedir (main.pyw kurulu kopyayı unins000.exe'den tanır). Kaldırırken ayarların silinmesi sorulur.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define AppName "Polyglot Chat Translator"
#define AppExe "PolyglotChatTranslator.exe"
; folder name of the settings (%APPDATA%) and of the local AI (%LOCALAPPDATA%), as the program uses it
#define DataName "PolyglotChatTranslator"
#define Root ".."

[Setup]
AppId={{1FE792A0-62AF-4F10-B2AA-49A40639735A}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
; Fork: the publisher of this setup is the fork, the original author stays named in LICENSE
AppPublisher=Eifellayer
AppPublisherURL=https://github.com/Eifellayer/PolyglotChatTranslator
AppSupportURL=https://github.com/Eifellayer/PolyglotChatTranslator/issues
AppUpdatesURL=https://github.com/Eifellayer/PolyglotChatTranslator/releases
VersionInfoVersion={#AppVersion}
VersionInfoCompany=Eifellayer
VersionInfoDescription=Polyglot Chat Translator desktop bridge setup
VersionInfoProductName={#AppName}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog
UsedUserAreasWarning=no
; Çalışan köprüyü kurulum kendisi kapatır ([Code] CloseBridge): Kur'a basılınca önce kapanma isteği
; gönderilir (1.6.2 ve sonrası ayarlarını kaydedip kapanır), kapanmayan eski sürüm sonlandırılır.
CloseApplications=yes
; Fork: while a setup runs the program does not start (it would lock the file the setup replaces).
SetupMutex=PolyglotChatTranslatorSetup
RestartApplications=no
SetupIconFile={#Root}\build\PolyglotChatTranslator.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
LicenseFile={#Root}\LICENSE
OutputDir={#Root}\dist
OutputBaseFilename=PolyglotChatTranslator-setup-{#AppVersion}
; Hafif (zip) sıkıştırma, tek blok değil: en sıkı ayar (LZMA2, tek blok) yapay zekâ tabanlı bazı
; antivirüslerde "gizlenmiş kod" yanlış alarmı veriyordu (VirusTotal 4/69; zip ile 2/68).
Compression=zip
SolidCompression=no
WizardStyle=modern
; Fork: no language question when Windows speaks one of the setup's languages
ShowLanguageDialog=auto
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0

[Languages]
; Fork: the setup follows the language of Windows (LanguageDetectionMethod=uilanguage is the default) and
; asks only when Windows speaks none of these. The first language is used when the user then picks none.
; Swedish and Korean ship only with newer Inno Setup versions, so they are added when their file is there.
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "danish"; MessagesFile: "compiler:Languages\Danish.isl"
Name: "dutch"; MessagesFile: "compiler:Languages\Dutch.isl"
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "italian"; MessagesFile: "compiler:Languages\Italian.isl"
Name: "portuguese"; MessagesFile: "compiler:Languages\Portuguese.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "ukrainian"; MessagesFile: "compiler:Languages\Ukrainian.isl"
Name: "czech"; MessagesFile: "compiler:Languages\Czech.isl"
Name: "finnish"; MessagesFile: "compiler:Languages\Finnish.isl"
Name: "norwegian"; MessagesFile: "compiler:Languages\Norwegian.isl"
Name: "hungarian"; MessagesFile: "compiler:Languages\Hungarian.isl"
Name: "japanese"; MessagesFile: "compiler:Languages\Japanese.isl"
#if FileExists(CompilerPath + "Languages\Swedish.isl")
Name: "swedish"; MessagesFile: "compiler:Languages\Swedish.isl"
#endif
#if FileExists(CompilerPath + "Languages\Korean.isl")
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"
#endif

[CustomMessages]
; without a language in front: English, for every language that has no text of its own
BridgeRunning=Polyglot Chat Translator could not be closed. Right-click the bridge window, choose Quit completely and try again.
StartupGroup=Startup:
StartupTask=Start in the background with Windows (shows up with the game, Ctrl+Shift+Space translates anywhere)
DeleteSettings=Delete the settings as well?%n%nYour languages, translation service and API key are in this folder:%n%1%n%nChoose No if you are going to install again.
turkish.DeleteSettings=Ayarlar da silinsin mi?%n%nDiller, çeviri servisi ve API anahtarınız şu klasörde duruyor:%n%1%n%nYeniden kuracaksanız Hayır'ı seçin.
turkish.BridgeRunning=Polyglot Chat Translator kapatılamadı. Lütfen köprünün penceresine sağ tıklayıp Tamamen kapat'ı seçin, sonra yeniden deneyin.
turkish.StartupGroup=Başlangıç:
turkish.StartupTask=Windows açılınca arka planda başlat (oyun açılınca görünür, Ctrl+Shift+Space her yerde çevirir)
german.BridgeRunning=Polyglot Chat Translator ließ sich nicht schließen. Bitte mit der rechten Maustaste auf das Programmfenster klicken, „Beenden“ wählen und es noch einmal versuchen.
german.StartupGroup=Autostart:
german.StartupTask=Mit Windows im Hintergrund starten (erscheint mit dem Spiel, Strg+Umschalt+Leertaste übersetzt überall)
german.DeleteSettings=Sollen auch die Einstellungen gelöscht werden?%n%nSprachen, Übersetzungsdienst und API-Schlüssel liegen in diesem Ordner:%n%1%n%nBei einer geplanten Neuinstallation bitte Nein wählen.
danish.BridgeRunning=Polyglot Chat Translator kunne ikke lukkes. Højreklik på programvinduet, vælg Afslut helt, og prøv igen.
danish.StartupGroup=Opstart:
danish.StartupTask=Start i baggrunden sammen med Windows (vises sammen med spillet, Ctrl+Skift+Mellemrum oversætter overalt)
danish.DeleteSettings=Skal indstillingerne også slettes?%n%nDine sprog, oversættelsestjenesten og API-nøglen ligger i denne mappe:%n%1%n%nVælg Nej, hvis du vil installere igen.
dutch.BridgeRunning=Polyglot Chat Translator kon niet worden afgesloten. Klik met de rechtermuisknop op het programmavenster, kies Volledig afsluiten en probeer het opnieuw.
dutch.StartupGroup=Opstarten:
dutch.StartupTask=Op de achtergrond starten met Windows (verschijnt samen met het spel, Ctrl+Shift+Spatie vertaalt overal)
dutch.DeleteSettings=Ook de instellingen verwijderen?%n%nJe talen, vertaaldienst en API-sleutel staan in deze map:%n%1%n%nKies Nee als je opnieuw gaat installeren.
french.BridgeRunning=Impossible de fermer Polyglot Chat Translator. Faites un clic droit sur la fenêtre du programme, choisissez Quitter complètement, puis réessayez.
french.StartupGroup=Démarrage :
french.StartupTask=Démarrer en arrière-plan avec Windows (apparaît avec le jeu, Ctrl+Maj+Espace traduit partout)
french.DeleteSettings=Supprimer aussi les réglages ?%n%nVos langues, le service de traduction et la clé API se trouvent dans ce dossier :%n%1%n%nChoisissez Non si vous comptez réinstaller.
spanish.BridgeRunning=No se pudo cerrar Polyglot Chat Translator. Haz clic derecho en la ventana del programa, elige Cerrar por completo e inténtalo de nuevo.
spanish.StartupGroup=Inicio:
spanish.StartupTask=Iniciar en segundo plano con Windows (aparece con el juego, Ctrl+Mayús+Espacio traduce en cualquier parte)
spanish.DeleteSettings=¿Eliminar también los ajustes?%n%nTus idiomas, el servicio de traducción y la clave de API están en esta carpeta:%n%1%n%nElige No si vas a instalar de nuevo.
italian.BridgeRunning=Impossibile chiudere Polyglot Chat Translator. Fai clic destro sulla finestra del programma, scegli Chiudi del tutto e riprova.
italian.StartupGroup=Avvio:
italian.StartupTask=Avvia in background con Windows (appare insieme al gioco, Ctrl+Maiusc+Spazio traduce ovunque)
italian.DeleteSettings=Eliminare anche le impostazioni?%n%nLe lingue, il servizio di traduzione e la chiave API si trovano in questa cartella:%n%1%n%nScegli No se intendi reinstallare.
portuguese.BridgeRunning=Não foi possível fechar o Polyglot Chat Translator. Clique com o botão direito na janela do programa, escolha Fechar por completo e tente novamente.
portuguese.StartupGroup=Arranque:
portuguese.StartupTask=Iniciar em segundo plano com o Windows (aparece com o jogo, Ctrl+Shift+Espaço traduz em qualquer lado)
portuguese.DeleteSettings=Eliminar também as definições?%n%nOs seus idiomas, o serviço de tradução e a chave de API estão nesta pasta:%n%1%n%nEscolha Não se for instalar de novo.
brazilianportuguese.BridgeRunning=Não foi possível fechar o Polyglot Chat Translator. Clique com o botão direito na janela do programa, escolha Fechar completamente e tente de novo.
brazilianportuguese.StartupGroup=Inicialização:
brazilianportuguese.StartupTask=Iniciar em segundo plano com o Windows (aparece junto com o jogo, Ctrl+Shift+Espaço traduz em qualquer lugar)
brazilianportuguese.DeleteSettings=Excluir também as configurações?%n%nSeus idiomas, o serviço de tradução e a chave de API estão nesta pasta:%n%1%n%nEscolha Não se for instalar de novo.
polish.BridgeRunning=Nie udało się zamknąć programu Polyglot Chat Translator. Kliknij prawym przyciskiem okno programu, wybierz Zamknij całkowicie i spróbuj ponownie.
polish.StartupGroup=Autostart:
polish.StartupTask=Uruchamiaj w tle razem z Windows (pojawia się razem z grą, Ctrl+Shift+Spacja tłumaczy wszędzie)
polish.DeleteSettings=Usunąć także ustawienia?%n%nTwoje języki, usługa tłumaczenia i klucz API znajdują się w tym folderze:%n%1%n%nWybierz Nie, jeśli zamierzasz zainstalować ponownie.
russian.BridgeRunning=Не удалось закрыть Polyglot Chat Translator. Щёлкните правой кнопкой по окну программы, выберите «Закрыть полностью» и повторите попытку.
russian.StartupGroup=Автозапуск:
russian.StartupTask=Запускать в фоне вместе с Windows (появляется вместе с игрой, Ctrl+Shift+Пробел переводит где угодно)
russian.DeleteSettings=Удалить также настройки?%n%nВаши языки, служба перевода и ключ API находятся в этой папке:%n%1%n%nВыберите «Нет», если собираетесь установить программу заново.
ukrainian.BridgeRunning=Не вдалося закрити Polyglot Chat Translator. Клацніть правою кнопкою на вікні програми, виберіть «Закрити повністю» і спробуйте ще раз.
ukrainian.StartupGroup=Автозапуск:
ukrainian.StartupTask=Запускати у фоні разом із Windows (з’являється разом із грою, Ctrl+Shift+Пробіл перекладає будь-де)
ukrainian.DeleteSettings=Видалити також налаштування?%n%nВаші мови, служба перекладу та ключ API містяться в цій теці:%n%1%n%nВиберіть «Ні», якщо збираєтеся встановити програму знову.
czech.BridgeRunning=Polyglot Chat Translator se nepodařilo zavřít. Klikněte pravým tlačítkem na okno programu, zvolte Úplně ukončit a zkuste to znovu.
czech.StartupGroup=Spuštění:
czech.StartupTask=Spouštět na pozadí s Windows (objeví se spolu se hrou, Ctrl+Shift+Mezerník překládá kdekoli)
czech.DeleteSettings=Smazat také nastavení?%n%nVaše jazyky, překladová služba a klíč API jsou v této složce:%n%1%n%nZvolte Ne, pokud budete instalovat znovu.
finnish.BridgeRunning=Polyglot Chat Translatoria ei voitu sulkea. Napsauta ohjelmaikkunaa hiiren oikealla painikkeella, valitse Sulje kokonaan ja yritä uudelleen.
finnish.StartupGroup=Käynnistys:
finnish.StartupTask=Käynnistä taustalla Windowsin mukana (tulee näkyviin pelin kanssa, Ctrl+Vaihto+Välilyönti kääntää missä tahansa)
finnish.DeleteSettings=Poistetaanko myös asetukset?%n%nKielesi, käännöspalvelu ja API-avain ovat tässä kansiossa:%n%1%n%nValitse Ei, jos aiot asentaa uudelleen.
norwegian.BridgeRunning=Polyglot Chat Translator kunne ikke lukkes. Høyreklikk på programvinduet, velg Avslutt helt og prøv igjen.
norwegian.StartupGroup=Oppstart:
norwegian.StartupTask=Start i bakgrunnen sammen med Windows (vises sammen med spillet, Ctrl+Skift+Mellomrom oversetter overalt)
norwegian.DeleteSettings=Skal innstillingene også slettes?%n%nSpråkene dine, oversettelsestjenesten og API-nøkkelen ligger i denne mappen:%n%1%n%nVelg Nei hvis du skal installere på nytt.
hungarian.BridgeRunning=A Polyglot Chat Translator nem zárható be. Kattints jobb gombbal a program ablakára, válaszd a Teljes kilépés lehetőséget, majd próbáld újra.
hungarian.StartupGroup=Indítás:
hungarian.StartupTask=Indítás a háttérben a Windowszal együtt (a játékkal együtt jelenik meg, a Ctrl+Shift+Szóköz bárhol fordít)
hungarian.DeleteSettings=Töröljük a beállításokat is?%n%nA nyelveid, a fordítószolgáltatás és az API-kulcs ebben a mappában vannak:%n%1%n%nVálaszd a Nem lehetőséget, ha újra telepíteni fogod.
japanese.BridgeRunning=Polyglot Chat Translator を終了できませんでした。プログラムのウィンドウを右クリックし、「完全に終了」を選んでから、もう一度お試しください。
japanese.StartupGroup=スタートアップ:
japanese.StartupTask=Windows の起動時にバックグラウンドで開始する（ゲームと一緒に表示され、Ctrl+Shift+Space でどこでも翻訳）
japanese.DeleteSettings=設定も削除しますか？%n%n言語、翻訳サービス、API キーは次のフォルダーにあります:%n%1%n%n再インストールする場合は「いいえ」を選んでください。
#if FileExists(CompilerPath + "Languages\Swedish.isl")
swedish.BridgeRunning=Polyglot Chat Translator kunde inte stängas. Högerklicka på programfönstret, välj Avsluta helt och försök igen.
swedish.StartupGroup=Autostart:
swedish.StartupTask=Starta i bakgrunden tillsammans med Windows (visas tillsammans med spelet, Ctrl+Skift+Blanksteg översätter överallt)
swedish.DeleteSettings=Ska inställningarna också tas bort?%n%nDina språk, översättningstjänsten och API-nyckeln finns i den här mappen:%n%1%n%nVälj Nej om du tänker installera igen.
#endif
#if FileExists(CompilerPath + "Languages\Korean.isl")
korean.BridgeRunning=Polyglot Chat Translator를 닫을 수 없습니다. 프로그램 창을 마우스 오른쪽 버튼으로 클릭하고 ‘완전히 종료’를 선택한 뒤 다시 시도하세요.
korean.StartupGroup=시작:
korean.StartupTask=Windows와 함께 백그라운드에서 시작 (게임과 함께 표시되며 Ctrl+Shift+Space로 어디서나 번역)
korean.DeleteSettings=설정도 삭제할까요?%n%n언어, 번역 서비스, API 키는 다음 폴더에 있습니다:%n%1%n%n다시 설치할 예정이면 ‘아니요’를 선택하세요.
#endif

[Tasks]
Name: "startup"; Description: "{cm:StartupTask}"; GroupDescription: "{cm:StartupGroup}"
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Zip'ten çıkarılan eski kopyanın kendi koyduğu kısayollar: kurulumunkiyle çift görünmesin.
Type: files; Name: "{userdesktop}\{#AppName}.lnk"
Type: files; Name: "{userprograms}\{#AppName}.lnk"

[Files]
Source: "{#Root}\dist\PolyglotChatTranslator\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Root}\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[UninstallDelete]
; Fork: the built-in local AI (llama.cpp and the model, about 2.6 GB) goes with the program.
Type: filesandordirs; Name: "{localappdata}\{#DataName}\local-ai"

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Registry]
; "Windows açılınca başlat": seçilirse köprünün menüsündeki seçenekle aynı kaydı yazar (main.pyw startup_command).
; --with-game ile başlayan köprü gizli bekler, oyun açılınca görünür, kapanınca yine gizlenir. Seçilmezse
; kurulum bir şey yazmaz (köprünün menüsünden açılmış kayıt kalır); kaldırma her iki durumda da siler.
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "{#AppName}"; ValueData: """{app}\{#AppExe}"" --with-game"; Tasks: startup; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "{#AppName}"; Flags: uninsdeletevalue

[Run]
; İlk kurulumda pencere görünür açılır (tanıtım notları). Güncellemede, Windows açılışında başlatma seçiliyse
; köprü gizli başlar: oyun açıksa hemen, değilse oyun açılınca görünür.
Filename: "{app}\{#AppExe}"; Parameters: "--after-setup"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent; Check: not StartHidden
Filename: "{app}\{#AppExe}"; Parameters: "--with-game --after-setup"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent; Check: StartHidden
; Fork: an update started by the program itself (/SILENT /RELAUNCH=1) starts the program again, not elevated.
Filename: "{app}\{#AppExe}"; Parameters: "--after-setup"; Flags: nowait runasoriginaluser; Check: Relaunch

[Code]
const
  BridgeMutex = 'PolyglotChatTranslatorBridgeSingleInstance';
  QuitEvent = 'PolyglotChatTranslatorBridgeQuit';
  EVENT_MODIFY_STATE = $0002;

var
  WasInstalled: Boolean;                         { kurulumdan önce aynı klasörde program vardı (güncelleme) }

function Relaunch(): Boolean;
begin
  Result := ExpandConstant('{param:RELAUNCH|0}') = '1';
end;

function StartHidden(): Boolean;
begin
  Result := WasInstalled and WizardIsTaskSelected('startup');
end;

function OpenEvent(dwDesiredAccess: DWORD; bInheritHandle: BOOL; lpName: String): THandle;
  external 'OpenEventW@kernel32.dll stdcall';
function SetEvent(hEvent: THandle): BOOL;
  external 'SetEvent@kernel32.dll stdcall';
function CloseHandle(hObject: THandle): BOOL;
  external 'CloseHandle@kernel32.dll stdcall';

{ Köprü kapandı mı: tek kopya kilidi (mutex) kalktı mı, en çok Ms milisaniye bekler. }
function WaitForBridgeExit(Ms: Integer): Boolean;
var
  I: Integer;
begin
  for I := 1 to Ms div 100 do
  begin
    if not CheckForMutexes(BridgeMutex) then
    begin
      Result := True;
      Exit;
    end;
    Sleep(100);
  end;
  Result := not CheckForMutexes(BridgeMutex);
end;

{ Çalışan köprüyü kapatır. Yeni sürümler kapanma olayını dinler, ayarlarını kaydedip kapanır;
  olayı tanımayan eski sürümler (1.6.1 ve öncesi, zip kopyaları) taskkill ile sonlandırılır. }
function CloseBridge(): Boolean;
var
  Handle: THandle;
  Code: Integer;
begin
  Result := True;
  { Fork: the built-in local AI (llama.cpp) is stopped too, even if it outlived its bridge. }
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM tf-llama-server.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  { Fork: the same program under its former name (TranslateForever.exe) is stopped as well. }
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM TranslateForever.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  if not CheckForMutexes(BridgeMutex) then
    Exit;
  Handle := OpenEvent(EVENT_MODIFY_STATE, False, QuitEvent);
  if Handle <> 0 then
  begin
    SetEvent(Handle);
    CloseHandle(Handle);
    if WaitForBridgeExit(5000) then
      Exit;
  end;
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM PolyglotChatTranslator.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Result := WaitForBridgeExit(3000);
end;

{ Fork: the program was called TranslateForever before (its own setup, AppId 5B0F3C1E-...). Its local AI
  folder (several GB) is moved to the new name, then the old installation is removed silently, so it does
  not start with Windows next to this one. Its settings stay in %APPDATA%\TranslateForever; the program
  copies them over on its first start. }
procedure RetireOldVersion();
var
  OldAI, NewAI, Uninstaller: String;
  Code: Integer;
begin
  OldAI := ExpandConstant('{localappdata}\TranslateForever\local-ai');
  NewAI := ExpandConstant('{localappdata}\{#DataName}\local-ai');
  if DirExists(OldAI) and not DirExists(NewAI) then
  begin
    ForceDirectories(ExtractFileDir(NewAI));
    RenameFile(OldAI, NewAI);
  end;
  if not RegQueryStringValue(HKLM, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{5B0F3C1E-7A3D-4E8B-9C61-2F4D8A6B1E07}_is1', 'UninstallString', Uninstaller) then
    if not RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{5B0F3C1E-7A3D-4E8B-9C61-2F4D8A6B1E07}_is1', 'UninstallString', Uninstaller) then
      Exit;
  Uninstaller := RemoveQuotes(Uninstaller);
  if FileExists(Uninstaller) then
    Exec(Uninstaller, '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART', '', SW_HIDE, ewWaitUntilTerminated, Code);
end;

{ Kur'a basılınca: köprü açıksa kapatılır. Kapanmazsa kurulum durur ve ne yapılacağını söyler. }
function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  WasInstalled := FileExists(ExpandConstant('{app}\{#AppExe}'));
  if not CloseBridge() then
    Result := CustomMessage('BridgeRunning')
  else
    RetireOldVersion();
end;

{ Kaldırma başlarken: köprü açıksa kapatılır; kapanmazsa yeniden denemek ya da vazgeçmek sorulur. }
function InitializeUninstall(): Boolean;
begin
  Result := True;
  while not CloseBridge() do
    if MsgBox(CustomMessage('BridgeRunning'), mbError, MB_RETRYCANCEL) = IDCANCEL then
    begin
      Result := False;
      Exit;
    end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Data: String;
begin
  if CurUninstallStep <> usPostUninstall then
    Exit;
  Data := ExpandConstant('{userappdata}\{#DataName}');
  if not DirExists(Data) then
    Exit;
  if UninstallSilent then
    Exit;
  if MsgBox(FmtMessage(CustomMessage('DeleteSettings'), [Data]), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
    DelTree(Data, True, True, True);
end;
