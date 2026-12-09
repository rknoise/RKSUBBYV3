<p align="center"><img src="Logo_v3.png" alt="rksubby V3 logó" width="220"></p>

# rksubby V3 – PC/Xbox/PS5-rögzítő élő magyar felirattal

> **English summary:** rksubby V3 is a lightweight, RECentral-style capture app for the Xbox (or any HDMI source) — and now for PC games and apps on the Windows desktop too — with live Hungarian subtitles. It shows the capture card's picture in its own window at up to **1080p120**, rendered on the GPU with almost no CPU load, records it with **NVENC** (HEVC or H.264 + AAC, crash-safe MP4) at the exact resolution and frame rate of the incoming signal, and turns English speech into Hungarian subtitles on the fly: Silero VAD + faster-whisper on the GPU, translated by DeepL, a local AI (Ollama) or Google. Subtitles are drawn on the picture, saved next to each recording as `.srt`, and can be burned into an exported copy. A source switch selects the capture card or a Windows monitor (DXGI Desktop Duplication + WASAPI loopback audio; subtitles appear in a click-through on-screen bar), and an automatic mode falls back to the desktop when the console is off. **New in 3.2:** a built-in **game-subtitle reader** — it reads the English subtitles the game itself draws (OCR, on the CPU) and translates them as soon as they appear on screen; speech recognition stays on as the secondary source and is skipped wherever an on-screen subtitle already covers the speech. The live subtitler also got a supervisor that restarts it if it ever stops and re-opens a silent capture-card audio input. New in 3.2.2: optional black-box cover that places the Hungarian subtitle exactly over the on-screen English one, speaker names and licence plates are no longer read as subtitles, and the control bar slides in at the top edge in full screen. New in 3.2.1: no capture card? Use Xbox Remote Play or PS Remote Play on the PC and record the desktop (one-click preset in Settings). Also, when several sentences are on screen at once, the older one fades and disappears quickly while the newest stays bright at the usual spot, so you never lose your place (optional). Everything is configured behind a single gear button. The all-in-one installer contains everything, including the CUDA libraries and the speech model; only the capture card driver is not included.

Az rksubby V3 már nem csak feliratoz: **a capture kártya vagy desktop teljes jelét kezeli**. Mutatja pl az Xbox, Playstation képét 120 Hz-en,  felveszi, és közben élőben magyar feliratot ír az angol beszédhez. Egy kattintással **a PC-n futó játékra, programra vagy videóra** is átállítható (Windows asztal), és **capture kártya nélkül** is használható: az Xbox vagy PlayStation távoli játékának ablakát rögzíti (lásd lent). A RECentral, az OBS és a régi rksubbyV2 helyett egyetlen program.

## Magyar felirat GTA 6-hoz és más játékokhoz – magyarítás helyett élő fordítás

Ha **GTA 6 magyar feliratot**, **magyarítást** vagy **magyarosítást** keresel: az rksubby nem módosítja a játékot, és nem telepít magyarítást a játékfájlok közé. A játék közben, **élőben** írja a magyar feliratot: leolvassa a játék angol feliratát (OCR), felismeri a beszédet, és lefordítja magyarra (DeepL, lokális AI vagy Google). Így **bármelyik angol nyelvű játékhoz** használható, nemcsak a GTA VI-hoz, és nem kell megvárni, hogy elkészüljön hozzá a magyarítás.

- **Xboxon és PlayStationön** capture kártyával, vagy **capture kártya nélkül** az Xbox / PS Remote Play alkalmazással (lásd lent).
- **PC-s játékoknál** a Windows asztalt rögzíti és feliratozza.
- Közben felvesz, és a felvétel mellé `.srt` feliratot ment.

*Nem hivatalos eszköz: nem áll kapcsolatban a Rockstar Games-szel, a Take-Two-val vagy a konzolgyártókkal, és a játékhoz nem nyúl hozzá (csak a képet és a hangot dolgozza fel).*

## Új a 3.2-ben: pontosabb, jobb feliratozás

<p align="center"><img src="docs/rksubby_v3_2_felirat.jpg" alt="rksubby 3.2: a játék angol feliratát leolvassa, alatta a magyar felirat" width="100%"></p>
<p align="center"><sub>Játék közben: felül a játék saját angol felirata (leolvasva a képről), alatta sárgával a magyar felirat.</sub></p>

