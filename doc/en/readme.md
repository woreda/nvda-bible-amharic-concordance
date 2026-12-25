# Bible (Amharic & English) — Version 2026.12.25

An NVDA add-on for convenient, screen-reader-accessible study of the Holy Scriptures in **Amharic** and **English**, with built-in offline **Strong's Exhaustive Concordance** (Hebrew & Greek), **Young's Literal Translation (YLT, 1898)**, and analytical root-occurrence cross-references.

## Credits & Attribution

- **Amharic Integration, Language Cleanup, Bug Fixes & Concordance Features:** Abate Tsegaye
- **Original NVDA Bible Add-on Developer:** Alexandr Halimon
  - Email: [halimon.alexandr@gmail.com](mailto:halimon.alexandr@gmail.com)
  - Original Repository: [GitHub — Halimon-Alexandr/nvda-bible-plugin](https://github.com/Halimon-Alexandr/nvda-bible-plugin)

### Concordance Data Sources & Licenses

All concordance data is bundled locally in `globalPlugins/bible/bibleData/concordance.db` for 100% offline use:

- **Strong's Hebrew & Greek Dictionaries (8,674 Hebrew/Aramaic + 5,523 Greek entries):** [Open Scriptures Strong's](https://github.com/openscriptures/strongs), derived from James Strong's 1890/1894 public-domain dictionaries (digital compilation licensed under CC-BY-SA).
- **Strong's-tagged King James Version (31,102 verses):** [mattatanner/kjv_strongs](https://github.com/mattatanner/kjv_strongs) (public-domain 1769 KJV text with Strong's tags).
- **Young's Literal Translation (YLT, 1898 — all 66 books):** Robert Young's public-domain literal translation via [thiagobodruk/bible](https://github.com/thiagobodruk/bible).
- **English–Amharic Dictionary Glosses:** [admas-net/dictionaries](https://github.com/admas-net/dictionaries) (CC0 1.0 Universal) and NMSU-Say Amharic–English lexical data from [geezorg/data](https://github.com/geezorg/data) (CC-BY-SA 4.0).
- **Note on Young's Analytical Concordance:** Robert Young's 1879 printed *Analytical Concordance to the Bible* is archived primarily as OCR scans on [archive.org](https://archive.org/details/analyticalconcor00inyoun) rather than a clean structured open-source database. This add-on therefore pairs **Young's Literal Translation (YLT)** with an instant offline **Analytical Root-Occurrence Index** built directly from the Strong's-tagged Bible text so you can inspect every verse where a Hebrew or Greek root appears.

---

## Key Features

- Pre-integrated **Amharic** and **English (KJV)** Bibles (all 66 books).
- **Offline Strong's & Young's Concordance (`Ctrl+Shift+S`):** View the current verse in Amharic, English (KJV), Young's Literal Translation (YLT), and KJV tagged with Strong's numbers, followed by word-by-word Hebrew (Old Testament) or Greek (New Testament) definitions, transliterations, pronunciations, derivations, KJV usages, and open-source dictionary Amharic glosses.
- **Concordance Search (`Ctrl+Shift+Y`):** Search offline by Strong's number (`H7225`, `G26`), Hebrew/Greek lemma, English keyword, Amharic keyword, or Young's Literal Translation text.
- **Analytical Root Occurrences:** Select any Hebrew or Greek word inside the Concordance dialog to list up to 500 verses where that root occurs, and jump straight to any verse (`Enter` or `Ctrl+Enter` for a new tab).
- Multiple tabs, parallel references, Bible search (including optional Gemini AI search), reading plans, verse numbering toggle, and adjustable font size.

---

## Main Window Hotkeys

**Open the Bible window:** `NVDA+X`

**Navigation:**
- **Switch between dropdown lists and text:** `Tab` / `Shift+Tab`
- **Next / previous book:** `B` / `Shift+B`
- **Next / previous chapter:** `C` / `Shift+C`
- **Next / previous translation:** `T` / `Shift+T`
- **Move 5 verses back / forward:** `PageUp` / `PageDown`
- **Move 10 verses back / forward:** `Ctrl+PageUp` / `Ctrl+PageDown`
- **Quick jump to a verse:** digits `0–9`

**Concordance & Study:**
- **Open Strong's & Young's Concordance for current verse:** `Ctrl+Shift+S`
- **Search Strong's & Young's Concordance:** `Ctrl+Shift+Y`
- **Show parallel references for current verse:** `Ctrl+Shift+L`
- **Copy current verse or selection with reference:** `Ctrl+Shift+C`

**Tab Management:**
- **New tab:** `Ctrl+T`
- **Close tab:** `Ctrl+W` (or `Ctrl+F4`)
- **Next / previous tab:** `Ctrl+Tab` / `Ctrl+Shift+Tab`
- **Go to tab 1–9:** `Ctrl+1` .. `Ctrl+9`

**View & Tools:**
- **Show / hide verse numbers:** `Ctrl+H`
- **Increase / decrease font size:** `Ctrl++` / `Ctrl+-`
- **Search in Bible:** `Ctrl+F`
- **Search on page:** `Ctrl+Shift+F` (`F3` / `Shift+F3` for next/previous)
- **Reading plans:** `Ctrl+R`
- **Go to reference:** `Ctrl+L`
- **Context menu:** `Shift+F10` or Applications key
- **Help (hotkeys):** `F1`
- **Close window:** `Esc` or `Alt+F4`

---

## Concordance Dialog Controls

- **Display language selector:** Choose between *Both (English & Amharic)*, *English only*, or *Amharic only*.
- **Strong's word selector + "Show all verses":** View all occurrences of the selected Hebrew/Greek root and press `Enter` to open a verse in the current tab (`Ctrl+Enter` for a new tab).
- **Copy All:** `Ctrl+Shift+C`
- **Search Concordance:** `Ctrl+Shift+Y`
- **Sources:** Shows data source attributions and licenses.
- **Close:** `Esc`

---

## Supported Languages

This cleaned edition supports **Amharic** (`am`) and **English** (`en`) only. All other language UI files and documentation have been removed.

*Note on automatic updates:* Automatic update checking against the original upstream repository is disabled by default so that upstream releases do not overwrite this custom Amharic & Concordance edition.

---

## License

This NVDA add-on is distributed under the **[GPL 2](https://www.gnu.org/licenses/gpl-2.0.html)** license. Bundled concordance data retains its respective open-source/public-domain licenses listed above.
