# ethiopic-bible (Amharic & English) — Version 2026.12.28.1

An NVDA add-on (`ethiopic-bible`) for accessible study of the Holy Scriptures in **Amharic** and **English (KJV)** (built with future support for Oromifa, Tigrigna, and additional Amharic versions in mind), with built-in offline **Strong's Exhaustive Concordance** (Hebrew & Greek), a clean **Analytical Concordance Index** (Young's method: English words subdivided by distinct Hebrew/Greek roots), an **Amharic Bible Dictionary** (`ሀ`–`መ`), **full-verse occurrence display**, **Bookmarks & Notes**, **Dual-Language Verse Peek**, and **Amharic Book Names & Abbreviations**.

**Minimum NVDA:** `2024.1.0` | **Last Tested:** `2026.1`

## Credits & Attribution

- **Amharic Integration, Verse Audit & Cleanup, Language Cleanup, Bug Fixes, Bookmarks & Concordance Features:** Abate Tsegaye
- **Original NVDA Bible Add-on Developer:** Alexandr Halimon
  - Email: [halimon.alexandr@gmail.com](mailto:halimon.alexandr@gmail.com)
  - Original Repository: [GitHub — Halimon-Alexandr/nvda-bible-plugin](https://github.com/Halimon-Alexandr/nvda-bible-plugin)
- **This Edition's Repository:** [GitHub — woreda/nvda-bible-amharic-concordance](https://github.com/woreda/nvda-bible-amharic-concordance)

### Concordance Data Sources & Licenses

All concordance data is bundled locally in `globalPlugins/ethiopic_bible/bibleData/concordance/` (pure compressed JSON, zero external dependencies) for 100% offline use:

- **Strong's Hebrew & Greek Dictionaries (8,674 Hebrew/Aramaic + 5,523 Greek entries):** [Open Scriptures Strong's](https://github.com/openscriptures/strongs) (James Strong 1890/1894, Public Domain; CC-BY-SA).
- **Strong's-tagged King James Version (31,102 verses):** [mattatanner/kjv_strongs](https://github.com/mattatanner/kjv_strongs) (Public Domain 1769 KJV text).
- **Analytical Concordance Index (38,938 English word → distinct Hebrew/Greek root mappings):** Clean, verified analytical index following Robert Young's method, compiled from KJV+Strong's and Open Scriptures lexicons (replaces YLT; raw 1879 Archive.org OCR scans have heavily garbled Hebrew/Greek text unsuitable for screen readers).
- **Amharic Bible Dictionary (194 entries, Ge'ez letters `ሀ`–`መ`):** [fasik1377/Amharic-Bible-Dictionary-phase1](https://github.com/fasik1377/Amharic-Bible-Dictionary-phase1) (theological definitions with Scripture references).
- **English–Amharic Lexicon (20,837 entries):** [hileamlakB/amharic-dictionary-database](https://github.com/hileamlakB/amharic-dictionary-database) (`ahun.sqlite`, clean primary lexicon) with NMSU-Say gap-fill from [geezorg/data](https://github.com/geezorg/data) (CC-BY-SA 4.0).
- **Amharic Bible Verse Repairs:** [biniama/ethiopic-bible-data](https://github.com/biniama/ethiopic-bible-data) and [WordProject Amharic Bible](https://www.wordproject.org/bibles/am/).

---

## Main Window Hotkeys

**Open the Ethiopic Bible window:** `NVDA+Z` (or **NVDA Menu → Tools → Ethiopic Bible**). Customizable under **Input Gestures → Tools**.

**Navigation:**
- **Switch between dropdown lists and text:** `Tab` / `Shift+Tab`
- **Next / previous book:** `B` / `Shift+B`
- **Next / previous chapter:** `C` / `Shift+C`
- **Next / previous translation (`Amharic Bible` / `KJV`):** `T` / `Shift+T`
- **Back / forward in reading history:** `Alt+Left` / `Alt+Right`
- **Move 5 / 10 verses:** `PageUp`/`PageDown` / `Ctrl+PageUp`/`Ctrl+PageDown`
- **Quick jump to a verse:** digits `0–9`
- **Go to reference (Amharic or English abbreviations, e.g. `ዘፍ 1:1`, `ዮሐ 3:16`, `jn 3:16`):** `Ctrl+L`

**Concordance & Study:**
- **Open Strong's & Analytical Concordance for current verse:** `Ctrl+Shift+S`
- **Search Analytical & Strong's Concordance (with Display language selector: Both / English only / Amharic only):** `Ctrl+Shift+Y`
- **Speak current verse in the other language (without switching):** `Ctrl+D`
- **Copy current verse in both Amharic & English (KJV):** `Ctrl+Shift+E`
- **Add / remove bookmark:** `Ctrl+B`
- **Open Bookmarks & Notes manager (with `.txt` export):** `Ctrl+Shift+B`
- **Show parallel references:** `Ctrl+Shift+L`
- **Copy verse or selection with reference:** `Ctrl+Shift+C`

**Tab Management:**
- **New tab / Close tab:** `Ctrl+T` / `Ctrl+W` (or `Ctrl+F4`)
- **Next / previous tab:** `Ctrl+Tab` / `Ctrl+Shift+Tab`
- **Go to tab 1–9:** `Ctrl+1` .. `Ctrl+9`

**View, Tools & Updates:**
- **Show / hide verse numbers:** `Ctrl+H`
- **Increase / decrease font size:** `Ctrl++` / `Ctrl+-`
- **Search in Bible / on page:** `Ctrl+F` / `Ctrl+Shift+F` (`F3` / `Shift+F3`)
- **Reading plans:** `Ctrl+R`
- **Check for updates:** **Help → Check for updates** or **Settings → Ethiopic Bible → Check for updates now**
- **Help / Close:** `F1` / `Esc` or `Alt+F4`

---

## Concordance Dialog Controls

- **Display language selector:** *Both (English & Amharic)*, *English only*, or *Amharic only*.
- **Previous / Next Verse:** `Alt+Left` / `Alt+Right` (steps across chapters too).
- **Strong's word selector + "Show all verses":** List up to 500 verses where the root occurs with the **full, untruncated verse text** (Amharic and English KJV) plus a dedicated reading box (`Enter` to open, `Ctrl+Enter` for new tab).
- **Copy Verse (AM+EN):** Copies Amharic + English (KJV) for the current verse.
- **Copy All:** `Ctrl+Shift+C`
- **Search Concordance:** `Ctrl+Shift+Y`
- **Sources / Close:** `Sources` button / `Esc`

---

## Supported Languages & Updates

This edition (`ethiopic-bible`) currently supports **Amharic** (`am`) and **English** (`en`), with plans to add **Oromifa**, **Tigrigna**, and additional Amharic versions in the future. Automatic update checking is **enabled by default** and checks the latest GitHub Release at `woreda/nvda-bible-amharic-concordance`.

## License

Distributed under the **[GPL 2](https://www.gnu.org/licenses/gpl-2.0.html)** license. Bundled concordance data retains its respective open-source/public-domain licenses listed above.
