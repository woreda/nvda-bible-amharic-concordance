# መጽሐፍ ቅዱስ (አማርኛና እንግሊዝኛ) — እትም 2026.12.25

ይህ የNVDA ተጨማሪ ቅዱሳት መጻሕፍትን በ**አማርኛ** እና በ**እንግሊዝኛ** በቀላሉ ለማንበብና ለማጥናት የተዘጋጀ ሲሆን፣ ከመስመር ውጭ የሚሠራ **የስትሮንግ ኮንኮርዳንስ (Strong's Concordance)** (ዕብራይስጥና ግሪክ)፣ **የያንግ ቀጥተኛ ትርጉም (YLT, 1898)** እና የቃላት ማገናዘቢያን ያካትታል።

## ምስጋናና ባለቤትነት

- **የአማርኛ ውህደት፣ የቋንቋ ማጽዳት፣ የስህተት እርማት እና የኮንኮርዳንስ ባህሪያት:** Abate Tsegaye
- **የመጀመሪያው የNVDA መጽሐፍ ቅዱስ ተጨማሪ አበልጻጊ:** Alexandr Halimon
  - ኢሜይል: [halimon.alexandr@gmail.com](mailto:halimon.alexandr@gmail.com)
  - የመጀመሪያው ማከማቻ: [GitHub — Halimon-Alexandr/nvda-bible-plugin](https://github.com/Halimon-Alexandr/nvda-bible-plugin)

### የኮንኮርዳንስ መረጃ ምንጮች

ሁሉም የኮንኮርዳንስ መረጃ ከመስመር ውጭ እንዲሠራ በ `globalPlugins/bible/bibleData/concordance.db` ውስጥ ተካትቷል፦

- **የስትሮንግ የዕብራይስጥና የግሪክ መዝገበ ቃላት (8,674 ዕብራይስጥ/አራማይክ + 5,523 ግሪክ ቃላት):** [Open Scriptures Strong's](https://github.com/openscriptures/strongs) (James Strong 1890/1894፣ CC-BY-SA)።
- **በስትሮንግ ቁጥሮች የተመዘገበ የKJV መጽሐፍ ቅዱስ (31,102 ቁጥሮች):** [mattatanner/kjv_strongs](https://github.com/mattatanner/kjv_strongs)።
- **የያንግ ቀጥተኛ ትርጉም (Young's Literal Translation, 1898 — 66 መጻሕፍት):** በ [thiagobodruk/bible](https://github.com/thiagobodruk/bible) በኩል።
- **የእንግሊዝኛ–አማርኛ መዝገበ ቃላት ትርጉሞች:** [admas-net/dictionaries](https://github.com/admas-net/dictionaries) (CC0 1.0) እና [geezorg/data](https://github.com/geezorg/data) NMSU-Say (CC-BY-SA 4.0)።
- **ማስታወሻ ስለ ያንግ አናሊቲካል ኮንኮርዳንስ:** የሮበርት ያንግ የ1879 ታትሞ የወጣው *Analytical Concordance to the Bible* በይነመረብ ላይ (archive.org) በዋናነት በOCR የተቃኙ ሰነዶች ሆኖ ስለሚገኝ፣ ይህ ተጨማሪ **የያንግ ቀጥተኛ ትርጉምን (YLT)** ከስትሮንግ ቁጥሮች በተሠራ የቃላት መከሰቻ ማገናዘቢያ ጋር አጣምሮ ያቀርባል።

---

## ዋና ዋና ባህሪያት

- **አማርኛ** እና **እንግሊዝኛ (KJV)** መጽሐፍ ቅዱሶች (66 መጻሕፍት) ተካትተዋል።
- **የስትሮንግ እና ያንግ ኮንኮርዳንስ (`Ctrl+Shift+S`):** የአሁኑን ቁጥር በአማርኛ፣ በእንግሊዝኛ (KJV)፣ በያንግ ቀጥተኛ ትርጉም (YLT) እና በስትሮንግ ቁጥሮች፣ ከእያንዳንዱ የዕብራይስጥ (ብሉይ ኪዳን) ወይም የግሪክ (አዲስ ኪዳን) ቃል ትርጉም፣ አጠራር፣ ምንጭና የአማርኛ መዝገበ-ቃላት ትርጉም ጋር ያሳያል።
- **የኮንኮርዳንስ ፍለጋ (`Ctrl+Shift+Y`):** በስትሮንግ ቁጥር (`H7225`, `G26`)፣ በዕብራይስጥ/ግሪክ ቃል፣ በእንግሊዝኛ ቃል፣ በአማርኛ ቃል ወይም በYLT ጽሑፍ ይፈልጉ።
- **የቃል መከሰቻዎች (Analytical Occurrences):** በኮንኮርዳንስ መስኮት ውስጥ ማንኛውንም የዕብራይስጥ ወይም የግሪክ ቃል መርጠው እስከ 500 የሚደርሱ ያ ቃል የሚገኝባቸውን ቁጥሮች ይመልከቱ እና በ `Enter` ወዲያውኑ ወደ ቁጥሩ ይሂዱ።

---

## ዋና መስኮት አቋራጭ ቁልፎች

- **መጽሐፍ ቅዱስን ለመክፈት:** `NVDA+X`
- **በዝርዝሮችና በጽሑፉ መካከል ለመቀያየር:** `Tab` / `Shift+Tab`
- **ቀጣይ / ያለፈ መጽሐፍ:** `B` / `Shift+B`
- **ቀጣይ / ያለፈ ምዕራፍ:** `C` / `Shift+C`
- **ቀጣይ / ያለፈ ትርጉም (አማርኛ/እንግሊዝኛ):** `T` / `Shift+T`
- **5 ቁጥር ወደ ኋላ / ወደ ፊት:** `PageUp` / `PageDown`
- **10 ቁጥር ወደ ኋላ / ወደ ፊት:** `Ctrl+PageUp` / `Ctrl+PageDown`
- **ወደ ቁጥር በቀጥታ ለመዝለል:** `0–9`
- **የስትሮንግ እና ያንግ ኮንኮርዳንስ:** `Ctrl+Shift+S`
- **የኮንኮርዳንስ ፍለጋ:** `Ctrl+Shift+Y`
- **ተጓዳኝ ቁጥሮች:** `Ctrl+Shift+L`
- **ቁጥሩን ከማጣቀሻ ጋር ለመቅዳት:** `Ctrl+Shift+C`
- **በመጽሐፍ ቅዱስ ውስጥ ፍለጋ:** `Ctrl+F`
- **በገጹ ላይ ፍለጋ:** `Ctrl+Shift+F` (`F3` / `Shift+F3`)
- **ወደ ማጣቀሻ ለመሄድ:** `Ctrl+L`
- **የንባብ እቅዶች:** `Ctrl+R`
- **አዲስ ትር / መዝጋት:** `Ctrl+T` / `Ctrl+W`
- **የቁጥር ቁጥሮችን ማሳየት/መደበቅ:** `Ctrl+H`
- **የፊደል መጠን መጨመር/መቀነስ:** `Ctrl++` / `Ctrl+-`
- **እገዛ:** `F1`
- **መዝጋት:** `Esc` ወይም `Alt+F4`

---

## የሚደገፉ ቋንቋዎች

ይህ እትም **አማርኛ (`am`)** እና **እንግሊዝኛ (`en`)** ብቻ ይደግፋል።

## ፈቃድ

ይህ ተጨማሪ በ **[GPL 2](https://www.gnu.org/licenses/gpl-2.0.html)** ፈቃድ ስር ይሰራጫል።
