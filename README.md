# NVDA Bible Add-on — Amharic & English with Strong's & Young's Concordance

An accessible [NVDA](https://www.nvaccess.org/) screen reader add-on for studying the Holy Scriptures in **Amharic** and **English (KJV)**, bundled with an offline **Strong's Exhaustive Concordance** (Hebrew & Greek), **Young's Literal Translation (YLT, 1898)**, and an **Analytical Root-Occurrence Index**.

**Version:** `2026.12.25`  
**Minimum NVDA Version:** `2024.1.0` | **Last Tested:** `2025.3.2`

## Credits & Attribution

- **Amharic Integration, Verse Audit & Patching, Language Cleanup, Bug Fixes & Concordance Features:** **Abate Tsegaye** ([woreda](https://github.com/woreda))
- **Original NVDA Bible Add-on Developer:** **Alexandr Halimon** (`halimon.alexandr@gmail.com`)
  - Original Repository: [Halimon-Alexandr/nvda-bible-plugin](https://github.com/Halimon-Alexandr/nvda-bible-plugin)

## Download & Installation

1. Download **`bible-2026.12.25.nvda-addon`** from the [Releases](https://github.com/woreda/nvda-bible-amharic-concordance/releases/latest) page.
2. Open the `.nvda-addon` file to install it in NVDA, then restart NVDA.
3. Press **`NVDA+X`** to open the Bible window.

## Key Features

- **Amharic & English only:** Pre-integrated 66-book Amharic Bible and English KJV Bible. All other language UI files and help documentation have been removed, and Amharic UI translations (`locale/am`) and documentation (`doc/am`) have been added.
- **Offline Strong's & Young's Concordance (`Ctrl+Shift+S`):**
  - Displays the current verse in **Amharic**, **English (KJV)**, **Young's Literal Translation (YLT, 1898)**, and **KJV tagged with Strong's numbers**.
  - Breaks down every **Hebrew/Aramaic** (Old Testament) or **Greek** (New Testament) word with Strong's ID, original lemma, transliteration, pronunciation, derivation, Strong's definition, KJV usage, occurrence count, and open-source **English–Amharic dictionary glosses**.
  - Switch display mode between *Both (English & Amharic)*, *English only*, or *Amharic only*.
- **Concordance Search (`Ctrl+Shift+Y`):**
  - Search offline by Strong's ID (`H7225`, `G26`), Hebrew/Greek lemma, English keyword, **Amharic keyword** (e.g., `ፍቅር`), or **Young's Literal Translation** text.
- **Analytical Root Occurrences:**
  - Select any Hebrew or Greek word inside the Concordance dialog to list up to 500 verses where that root appears and jump straight to any verse (`Enter` or `Ctrl+Enter` for a new tab).
- **Scripture Navigation & Study Tools:**
  - Multi-tab reading, book/chapter/translation switching, verse jump (`0–9`), parallel references (`Ctrl+Shift+L`), copy verse with reference (`Ctrl+Shift+C`), Bible search (`Ctrl+F`, with optional Gemini AI search), reading plans (`Ctrl+R`), verse numbering toggle (`Ctrl+H`), and adjustable font size (`Ctrl++` / `Ctrl+-`).

## Main Hotkeys

| Action | Shortcut |
| --- | --- |
| Open Bible window | `NVDA+X` |
| Strong's & Young's Concordance (current verse) | `Ctrl+Shift+S` |
| Search Concordance | `Ctrl+Shift+Y` |
| Parallel references | `Ctrl+Shift+L` |
| Copy verse/selection with reference | `Ctrl+Shift+C` |
| Next / previous book | `B` / `Shift+B` |
| Next / previous chapter | `C` / `Shift+C` |
| Next / previous translation (Amharic / English) | `T` / `Shift+T` |
| Jump 5 / 10 verses | `PageUp`/`PageDown` / `Ctrl+PageUp`/`Ctrl+PageDown` |
| Quick jump to verse number | Digits `0–9` |
| Search in Bible / Search on page | `Ctrl+F` / `Ctrl+Shift+F` (`F3` / `Shift+F3`) |
| Go to reference | `Ctrl+L` |
| Reading plans | `Ctrl+R` |
| New tab / Close tab / Switch tab | `Ctrl+T` / `Ctrl+W` / `Ctrl+Tab` or `Ctrl+1..9` |
| Show/hide verse numbers | `Ctrl+H` |
| Font size up / down | `Ctrl++` / `Ctrl+-` |
| Help / Close | `F1` / `Esc` or `Alt+F4` |

## What's Improved in `2026.12.25`

- **Amharic Bible Verse Audit & Repair:** Audited all 31,102 verses against KJV; repaired **734 missing, blank, or shifted verses** (719 from [`biniama/ethiopic-bible-data`](https://github.com/biniama/ethiopic-bible-data) and 15 from [`wordproject.org`](https://www.wordproject.org/bibles/am/), including Genesis 14:23–24, Exodus 34:26–35, Ezra 10:38, Song of Solomon 6:13, and Jeremiah 36:32), bringing non-empty verses from `30,362` to **`31,085 / 31,102`** (`0` missing keys; the remaining 17 blank entries correspond to standard Hebrew/Amharic versification differences already present in adjacent verses/chapters such as Job 41, Hosea 1:10–11, Hosea 11:12, and 2 Kings 11:21).
- **Offline Concordance Database (`concordance.db`, 22.21 MB):**
  - 8,674 Hebrew/Aramaic + 5,523 Greek Strong's entries
  - 31,102 Strong's-tagged KJV verses
  - 31,102 Young's Literal Translation (1898) verses
  - 313,580 verse-level root occurrences
  - 17,897 English–Amharic dictionary headwords (matching 11,011 / 14,197 Strong's entries = 77.6%)
- **Language Cleanup:** Removed `bg`, `cs`, `pl`, `pt_BR`, `ru`, `uk` locales and docs; added `locale/am` (`nvda.po` / `nvda.mo` / `manifest.ini`), `doc/am/`, and `doc/style.css`; renamed `GlobalPlugins/` → `globalPlugins/`.
- **Bug Fixes & Stability:** Fixed plugin `terminate()` cleanup, `wx.PyDeadObjectError` compatibility, thread-safe download progress dialogs, non-blocking startup (removed synchronous GitHub requests from `Settings.__init__`), numeric tuple version comparison, missing `ReadingPlanManagerDialog` crash, `UnboundLocalError` bugs (`conn`, `abbreviations`), `winsound.Beep` on GUI thread, `ReadingPlanPanel` cursor offset double-counting, and disabled upstream auto-updates by default.

## Data Sources & Licenses

- **Add-on Code:** [GPL 2](https://www.gnu.org/licenses/gpl-2.0.html) (original codebase by Alexandr Halimon).
- **Strong's Hebrew & Greek Dictionaries:** [Open Scriptures Strong's](https://github.com/openscriptures/strongs) (James Strong 1890/1894, Public Domain; digital compilation CC-BY-SA).
- **Strong's-tagged KJV (1769):** [mattatanner/kjv_strongs](https://github.com/mattatanner/kjv_strongs) (Public Domain text).
- **Young's Literal Translation (YLT, 1898):** Robert Young (Public Domain, via [thiagobodruk/bible](https://github.com/thiagobodruk/bible)).
- **English–Amharic Dictionary Glosses:** [admas-net/dictionaries](https://github.com/admas-net/dictionaries) (CC0 1.0 Universal) and NMSU-Say from [geezorg/data](https://github.com/geezorg/data) (CC-BY-SA 4.0).
- **Amharic Bible Repairs:** [biniama/ethiopic-bible-data](https://github.com/biniama/ethiopic-bible-data) and [WordProject Amharic Bible](https://www.wordproject.org/bibles/am/).
- **Note on Young's Analytical Concordance:** Robert Young's 1879 printed *Analytical Concordance to the Bible* is archived online primarily as OCR scans ([archive.org](https://archive.org/details/analyticalconcor00inyoun)) rather than a clean structured database. This add-on therefore pairs **Young's Literal Translation (YLT)** with an instant **Strong's-based Analytical Root-Occurrence Index**.

## Full Documentation

- [English User Guide](doc/en/readme.md)
- [Amharic User Guide (የአማርኛ መመሪያ)](doc/am/readme.md)
