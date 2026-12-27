# ethiopic-bible (አማርኛና እንግሊዝኛ) — እትም 2026.12.28.1

ይህ የNVDA ተጨማሪ (`ethiopic-bible`) ቅዱሳት መጻሕፍትን በ**አማርኛ** እና በ**እንግሊዝኛ (KJV)** (ወደፊት **ኦሮምኛ**፣ **ትግርኛ** እና ሌሎች የአማርኛ ትርጉሞችን ለመጨመር በተዘጋጀ መልኩ) በቀላሉ ለማንበብና ለማጥናት የተዘጋጀ ሲሆን፣ ከመስመር ውጭ የሚሠራ **የስትሮንግ ኮንኮርዳንስ** (ዕብራይስጥና ግሪክ)፣ በያንግ ዘዴ የተዘጋጀ **አናሊቲካል ኮንኮርዳንስ**፣ **የአማርኛ መጽሐፍ ቅዱስ መዝገበ ቃላት** (`ሀ`–`መ`)፣ **ሙሉ የቁጥር ማሳያ**፣ **ዕልባቶችና ማስታወሻዎች**፣ **የሁለት ቋንቋ ፈጣን እይታ** እና **የአማርኛ መጽሐፍ ስሞችና አህጽሮተ ቃላትን** (`ዘፍ 1:1`, `መዝ 23:1`, `ዮሐ 3:16`) ያካትታል።

**ዝቅተኛ NVDA:** `2024.1.0` | **የመጨረሻ ፍተሻ:** `2026.1`

## ምስጋናና ባለቤትነት