Az rksubby **3.2** már nem csak hallás után feliratoz. Ha a képernyő alsó, középső részén feliratot lát, azt részesíti előnyben, és **a hallás és a képernyőfelirat együtt** alapján készíti a magyar feliratot. Így a felirat pontosabb, a magyar szöveg a játék feliratával egy időben jelenik meg, és az OCR a processzoron fut, nem terheli a videokártyát. Ahol nincs felirat a képen, ott minden megy tovább a hangból, mint eddig. Részletek lent, a „Felirat-olvasó” fejezetben.

**Új a 3.2.1-ben: könnyebb olvasás hosszú monológnál.** Ha egyszerre két vagy több mondat látszik, az új mondat az alsó helyen marad élesen (oda nézel), a régi pedig felette elhalványul, és röviddel utána eltűnik. Így nem vész el a fonal. A Beállítások › Felirat oldalon ki-be kapcsolható.

<p align="center"><img src="docs/rksubby_v3_2_1_halvanyodo.jpg" alt="rksubby 3.2.1: a régi mondat halványan felül, az új mondat élesen alul" width="100%"></p>

**Új a 3.2.2-ben.**
- **Az angol felirat letakarható:** a program megméri, hol látszik az angol felirat a képen, és ugyanoda fekete háttérrel, sárga betűvel teszi a magyart, követve a helyét. Beállítások › Felirat › „Az angol felirat letakarása…” (felirat-OCR kell hozzá, alapból ki van kapcsolva).
- **Nem kerül be a beszélő neve és a rendszám:** a név (pl. „BOO B1E”) és a feliratól külön álló szöveg már nem lesz felirat.
- **Kezelősáv teljes képernyőn:** húzd az egeret a képernyő tetejére, és előjön a felvétel, a felirat és a hangerő gombja, nem kell kilépned a teljes képernyőből.
- **Frissítés egy gombbal:** ha új kiadás jelenik meg, a fejlécben az „Új verzió” gomb letölti a legfrissebb telepítőt (ellenőrzéssel, megszakadás után folytatva), bezárja a programot és elindítja a telepítést. A beállításaid megmaradnak.
- **Képfolyam-diagnosztika:** ha a kép néha megakad, vidd az egeret az alsó sávban a „fps” feliratra: megmutatja, hogy a jelből (Xbox / HDMI / kártya) hiányoznak-e képkockák, vagy a gépen / a programban akad meg valami. A részletek a naplóba is kerülnek.
<p align="center"><sub>Két mondat egyszerre: felül halványan a régi (már olvasott) mondat, alul élesen az új. Röviddel utána a régi eltűnik.</sub></p>

## Újdonságok a V3-ban

- **Játékfelirat-olvasó (új a 3.2-ben).** A program a játék *saját angol feliratát* is leolvassa a képről (OCR), és azonnal fordítja: a magyar felirat a játék feliratával egy időben jelenik meg, a szöveg pontosabb, mint a hallott, és nem terheli a GPU-t.
  - **Az angol felirat az elsődleges, a hangfelismerés másodlagos.** Ahol a képen felirat látszik, a hangfelismerés kihagyja a lefedett beszédet (így nincs dupla felirat, és a GPU szabad marad). Ahol nincs felirat a képen – a játék nem ír ki, kikapcsolták, vagy az OCR nem fut –, minden megy tovább a hangból, mint eddig.
  - Egyszer kijelölöd a képen, hol jelenik meg a felirat (játékprofilonként megjegyzi), a **Próba-olvasás** pedig azonnal megmutatja, mit lát. A magyar felirat addig marad kint, amíg az angol látszik, és a felvétel mellé mentett `.srt`-be a felirat tényleges megjelenési ideje kerül. Részletek lent, a „Felirat-olvasó” fejezetben.
