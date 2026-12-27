# ethiopic-bible — NVDA Bible Add-on (Amharic & English) with Strong's, Analytical Concordance & Amharic Bible Dictionary

An accessible [NVDA](https://www.nvaccess.org/) screen reader add-on for studying the Holy Scriptures in **Amharic** and **English (KJV)** (designed to support future additions of **Oromifa**, **Tigrigna**, and other **Amharic Bible versions**), bundled with an offline **Strong's Exhaustive Concordance** (Hebrew & Greek), a clean **Analytical Concordance Index** (built on Robert Young's analytical method: subdividing each English KJV word into every distinct Hebrew/Greek root behind it), an **Amharic Bible Dictionary** (`fasik1377`, Ge'ez letters `ሀ`–`መ`), a clean **English–Amharic lexicon** (`ahun.sqlite`), **Bookmarks & Notes**, **Dual-Language Verse Peek**, and **Amharic Book Names & Go-To Abbreviations**.

**Add-on Name:** `ethiopic-bible`  
**Version:** `2026.12.28.1`  
**Minimum NVDA Version:** `2024.1.0` | **Last Tested:** `2026.1`  
**Repository:** [woreda/nvda-bible-amharic-concordance](https://github.com/woreda/nvda-bible-amharic-concordance)

## Credits & Attribution

- **Amharic Integration, Verse Audit & Cleanup, Language Cleanup, Bug Fixes, Bookmarks, Amharic Book Names & Concordance Features:** **Abate Tsegaye** ([woreda](https://github.com/woreda))
- **Original NVDA Bible Add-on Developer:** **Alexandr Halimon** (`halimon.alexandr@gmail.com`)
  - Original Repository: [Halimon-Alexandr/nvda-bible-plugin](https://github.com/Halimon-Alexandr/nvda-bible-plugin)

## Download & Installation

1. Download **`ethiopic-bible-2026.12.28.1.nvda-addon`** from the [Releases](https://github.com/woreda/nvda-bible-amharic-concordance/releases/latest) page.
2. Open the `.nvda-addon` file to install it in NVDA, then restart NVDA.
3. Press **`NVDA+Z`** (or open **NVDA Menu → Tools → Ethiopic Bible**) to launch the Bible window. You can also customize the shortcut in **NVDA Menu → Preferences → Input Gestures → Tools**.

*(This add-on uses its own internal ID `ethiopic-bible`, Python module `globalPlugins/ethiopic_bible`, and config file `ethiopic-bible.json` — automatically migrating from legacy `bible-amharic.json` or `bible.json` if present — so your bookmarks, notes, and settings carry over cleanly.)*

## Key Features

- **Amharic & English only:** Pre-integrated 66-book Amharic Bible (with real Amharic book names like `ኦሪት ዘፍጥረት` and Amharic Go-To abbreviations like `ዘፍ 1:1`, `መዝ 23:1`, `ዮሐ 3:16`) and English KJV Bible.
- **Offline Strong's & Analytical Concordance (`Ctrl+Shift+S`):**
  - Displays the current verse in **Amharic**, **English (KJV)**, and **KJV tagged with Strong's numbers**.
  - Breaks down every **Hebrew/Aramaic** (Old Testament) or **Greek** (New Testament) word with Strong's ID, original lemma, transliteration, pronunciation, derivation, Strong's definition, KJV usage, occurrence count, **Amharic meaning** (clean `ahun.sqlite` + NMSU-Say lexicon), and matching **Amharic Bible Dictionary** theological entries (with Scripture references).
  - Step **Previous / Next Verse (`Alt+Left` / `Alt+Right`)** directly inside the Concordance dialog without closing it.
  - Switch display mode between *Both (English & Amharic)*, *English only*, or *Amharic only*.
  - Copy the verse in **Amharic + English (KJV)** with one click.
- **Analytical, Strong's & Amharic Bible Dictionary Search (`Ctrl+Shift+Y`):**
  - **Analytical Concordance mode (Young's method):** Enter any English KJV word (e.g., `love`, `world`, `hell`, `spirit`, `created`) to see **every distinct Hebrew/Greek original word** translated as that English word, ranked by count, with clean UTF-8 lemma, transliteration, literal meaning, and Amharic meaning. Press `Enter` to list **full, untruncated verses** (Amharic + English KJV) for that root, plus a full-verse detail box for smooth word-by-word reading.
  - **Strong's Lexicon mode:** Search offline by Strong's ID (`H7225`, `G26`), Hebrew/Greek lemma, English keyword, or **Amharic keyword** (e.g., `ፍቅር`).
  - **Amharic Bible Dictionary mode (`መጽሐፍ ቅዱስ መዝገበ ቃላት`):** Search 194 theological Amharic Bible Dictionary entries (Ge'ez letters `ሀ`–`መ`) with Scripture references.
  - **Display language selector:** Choose *Both (English & Amharic)*, *English only*, or *Amharic only* directly inside both the Search (`Ctrl+Shift+Y`) and Occurrences dialogs; switches live while keeping your selection.
- **Analytical Root Occurrences:**
  - Select any Hebrew or Greek word inside the Concordance dialog to list up to 500 verses where that root appears and jump straight to any verse (`Enter` or `Ctrl+Enter` for a new tab).
- **Dual-Language Verse Peek (`Ctrl+D`) & Bilingual Copy (`Ctrl+Shift+E`):**
  - Press `Ctrl+D` to immediately hear the current verse in the *other* language without switching translations.
  - Press `Ctrl+Shift+E` to copy the current verse in both Amharic and English (KJV).
- **Bookmarks & Personal Verse Notes (`Ctrl+B` / `Ctrl+Shift+B`):**
  - Press `Ctrl+B` to bookmark or unbookmark the current verse.
  - Press `Ctrl+Shift+B` to open the Bookmarks & Notes manager to read/edit notes, jump to saved verses, delete entries, or export everything to a `.txt` file.
- **Reading History (`Alt+Left` / `Alt+Right`):**
  - Step backward and forward through recently visited references.
- **Automatic & Manual Updates from GitHub:**
  - Enabled by default, checking `woreda/nvda-bible-amharic-concordance/releases/latest`. Also accessible anytime via **Help → Check for updates** or **Settings → Bible → Check for updates now**.
- **Full Scripture Navigation:**
  - Multi-tab reading, book/chapter/translation switching, quick verse jump (`0–9`), parallel references (`Ctrl+Shift+L`), Bible search (`Ctrl+F`, with optional Gemini AI search), reading plans (`Ctrl+R`), verse numbering toggle (`Ctrl+H`), and adjustable font size (`Ctrl++` / `Ctrl+-`).

## Main Hotkeys

| Action | Shortcut |
| --- | --- |
| Open Ethiopic Bible window | `NVDA+Z` (or NVDA Menu → Tools → Ethiopic Bible) |
| Strong's & Analytical Concordance (current verse) | `Ctrl+Shift+S` |
| Search Concordance | `Ctrl+Shift+Y` |
| Speak current verse in the other language | `Ctrl+D` |
| Copy current verse in both Amharic & English | `Ctrl+Shift+E` |
| Add / remove bookmark | `Ctrl+B` |
| Open Bookmarks & Notes manager | `Ctrl+Shift+B` |
| Back / forward in reading history | `Alt+Left` / `Alt+Right` |
| Parallel references | `Ctrl+Shift+L` |
| Copy verse/selection with reference | `Ctrl+Shift+C` |
| Next / previous book | `B` / `Shift+B` |
| Next / previous chapter | `C` / `Shift+C` |
| Next / previous translation (`Amharic Bible` / `KJV`) | `T` / `Shift+T` |
| Jump 5 / 10 verses | `PageUp`/`PageDown` / `Ctrl+PageUp`/`Ctrl+PageDown` |
| Quick jump to verse number | Digits `0–9` |
| Search in Bible / Search on page | `Ctrl+F` / `Ctrl+Shift+F` (`F3` / `Shift+F3`) |
| Go to reference (Amharic or English abbreviations) | `Ctrl+L` |
| Reading plans | `Ctrl+R` |
| New tab / Close tab / Switch tab | `Ctrl+T` / `Ctrl+W` / `Ctrl+Tab` or `Ctrl+1..9` |
| Show/hide verse numbers | `Ctrl+H` |
| Font size up / down | `Ctrl++` / `Ctrl+-` |
| Help / Close | `F1` / `Esc` or `Alt+F4` |

## What's New in `2026.12.28.1`

- **Display language choice in `Ctrl+Shift+Y` Search & Occurrences:** Added a **Display language** dropdown (**Both (English & Amharic)**, **English only**, **Amharic only**) to both `ConcordanceSearchDialog` (`Ctrl+Shift+Y`) and `OccurrencesDialog`. Changing the selection immediately updates the results list, detail box, summary, and full-verse reading box without needing to re-run the search, and carries your chosen language automatically into the Occurrences dialog.
- **Fixed duplicate Amharic Colossians 1:15–16 text:** Merged the repeated verse text into a single combined entry **`15-16`** in `51. Colossians.json` instead of duplicating it across `15` and `16`. Updated `settings.py` and `bible_viewer.py` (`_parse_verse_key_range`, `_lookup_verse_in_chapter`) so combined verse ranges work cleanly across display, cursor/line navigation, verse announcements (even with verse numbers hidden), copying, reference validation, Concordance lookups, Dual-Language Verse Peek, and Reading Plans.

## What's New in `2026.12.28`

- **Renamed add-on to `ethiopic-bible`** (`manifest.ini`, package `ethiopic-bible-2026.12.28.nvda-addon`, Python folder `globalPlugins/ethiopic_bible`, config `ethiopic-bible.json` with automatic migration from `bible-amharic.json` and `bible.json`, Tools menu item **Ethiopic Bible**, Input Gestures description **Open Ethiopic Bible window**, Settings panel **Ethiopic Bible**). Preparing the foundation to add Oromifa, Tigrigna, and additional Amharic Bible versions in future releases. GitHub repository name remains `woreda/nvda-bible-amharic-concordance`.
- **Full-verse occurrence display in `Ctrl+Shift+Y`:** Removed the 90-character truncation in `OccurrencesDialog` so every matching verse displays its **complete Amharic and English (KJV) text**, and added a dedicated multiline **Full verse text** reading box below the list for smooth NVDA word-by-word navigation. Also removed harsh mid-word truncation of Amharic meanings and Strong's definitions in the search results list.
- **Replaced `Amharic gloss (dictionary)` with Amharic Bible Dictionary & clean lexicon:**
  - Bundled the open-source **Amharic Bible Dictionary** ([`fasik1377/Amharic-Bible-Dictionary-phase1`](https://github.com/fasik1377/Amharic-Bible-Dictionary-phase1), 194 unique theological definitions with Scripture references, Ge'ez letters `ሀ`–`መ`) — searchable directly via a new scope in `Ctrl+Shift+Y` and surfaced automatically alongside matching Strong's entries.
  - Replaced the OCR-noisy `admas-net` dictionary with the clean [`hileamlakB/amharic-dictionary-database`](https://github.com/hileamlakB/amharic-dictionary-database) (`ahun.sqlite`, 11,620 entries) + NMSU-Say gap-fill (20,837 total entries), raising Strong's Amharic coverage from **77.6% to 82.5% (11,713 / 14,197 entries)** with clean definitions (e.g., `create` → `ፈጠረ`, `grace` → `ጸጋ`, `faith` → `እምነት`, `love` → `ፍቅር`).
  - Renamed the display label from `Amharic gloss (dictionary)` to **`Amharic meaning`** (with **`Amharic Bible Dictionary`** shown when a theological entry matches).

## What's New in `2026.12.27`

- **Replaced `sqlite3` with NVDA-native JSON+gzip concordance backend:** NVDA 2026.1 does not bundle `sqlite3` in `library.zip` (which caused `ModuleNotFoundError: No module named 'sqlite3'`). Converted the concordance data to pure `gzip`+`json` files (`bibleData/concordance/`), reducing concordance size from 19.06 MB down to **3.78 MB** (and the entire `.nvda-addon` package to **~7.9 MB**!).
- **Fixed plugin failing to load in clean NVDA installs (critical bug):** Removed the external `requests` dependency from `settings.py` and `update_manager.py` and replaced it with Python's built-in `urllib.request` so the add-on loads cleanly on NVDA 2024.1–2026.1 without any missing module error.
- **Changed default hotkey to `NVDA+Z`** (avoiding conflict with NVDA's `NVDA+X` shortcut).
- **Moved shortcut into NVDA's `Tools` category in Input Gestures** as **Open Bible Amharic window** (searchable by `bible` or `amharic`).
- **Added `Bible Amharic` launcher to NVDA's Tools menu** (`NVDA Menu → Tools → Bible Amharic`).

## What's New in `2026.12.26`

- **Replaced Young's Literal Translation (YLT) with a true Analytical Concordance Index (Young's method):** Removed YLT from `concordance.db` (reducing size from 22.21 MB to **19.06 MB**!) and added `analytical_map` with **38,938 English word → distinct Hebrew/Greek root mappings** (e.g. `love` → `G26 ἀγάπη x85`, `H157 אָהַב x74`, `G25 ἀγαπάω x72`, `H160 אַהֲבָה x32`, `G5368 φιλέω x10`).
- **Renamed add-on to `bible-amharic`** (`manifest.ini`, package `bible-amharic-2026.12.26.nvda-addon`, Python folder `globalPlugins/bible_amharic`, config `bible-amharic.json` with auto-migration from `bible.json`, and updater temp file). GitHub repository name remains `woreda/nvda-bible-amharic-concordance`.
- **NVDA `2026.1` compatibility:** Updated `lastTestedNVDAVersion` to `2026.1`.
- **Updates enabled from this repo:** Switched updater endpoint to `woreda/nvda-bible-amharic-concordance/releases/latest`, enabled auto-check by default, hardened download/cleanup handling, and added manual **Check for updates** controls in Help menu and Settings.
- **Amharic Book Names & Go-To Abbreviations:** Added all 66 standard Amharic book names (`amharic_book_names.json`) and bilingual Amharic + English Go-To abbreviations (`book_abbreviations.json`, e.g., `ዘፍ 1:1`, `መዝ 23:1`, `ዮሐ 3:16`). Clean display name `Amharic Bible`.
- **Amharic Bible Text Cleanup:** Removed all 42 trailing footnote letters, leaked `q`/`q2` footnotes (Genesis 15:14, 32:32), HTML `<br` tag (Micah 6:16), ASCII `<<`/`>>` quotes (replaced with `«`/`»`), SERA/PowerGeez Latin OCR leaks (Genesis 32 & 41, Isaiah 19, Jeremiah, Ezekiel, Hosea, Joel, Proverbs, 1 Kings, 1 Corinthians), `[see v2]` placeholders (Exodus 10:1, 33:1, Isaiah 10:1), and extra spaces — **0 Latin/HTML/replacement-character artifacts remain** across all 31,085 Amharic verses!
- **New Study Features:**
  - **Bookmarks & Personal Verse Notes** (`Ctrl+B` / `Ctrl+Shift+B`) with UTF-8 storage and `.txt` export.
  - **Dual-Language Verse Peek** (`Ctrl+D`) and **Bilingual Copy** (`Ctrl+Shift+E`).
  - **Reading History Back/Forward** (`Alt+Left` / `Alt+Right`).
  - **Previous / Next Verse stepping** (`Alt+Left` / `Alt+Right`) and **Copy Verse (AM+EN)** inside the Concordance dialog.

## What Was Improved in `2026.12.25`

- **Amharic Bible Verse Audit & Repair:** Audited all 31,102 verses against KJV; repaired **734 missing, blank, or shifted verses** (719 from [`biniama/ethiopic-bible-data`](https://github.com/biniama/ethiopic-bible-data) and 15 from [`wordproject.org`](https://www.wordproject.org/bibles/am/)), bringing non-empty verses from `30,362` to **`31,085 / 31,102`** (`0` missing keys; remaining 17 blank entries correspond to standard Hebrew/Amharic versification differences already present in adjacent verses/chapters).
- **Offline Concordance Data (`bibleData/concordance/`, 3.99 MB compressed JSON+gzip — zero external dependencies):**
  - 8,674 Hebrew/Aramaic + 5,523 Greek Strong's entries
  - 31,102 Strong's-tagged KJV verses
  - 38,938 analytical `(English word → distinct Hebrew/Greek root)` mappings
  - 313,580 verse-level root occurrences
  - 194 unique Amharic Bible Dictionary entries (`ሀ`–`መ`, with Scripture references)
  - 20,837 English–Amharic lexicon headwords (matching 11,713 / 14,197 Strong's entries = 82.5%)
- **Language Cleanup:** Removed `bg`, `cs`, `pl`, `pt_BR`, `ru`, `uk` locales and docs; added `locale/am`, `doc/am/`, and `doc/style.css`; renamed `GlobalPlugins/` → `globalPlugins/`.
- **Bug Fixes & Stability:** Fixed plugin `terminate()` cleanup, `wx.PyDeadObjectError` compatibility, thread-safe download progress dialogs, non-blocking startup, tuple-based version comparison, missing `ReadingPlanManagerDialog` crash, `UnboundLocalError` bugs (`conn`, `abbreviations`), `winsound.Beep` on GUI thread, and `ReadingPlanPanel` cursor offset double-counting.

## Data Sources & Licenses

- **Add-on Code:** [GPL 2](https://www.gnu.org/licenses/gpl-2.0.html) (original codebase by Alexandr Halimon).
- **Strong's Hebrew & Greek Dictionaries:** [Open Scriptures Strong's](https://github.com/openscriptures/strongs) (James Strong 1890/1894, Public Domain; digital compilation CC-BY-SA).
- **Strong's-tagged KJV (1769):** [mattatanner/kjv_strongs](https://github.com/mattatanner/kjv_strongs) (Public Domain text).
- **Amharic Bible Dictionary:** [fasik1377/Amharic-Bible-Dictionary-phase1](https://github.com/fasik1377/Amharic-Bible-Dictionary-phase1) (194 theological entries with Scripture references, Ge'ez letters `ሀ`–`መ`).
- **English–Amharic Lexicon:** [hileamlakB/amharic-dictionary-database](https://github.com/hileamlakB/amharic-dictionary-database) (`ahun.sqlite`, 11,620 clean entries) with NMSU-Say gap-fill from [geezorg/data](https://github.com/geezorg/data) (CC-BY-SA 4.0).
- **Amharic Bible Repairs:** [biniama/ethiopic-bible-data](https://github.com/biniama/ethiopic-bible-data) and [WordProject Amharic Bible](https://www.wordproject.org/bibles/am/).
- **Why Young's Analytical Index Instead of Raw 1879 OCR:** We inspected all public-domain copies of Robert Young's *Analytical Concordance to the Bible* on Internet Archive (`analyticalconcor00inyoun`, `analyticalconco00youn`, `analyticalconcor00youn_0`, `bwb_T3-CBR-568`). Every scan's OCR garbles Hebrew/Greek lemmas (`MiT^n`, `&y&`, `amya`) and verse numbers (`1 7.`, `2o.`, `63. ib`), making raw OCR unusable for screen-reader users. Instead, we built a **clean, verified Analytical Concordance index** following Young's exact analytical method from KJV+Strong's tagged verses and Open Scriptures Hebrew/Greek dictionaries.

## Full Documentation

- [English User Guide](doc/en/readme.md)
- [Amharic User Guide (የአማርኛ መመሪያ)](doc/am/readme.md)