- **የአማርኛ ውህደት፣ የቁጥር ፍተሻና ማጽዳት፣ የስህተት እርማት፣ ዕልባቶች እና የኮንኮርዳንስ ባህሪያት:** Abate Tsegaye
- **የመጀመሪያው የNVDA መጽሐፍ ቅዱስ ተጨማሪ አበልጻጊ:** Alexandr Halimon
  - ኢሜይል: [halimon.alexandr@gmail.com](mailto:halimon.alexandr@gmail.com)
  - የመጀመሪያው ማከማቻ: [GitHub — Halimon-Alexandr/nvda-bible-plugin](https://github.com/Halimon-Alexandr/nvda-bible-plugin)
- **የዚህ እትም ማከማቻ:** [GitHub — woreda/nvda-bible-amharic-concordance](https://github.com/woreda/nvda-bible-amharic-concordance)

### የኮንኮርዳንስ መረጃ ምንጮች

ሁሉም የኮንኮርዳንስ መረጃ በ `globalPlugins/ethiopic_bible/bibleData/concordance/` ውስጥ ተካትቷል፦

- **የስትሮንግ የዕብራይስጥና የግሪክ መዝገበ ቃላት (8,674 + 5,523 ቃላት):** [Open Scriptures Strong's](https://github.com/openscriptures/strongs) (CC-BY-SA)።
- **በስትሮንግ ቁጥሮች የተመዘገበ KJV (31,102 ቁጥሮች):** [mattatanner/kjv_strongs](https://github.com/mattatanner/kjv_strongs)።
- **አናሊቲካል ኮንኮርዳንስ (በያንግ ዘዴ — 38,938 የእንግሊዝኛ ቃል → ዕብራይስጥ/ግሪክ ስርወ-ቃላት ማገናዘቢያ):** የYLT ትርጉም ተወግዶ በንጹሕ አናሊቲካል ኮንኮርዳንስ ተተክቷል።
- **የአማርኛ መጽሐፍ ቅዱስ መዝገበ ቃላት (194 ቃላት፣ ሀ–መ):** [fasik1377/Amharic-Bible-Dictionary-phase1](https://github.com/fasik1377/Amharic-Bible-Dictionary-phase1) (ከመጽሐፍ ቅዱስ ማጣቀሻዎች ጋር)።
- **የእንግሊዝኛ–አማርኛ መዝገበ ቃላት (20,837 ቃላት):** [hileamlakB/amharic-dictionary-database](https://github.com/hileamlakB/amharic-dictionary-database) (`ahun.sqlite`) እና [geezorg/data](https://github.com/geezorg/data) NMSU-Say (CC-BY-SA 4.0)።
- **የአማርኛ መጽሐፍ ቅዱስ እርማት:** [biniama/ethiopic-bible-data](https://github.com/biniama/ethiopic-bible-data) እና [WordProject](https://www.wordproject.org/bibles/am/)።

---

## ዋና መስኮት አቋራጭ ቁልፎች

- **መጽሐፍ ቅዱስን ለመክፈት:** `NVDA+Z` (ወይም **NVDA ምናሌ → Tools → Ethiopic Bible**፤ በInput Gestures ውስጥ በ**Tools** ምድብ ይገኛል)
- **የስትሮንግ እና አናሊቲካል ኮንኮርዳንስ:** `Ctrl+Shift+S` (በውስጡ `Alt+Left`/`Alt+Right` ለቀዳሚ/ቀጣይ ቁጥር)
- **የኮንኮርዳንስ እና የአማርኛ መጽሐፍ ቅዱስ መዝገበ ቃላት ፍለጋ (ሙሉ ቁጥር ማሳያ እና የቋንቋ ምርጫ — ሁለቱም / እንግሊዝኛ / አማርኛ):** `Ctrl+Shift+Y`
- **ቁጥሩን በሌላኛው ቋንቋ ለመስማት:** `Ctrl+D`
- **ቁጥሩን በአማርኛና በእንግሊዝኛ ለመቅዳት:** `Ctrl+Shift+E`
- **ዕልባት መጨመር / ማስወገድ:** `Ctrl+B`
- **ዕልባቶችና ማስታወሻዎች መስኮት:** `Ctrl+Shift+B`
- **ወደ ኋላ / ወደ ፊት (ታሪክ):** `Alt+Left` / `Alt+Right`
- **ተጓዳኝ ቁጥሮች:** `Ctrl+Shift+L`
- **ቁጥሩን ከማጣቀሻ ጋር ለመቅዳት:** `Ctrl+Shift+C`
- **ቀጣይ / ያለፈ መጽሐፍ / ምዕራፍ / ትርጉም:** `B`/`Shift+B` | `C`/`Shift+C` | `T`/`Shift+T`
- **5 / 10 ቁጥር መዝለል:** `PageUp`/`PageDown` | `Ctrl+PageUp`/`Ctrl+PageDown`
- **ወደ ቁጥር በቀጥታ:** `0–9`
- **ወደ ማጣቀሻ (በአማርኛ ወይም በእንግሊዝኛ):** `Ctrl+L`
- **በመጽሐፍ ቅዱስ / በገጹ ላይ ፍለጋ:** `Ctrl+F` / `Ctrl+Shift+F` (`F3` / `Shift+F3`)
- **የንባብ እቅዶች:** `Ctrl+R`
- **አዲስ ትር / መዝጋት:** `Ctrl+T` / `Ctrl+W`
- **የቁጥር ቁጥሮችን ማሳየት/መደበቅ:** `Ctrl+H`
- **የፊደል መጠን መጨመር/መቀነስ:** `Ctrl++` / `Ctrl+-`
- **እገዛ / መዝጋት:** `F1` / `Esc` ወይም `Alt+F4`

---

## የሚደገፉ ቋንቋዎች እና ዝማኔ

ይህ እትም (`ethiopic-bible`) በአሁኑ ጊዜ **አማርኛ (`am`)** እና **እንግሊዝኛ (`en`)** የሚደግፍ ሲሆን ወደፊት ኦሮምኛ፣ ትግርኛ እና ሌሎች የአማርኛ ትርጉሞችን ለመጨመር ተዘጋጅቷል። ራስ-ሰር የዝማኔ ፍተሻ ነቅቷል እና ከ `woreda/nvda-bible-amharic-concordance` የቅርብ ጊዜውን እትም ይፈትሻል። በተጨማሪም **እገዛ → ዝማኔዎችን ፈትሽ** ወይም **ቅንብሮች → አሁን ዝማኔዎችን ፈትሽ** መጠቀም ይችላሉ።

## ፈቃድ

በ **[GPL 2](https://www.gnu.org/licenses/gpl-2.0.html)** ፈቃድ ስር ይሰራጫል።