- **Tartós működés (új a 3.2-ben).** Egy felügyelő figyeli az élő feliratozót: ha bármiért leáll (hiba, elhalt munkaszál), pár másodperc múlva magától újraindítja (hibasorozatnál egyre ritkábban, így nem pörög); ha a kártya hangja elnémul, miközben jön a kép (HDMI-újraegyeztetés), újranyitja a hangforrást; a kijelzőszál egy hibás sor miatt sem áll le; a lokális fordítómodell nem ürül ki a memóriából (`keep_alive`).
- **Valódi 1080p120 előnézet.** A kép közvetlenül a videokártyán jelenik meg (Direct3D 11), a színátalakítás és a skálázás is ott történik. Mért érték: 119,9 fps a kártyáról és az előnézetben is, a processzor terhelése felvétel közben ~2%.
- **Felvétel a jelhez igazítva, beállítás nélkül.** 1080p120 jelből 1080p120 fájl, 4K60-ból 4K60. A program indításkor és jelváltáskor felismeri a felbontást és a képkockasebességet. NVIDIA NVENC kódolás (HEVC vagy H.264), AAC hang a kártyáról. Áramszünet vagy összeomlás után is lejátszható MP4.
- **Felirat a képen és a felvétel mellett.** Az élő felirat a képre kerül, és minden felvétel mellé `.srt` fájl készül (a VLC és az MPC magától betölti). Az **Export felirattal** gomb egy olyan változatot készít, amelybe a felirat bele van égetve.
- **Capture kártya vagy Windows asztal.** A fejléc forrásgombjával válthatsz: capture kártya (Xbox, PlayStation, bármilyen HDMI) vagy egy monitor képe és a gép hangja (PC-s játék, program, videó).
  - **Automatikus mód:** a kártya, ha van jele; ha az Xbox ki van kapcsolva, a Windows asztal. Ha közben bekapcsolod az Xboxot, magától visszavált.
  - A felirat asztali módban is a program lejátszófelületén jelenik meg, így az ablakkal együtt mozog (pl. a második monitorra). Egy monitornál bekapcsolható a felirat-sáv a képernyő alján, a játék fölött (Beállítások › Kép és hang). Az rksubby saját ablaka nem kerül a felvételre.
  - Mért érték: 120 fps rögzítés és előnézet a 240 Hz-es monitorról, a felvétel 1920×1080 @ 120.
- **Cutscene-figyelő (új a 3.1-ben).** Nyomd be a **Cutscene** gombot, és a program játék közben magától felveszi az átvezető jeleneteket.
  - Egyszer megjelölöd a képen a mindig látszó HUD-elemeket (minitérkép, életerő, óra). Amikor ezek eltűnnek, indul a felvétel; amikor visszajönnek, leáll. Minden jelenet külön fájl, mellette a felirattal.
  - **Előfelvétel:** a program folyamatosan a memóriában tartja az utolsó másodperceket, így a jelenet eleje sem marad le.
  - A rövid téves találatok (menü, térkép) maguktól a Lomtárba kerülnek. Részletek lent, a „Cutscene-figyelő” fejezetben.
- **Új, egységes felület.** Sötétkék téma rózsaszín–lila–kék kiemeléssel. Középen a kép, alatta a felvétel vezérlői, oldalt az élő felirat, az utolsó mondatok és a felvételek listája.
- **Minden beállítás egy fogaskerék mögött.** Fordító (DeepL, Lokális AI, Google, nincs), DeepL-kulcs beillesztése és ellenőrzése, beszédfelismerő modell, felirat kinézete, felvételi mappa és minőség, capture kártya, hang.
- **Minden az egyben telepítő.** Python, Qt, FFmpeg, SDL2, faster-whisper, az NVIDIA CUDA-könyvtárak és a beszédfelismerő modell is benne van, a telepítés után semmit nem kell letölteni. Rendszergazdai jog nem kell, és a Gépház › Alkalmazások alól eltávolítható.
- **Frissítés-értesítő.** Ha új kiadás jelenik meg a GitHubon, a fejlécben megjelenik az „Új verzió” gomb (a beállításokban kikapcsolható).
- **Egy példány.** A második indítás az elsőt hozza előre, így nem veszik el egymástól a kártyát.
- **Biztonság.** A kártyát kizárólag a szabványos DirectShow-úton nyitja meg (mint az OBS). Gyártói, nem dokumentált driver-hívást nem használ.

## Letöltés és telepítés

> ## ⚠️ MIND A 3 FÁJLT LE KELL TÖLTENED!!!
> **❗❗❗ A telepítő 3 részből áll. Ha akár egyet is kihagysz, a telepítés hibával leáll! ❗❗❗**

1. **Töltsd le MIND A HÁROM fájlt** a **[Releases](https://github.com/rknoise/RKSUBBYV3/releases)** oldalról!!!
   - **`rksubby_V3_Setup.exe`**
   - **`rksubby_V3_Setup-1.bin`**
   - **`rksubby_V3_Setup-2.bin`**

   A telepítő a modellel együtt ~2,4 GB, a GitHub viszont fájlonként legfeljebb 2 GB-ot enged, ezért több részből áll.
2. **Mindhármat UGYANABBA a mappába told**, a nevüket ne változtasd meg!!!
3. Futtasd a **`rksubby_V3_Setup.exe`**-t. Rendszergazdai jog nem kell.
4. Indítsd az asztali **rksubby V3** ikonnal.

Minden benne van, a beszédfelismerő modell (distil-large-v3) is: a telepítés után semmit nem kell letölteni. Más modellt (pl. large-v3-turbo) a program első használatkor tölt le. A régi V2 beállításait (DeepL-kulcs, játékprofil, felirat stílusa) a V3 magától átveszi, mert ugyanabban a mappában vannak: `%USERPROFILE%\.rksubby`.

### Rendszerkövetelmények

| | Minimum | Ajánlott |
|---|---|---|
| **Windows** | Windows 10 (64 bites) | Windows 11 |
| **Videókártya** | nélküle is elindul (lassabb beszédfelismerés a processzoron) | NVIDIA GeForce GTX 10xx vagy újabb (NVENC felvétel, gyors beszédfelismerés), 8 GB videómemóriával |
| **Processzor** | 4 mag | 6 mag / 12 szál vagy több (pl. Ryzen 5 2600 vagy erősebb) |
| **Memória** | 8 GB | 16 GB |
| **Szabad hely** | kb. 10 GB (a letöltött részek ~2,4 GB + a telepített program) | SSD |
| **Internet** | a fordításhoz (DeepL vagy Google); helyi Ollama modellel nélküle is megy | |

**A kép és hang forrása (az egyikre szükség van):** capture kártya illesztőprogrammal, vagy capture kártya nélkül az Xbox alkalmazás (távoli játék) / PS Remote Play a PC-n.

**Amit a telepítő nem tud feltenni:** a capture kártya illesztőprogramját (pl. AVerMedia GC573 a gyártó oldaláról). Ha nem találja a kártyát, a telepítő szól.

## Capture kártya nélkül: Xbox és PlayStation távoli játékkal

Nincs capture kártyád? Az rksubby így is használható: a konzol képe és hangja a PC-n fut a gyártó alkalmazásában (távoli játék), az rksubby pedig a **Windows asztal** forrással rögzíti és feliratozza, ugyanúgy, mint egy PC-s játékot. A monitorválasztó (Beállítások › Kép és hang › Asztal – monitor) azt a monitort rögzíti, amelyiken a távoli játék ablaka látszik.

1. **Konzol beállítása**
   - *Xbox:* Beállítások › Eszközök és kapcsolatok › Távoli funkciók › **Távoli funkciók engedélyezése** (és állítsd az energiamódot Instant-On-ra, hogy ki lehessen kapcsolt állapotból is elérni).
   - *PlayStation 5:* Beállítások › Rendszer › **Remote Play** › Remote Play engedélyezése.
2. **PC-s alkalmazás**
   - *Xbox:* az Xbox alkalmazás (Microsoft Store, Windows 10/11). Jelentkezz be ugyanazzal a Microsoft-fiókkal, majd a Konzolok ikonnal (bal felül) indítsd a távoli játékot.
   - *PlayStation:* a PS Remote Play alkalmazás (playstation.com), PSN-bejelentkezéssel. Az alkalmazás beállításaiban állítsd a videóminőséget 1080p-re.
3. **rksubby beállítása:** Beállítások › Kép és hang › **„Beállítás távoli játékhoz”** gomb (Windows asztal, 60 fps, felirat-sáv a képernyő alján), és válaszd ki azt a monitort, amelyiken a távoli játék ablaka van.
   - *Két monitorral:* a távoli játék az egyiken, az rksubby a másikon.
   - *Egy monitorral:* tedd az Xbox/PS Remote Play ablakot teljes képernyőre, és hagyd bekapcsolva a felirat-sávot. A felirat a játék fölött, a képernyő alján látszik, az rksubby saját ablaka nem kerül a felvételre.
4. Indítsd a játékot a konzolon. A hang a rendszerhangból jön (WASAPI loopback), a felirat-olvasó (F6) és a cutscene-figyelő (F7) ugyanúgy működik.

**Korlátok:** a távoli játék képe tömörített, kb. 1080p / 60 fps, kicsit nagyobb késéssel és gyengébb képminőséggel, mint a capture kártyáé. 120 fps-hez és a legjobb minőséghez továbbra is capture kártya kell. Ha a rögzített kép fekete, az alkalmazás ablakát tedd a rögzített monitorra, és állítsd át teljes képernyőre.

## Kezelés

| | |
|---|---|
| **F6** | felirat-olvasó (OCR) be/ki |
| **F7** | cutscene-figyelő be/ki |
| **F9** | felvétel indítása / leállítása |
| **F10** | szünet / folytatás (a felvétel és az időzítő is megáll) |
| **F8** | felirat a képen be/ki |
| **F11** vagy dupla kattintás | teljes képernyő, **Esc**: vissza |
| **F12** | pillanatkép (PNG, a felvételek mappájának `Képek` almappájába) |
| **F5** | jel újrafelismerése |

- **Forrásgomb** (a fejlécben, a logó mellett): Automatikus / capture kártya / Windows asztal (monitoronként).

- **Élő felirat panel:** állapot, hangszint, fordító és DeepL-keret, a feliratozás indítása és leállítása.
- **Utolsó mondatok:** a magyar felirat és alatta az angol eredeti, időponttal.
- **Felvételek:** lejátszás, mappa megnyitása, **Export felirattal**, Lomtárba helyezés (megerősítés után, visszaállítható).

## Cutscene-figyelő

<p align="center"><img src="docs/rksubby_v3_hud_megjeloles.jpg" alt="rksubby V3: a HUD megjelölése a kimerevített képen a cutscene-figyelőhöz" width="100%"></p>
<p align="center"><sub>A HUD megjelölése: a kimerevített képen egérrel bekeretezed a mindig látszó elemeket.</sub></p>

1. Játék közben, amikor a HUD látszik, nyomd meg a vezérlősáv **Cutscene** gombját (F7). Első alkalommal megnyílik a kimerevített kép: **keretezd be egérrel** a mindig látszó elemeket (minitérkép, életerő, lőszer, óra), legfeljebb négyet. Jobb kattintás töröl.
2. Mentés után a program kb. **8 másodpercig tanul**: játssz tovább és mozogj. Ezalatt megtanulja, mi állandó (a térkép kerete, az ikonok) és mi változik (a térkép tartalma, az életerő hossza).
3. Innentől figyel. Ha minden megjelölt elem eltűnik, **indul a felvétel** (az előfelvétellel 5 másodperccel korábbról); ha a HUD visszajön, **leáll**, és a fájl vége a HUD visszatérésénél van elvágva.

- A jelenetek a felvételek mappájába kerülnek `…_jelenet_…mp4` néven, mellettük az `.srt` felirat.
- A HUD-mintát a program **játékprofilonként és felbontásonként** jegyzi meg, így legközelebb elég a gombot benyomni. Újrajelölés: a Cutscene gomb melletti keret ikon.
- Kézi felvétel (F9) közben a figyelő szünetel.
- Beállítások › Felvétel: az előfelvétel hossza és a legrövidebb megtartott jelenet (ennél rövidebb a Lomtárba kerül).

**Mire figyelj:** a HUD máskor is eltűnik (szünetmenü, térkép, töltőképernyő, halál, fotómód), ezeket a program az állókép és a fekete kép kiszűrésével, illetve a legrövidebb hosszal próbálja kihagyni, de nem tévedhetetlen. Ha egy játékban a HUD az átvezetők alatt is kint marad, ott nem fog indulni. Olyan elemet jelölj, ami játék közben végig látszik, és nem halványul el magától.

## Felirat-olvasó

A legtöbb játék kiírja a beszélők szövegét. A felirat-olvasó ezt az **angol feliratot** olvassa le a képről (OCR), és fordítja magyarra, ahelyett, hogy a hangból találná ki. Gyorsabb (a felirat megjelenésekor már megvan a szöveg, nem kell megvárni a mondat végét), pontosabb (a játék pontos szövege, nevekkel), és a processzoron fut, így a GPU a többi dologra marad.

**Beállítás (egyszer, játékprofilonként):**
1. Játék közben, amikor egy felirat látszik a képen, nyomd meg a vezérlősáv **kijelölő** gombját (a *Felirat-OCR* mellett). A kép kimerevedik.
2. **Húzz egy keretet a feliratsáv köré.** Szűk keret a legjobb: csak a beszélők szövege legyen benne, a HUD feliratai (célkitűzés, súgó, pontszám) ne.
3. **Próba-olvasás:** megmutatja, mit olvas le a program a keretből. Ha jó, **Mentés és olvasás**. Innentől a *Felirat-OCR* gomb (F6) be- és kikapcsolja.

**Hogyan dolgozik együtt a hangfelismeréssel:**
- Ha a képen van angol felirat, **az az elsődleges**. A hangfelismerés **másodlagos**: a felirattal lefedett beszédet kihagyja (nem is fut le), így nincs dupla felirat és nincs fölösleges GPU-munka.
- Ahol **nincs felirat** (a játék nem ír ki egy járókelőt, kikapcsolták a feliratot, vagy nincs kijelölt hely), a hangfelismerés mindent maga csinál, mint eddig.
- Ha az OCR **nem fut vagy elakad** (hiányzó csomag, nincs kép), a hangfelismerés magától átveszi.
- Ha mégis ugyanaz hallatszik és látszik, a később érkező kimarad. A leolvasott mondat a hangfelismerés és a fordítás előző-mondat kontextusába is bekerül.
- Beállítások › Felirat-olvasó: **Automatikus** (ajánlott) · **Csak a képernyőfelirat** (a hangot nem fordítja) · **Kikapcsolva** (minden a hangból).

**Amit a program magától kezel:** a félig látszó (halványodó) szöveget nem fordítja le, csak a legalább két egymás utáni olvasásban stabil sort; a kisebb olvasási hibák nem indítanak új sort; az ennél a „Állandó szöveg” időnél tovább változatlanul látszó szöveget (HUD) beszédnek sem veszi, és nem némítja miatta a hangfelismerést; a hangleírásokat (`[motorzaj]`) és a számokból álló HUD-t kihagyja. A magyar felirat addig marad kint, amíg az angol látszik (+ utóidő), és a felvétel mellé mentett `.srt`-ben a felirat tényleges megjelenési ideje szerepel.

**Mire figyelj:** az OCR csak azt tudja lefordítani, amit a játék kiír; a stilizált, nagyon díszes betűk vagy a nagyon alacsony kontraszt ronthat az olvasáson. A játékonkénti jó eredményhez a keret pontos kijelölése a legfontosabb. Az OCR-csomag (rapidocr-onnxruntime, ~15 MB, a modellek benne vannak) része a telepítőnek; fejlesztői módban a `requirements.txt` tartalmazza.

## Beállítások (fogaskerék)

- **Fordítás:** DeepL (a legjobb minőség, kulcs kell), **Lokális AI** (Ollama a saját gépeden, semmi nem megy ki), Google (ingyenes, kulcs nélkül) vagy fordítás nélkül (angol felirat).
  - A DeepL-kulcsot beillesztheted, és egy kattintással ellenőrizheted, ilyenkor a havi keretet is látod.
  - Állítható a hangnem (tegező vagy magázó) és a játékprofil szótára (glosszárium).
  - Tartalék fordító: ha a választott nem elérhető, a felirat akkor is magyar marad.
- **Beszédfelismerés:** modell (distil-large-v3 az ajánlott, a large-v3-turbo pontosabb), GPU vagy processzor, játékprofil (GTA V, GTA VI, RDR2, általános), angol előnézet, a mondat végét jelző csend hossza, automatikus indulás.
- **Felirat:** betűméret, szín, háttérdoboz, sorok száma, pozíció. OBS böngészőforrás-felirat is kérhető: `http://127.0.0.1:8765/`.
- **Felirat-olvasó:** működés (automatikus / csak képernyőfelirat / kikapcsolva), olvasási sebesség, legkisebb biztonság, a magyar felirat utóideje, az „állandó szöveg” ideje.
- **Felvétel:** mappa (alapértelmezett: `Videók\rksubby`), minőség (normál, magas, maximális), kódolás (HEVC vagy H.264), SRT mentése, a cutscene-figyelő előfelvétele és legrövidebb jelenete.
- **Kép és hang:** forrás (automatikus, capture kártya, Windows asztal), a kártya és a monitor kiválasztása, asztali fps (60 vagy 120), a képernyőn lévő felirat a felvételre is kerüljön-e, a játék hangja szóljon-e a gépen.

### DeepL-kulcs

1. Regisztrálj a DeepL API Free csomagra: <https://www.deepl.com/pro-api> (havi 500 000 karakter ingyen).
2. Másold ki a kulcsot: <https://www.deepl.com/your-account/keys>. A Free kulcs vége `:fx`.
3. Fogaskerék › Fordítás › **Beillesztés**, majd **Ellenőrzés**.

A kulcs a felhasználói mappádba kerül (`%USERPROFILE%\.rksubby\deepl_key.txt`), nem a programmappába.

### Lokális AI (Ollama)

Telepítsd az [Ollamát](https://ollama.com), majd parancssorban: `ollama pull translategemma:12b`. A fogaskerék › Fordítás oldalon válaszd a **Lokális AI**-t, és nyomd meg az **Ellenőrzés** gombot. A szöveg ilyenkor nem hagyja el a gépet.

## Hogyan működik

```
Xbox ─HDMI─> capture kártya (DirectShow, egy csatorna: kép + hang)
               │
               ├─ kép (NV12) ──> előnézet: SDL2 + Direct3D 11 a Qt-ablakban ──> felirat a képen
               ├─ kép + hang ──> NVENC (HEVC/H.264) + AAC ──> .mp4  (+ .srt a felirattal)
               ├─ kép (a kijelölt feliratsáv, másodpercenként ~4×) ─> OCR (CPU) ─> felirat-sorok ─┐
               └─ hang ──┬──> hangszóró                                                              ├─> DeepL / Lokális AI / Google ─> magyar felirat
                         └──> Silero VAD ─> faster-whisper (GPU) ─ kihagyja, amit a képernyőfelirat lefed ─┘

PC-s játék ─> Windows asztal: DXGI Desktop Duplication (kép, BGRA) + WASAPI loopback (a gép hangja)
               └─ ugyanaz, mint fent; a felirat a lejátszón (kérésre a képernyő alján is)
```

Asztali módban a kép a Windows dokumentált képernyő-rögzítőjéből jön, ugyanabból, amit az OBS „Kijelző rögzítése” használ. A játékba nem nyúl bele (nincs injektálás), így csalásvédelmet nem zavar. A színátalakítást (BGRA → YUV) az NVENC végzi a videokártyán.

**Jelfelismerés:** a kártya bármilyen kért formátumra skáláz, ezért a program a ténylegesen beérkező képet méri. A felbontást abból ismeri fel, hogy melyik módban (4K, 1440p, 1080p) van még valódi finom részlet a képben. Az fps-t a képkockák beérkezési üteméből méri: a kártya nem gyárt képkockát, így 60 Hz-es jelből 120-ra kérve is csak 60 érkezik. A felirat a tartalom ütemét sosem használja, mert egy 60 fps-es játék 120 Hz-es jelben is lehet. Jelváltáskor (az Xbox a HDMI-t újraszinkronizálja) magától újramér.

## Mért teljesítmény

RTX 3090, Ryzen 7 7800X3D, AVerMedia Live Gamer 4K (GC573), Xbox Series (2026. november):

| | |
|---|---|
| Előnézet 1080p120 jelnél | **119,9 fps** (a kártyáról 119,9 fps) |
| Windows asztal (240 Hz-es monitor) | 120 fps rögzítés és előnézet, felvétel 1920×1080 @ 120 (1788 képkocka / 14,94 s) |
| Felvétel 1080p120 (ffprobe) | HEVC 1920×1080, `r_frame_rate=120/1`, 1763 képkocka / 14,71 s, 0 eldobott |
| Processzorterhelés felvétel közben | ~2% (az egész gépre vetítve) |
| Mondat vége → magyar felirat (V2-es mérés, DeepL) | ~0,8 mp (medián) |
| Feliratozó indulása (modell a gyorsítótárban) | ~7 mp |

## Követelmények

- Windows 10 (1809+) vagy 11, 64 bites
- Capture kártya illesztőprogrammal. Az AVerMedia Live Gamer 4K (GC573) kipróbált; más DirectShow-os kártya is működhet.
- NVIDIA videokártya ajánlott (felvétel NVENC-cel, gyors felismerés, 6+ GB VRAM). Nélküle is elindul: a felvétel processzorral kódol, a felismerés lassabb.
- Fordításhoz internet (DeepL vagy Google), vagy Ollama a lokális AI-hoz

## Hibaelhárítás

**„A kártya nem nyitható meg”.** A kártyát egyszerre egy program használhatja: zárd be a RECentralt, az OBS-t és a régi rksubbyV2-t. A V3 pár másodpercenként magától újrapróbálja.

**„Nincs jel”.** Be van kapcsolva az Xbox? Jó a HDMI-kábel? Az Xbox 120 Hz-hez: Beállítások › Általános › TV és megjelenítés › Frissítési gyakoriság: 120 Hz.

**60 fps-t mutat 120 helyett.** Az Xbox csak akkor küld 120 Hz-et, ha a játék vagy a menü támogatja. Sok játék 60 Hz-re váltja a jelet, ilyenkor a felvétel is 60 fps lesz. Ha az Xbox visszavált, a program magától újramér (vagy nyomd meg az F5-öt).

**Nem jön hang / „NEM JÖN HANG”.** Szól a játék? A panel hangszintjelzőjének mozognia kell. Egy másik program is használhatja a kártyát.

**Asztali módban nem látszik a felirat a játék fölött.** Kapcsold be a felirat-sávot (Beállítások › Kép és hang). A kizárólagos teljes képernyős játékok mindent eltakarnak: állítsd a játékot **keret nélküli ablak** (borderless) módra. A felirat a felvétel mellé mentett `.srt`-ben ilyenkor is megvan.

**A felirat-olvasó nem olvas.** A vezérlősávon a „Felirat-OCR” jelzés mutatja az állapotot. „Jelöld ki a helyét”: a kijelölő gombbal jelöld be a képen a feliratsávot. „Hiba”: vidd az egeret a jelzés fölé; ha az OCR-csomag hiányzik, fejlesztői módban: `python -m pip install rapidocr-onnxruntime`. Ha értelmetlen szöveget fordít, szűkítsd a keretet, vagy emeld a legkisebb biztonságot (Beállítások › Felirat-olvasó).

**Lassú vagy hiányzó felirat.** Fogaskerék › Beszédfelismerés: GPU legyen kiválasztva. Az első indításkor a modell letöltése pár percig tart.

**DeepL-hibák.** 403: rossz a kulcs. 456: elfogyott a havi keret, ilyenkor a tartalék fordító (Lokális AI vagy Google) dolgozik.

Napló: `%USERPROFILE%\.rksubby\rksubby.log` (Fogaskerék › Névjegy › Naplómappa).

## Fejlesztőknek

```bat
uv venv --python 3.12 .venv-v3
uv pip install --python .venv-v3\Scripts\python.exe -r requirements.txt
.venv-v3\Scripts\python.exe rksubby.py
```

Tesztek: `.venv-v3\Scripts\python.exe -m unittest discover -s tests`
Telepítő építése (Inno Setup 6 kell: `winget install JRSoftware.InnoSetup`): `.venv-v3\Scripts\python.exe tools\build_v3.py`, az eredmény: `dist\rksubby_V3_Setup.exe`.

```
rksubby.py            indító
rkv3/                 V3: felület és rögzítő
  app.py              főablak, vezérlés (kártya, felvétel, feliratozó, felvételek)
  capture.py          kártyakeresés, jelfelismerés, élő kép + hang, NVENC-felvétel
  desktop.py          Windows asztal mint forrás (DXGI + WASAPI loopback)
  cutscene.py         cutscene-figyelő: HUD-felismerés, előpufferes kódoló, vezérlés
  hudmark.py          a HUD megjelölése a kimerevített képen
  subregion.py        a játék feliratának helye: kijelölés a képen + próba-olvasás
  video.py            GPU-s előnézet (SDL2/D3D11 a Qt-ablakban), felirat rajzolása
  settings.py         beállítások (fogaskerék)
  export.py           feliratos (beégetett) export
  theme.py, icons.py  kinézet
subby/                a feliratozó motor (V2-ből): VAD, faster-whisper, fordítók, feliratállapot, OBS-szerver
  subocr.py           felirat-olvasó: OCR, sorkövetés, összehangolás a hangfelismeréssel (Fusion)
profiles/             játékprofilok (nevek, glosszárium)
installer/            Inno Setup szkript, OLVASS_EL.txt
tools/                build_v3.py, make_assets.py
```

## Adatvédelem

A beszédfelismerés és a felirat-olvasó (OCR) helyben fut, a kép nem hagyja el a gépet. Csak a felismert angol szöveg megy a fordítóhoz (DeepL vagy Google). Lokális AI esetén semmi nem hagyja el a gépet. A `sub_log.tsv` a felhasználói mappában helyben tárolja a felismert mondatokat; a beállításokban kikapcsolható.

## Felhasznált projektek

[faster-whisper](https://github.com/SYSTRAN/faster-whisper) és [CTranslate2](https://github.com/OpenNMT/CTranslate2) (MIT), [Whisper](https://github.com/openai/whisper) / [distil-whisper](https://github.com/huggingface/distil-whisper) modellek, [Silero VAD](https://github.com/snakers4/silero-vad) (MIT), [FFmpeg](https://ffmpeg.org) és [PyAV](https://github.com/PyAV-Org/PyAV) (LGPL), [SDL2](https://libsdl.org) (zlib), [DXcam](https://github.com/ra1nty/DXcam) (MIT), [PyAudioWPatch](https://github.com/s0d3s/PyAudioWPatch) (MIT), [Qt for Python / PySide6](https://www.qt.io/qt-for-python) (LGPL), [RapidOCR](https://github.com/RapidAI/RapidOCR) és a PP-OCR modellek (Apache-2.0), [ONNX Runtime](https://onnxruntime.ai) (MIT), [OpenCV](https://opencv.org) (Apache-2.0), NVIDIA CUDA-könyvtárak (cuBLAS, cuDNN – NVIDIA-licenc), [DeepL API](https://www.deepl.com/pro-api), [Ollama](https://ollama.com), [Inno Setup](https://jrsoftware.org/isinfo.php).
A `teszt_angol.wav` J. F. Kennedy 1961-es beiktatási beszédéből származik (közkincs). Az Xbox a Microsoft védjegye; az rksubby független, nem hivatalos program.
