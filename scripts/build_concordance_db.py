import json
import os
import re
import sqlite3
from collections import Counter, defaultdict

SCRATCH = r"C:\Users\Administrator\.gemini\antigravity\brain\aeb92b97-3312-4931-88a8-818b36a6f029\scratch"
OUT_DB = r"E:\proj\bible-amharic-included\globalPlugins\bible_amharic\bibleData\concordance.db"

STOP_WORDS = {
    "a", "an", "the", "of", "to", "in", "for", "on", "with", "at", "by", "from",
    "as", "is", "was", "are", "were", "be", "been", "being", "or", "and", "but",
    "if", "that", "this", "it", "its", "he", "she", "him", "her", "his", "they",
    "them", "their", "we", "us", "our", "you", "your", "i", "me", "my", "who",
    "whom", "whose", "which", "what", "when", "where", "why", "how", "not", "no",
    "so", "up", "out", "into", "over", "after", "under", "again", "further",
    "then", "once", "here", "there", "all", "any", "both", "each", "more", "most",
    "other", "some", "such", "only", "own", "same", "than", "too", "very", "can",
    "will", "just", "should", "now", "etc", "idiom", "compare", "figuratively",
    "literally", "specifically", "properly", "used", "also", "either", "one",
    "two", "i.e", "e.g", "cf", "vs", "see", "corresp", "corresponding", "primitive",
    "word", "unused", "root", "from", "primary", "verb", "noun", "maybe", "perhaps",
    "sense", "application", "manner", "thing", "things", "person", "persons",
    "cause", "make", "made", "take", "taken", "give", "given", "put", "set", "get",
    "go", "gone", "come", "came", "do", "did", "done", "have", "had", "has",
    "part", "down", "back", "away", "off", "even", "like", "thus", "indeed",
    "yet", "unto", "upon", "ever", "much", "many", "way", "ways", "side",
    "place", "self", "also", "still", "well", "forth", "around", "about",
    "there", "therein", "thereof", "whither", "hither", "thither", "herein",
    "hereby", "wherein", "whereby", "rather", "almost", "already", "always",
    "along", "among", "before", "behind", "below", "beside", "between",
    "beyond", "during", "except", "inside", "near", "outside", "since",
    "through", "toward", "towards", "until", "within", "without",
}

# Function words to skip as headwords in the Analytical Concordance index
ANALYTICAL_SKIP = {
    "a", "an", "the", "and", "of", "to", "in", "for", "on", "with", "at", "by",
    "from", "as", "is", "was", "are", "were", "be", "been", "being", "or", "but",
    "if", "that", "this", "these", "those", "it", "its", "he", "him", "his",
    "she", "her", "they", "them", "their", "we", "us", "our", "ye", "you",
    "your", "thou", "thee", "thy", "thine", "i", "me", "my", "mine", "unto",
    "upon", "into", "out", "up", "so", "not", "no", "nor", "then", "than",
    "when", "where", "which", "who", "whom", "whose", "what", "will", "shall",
    "should", "would", "could", "may", "might", "did", "doth", "do", "done",
    "had", "has", "hath", "have", "all", "also", "even", "there", "here",
    "now", "more", "most", "very", "such", "some", "any", "own", "only",
    "again", "before", "after", "over", "under", "about", "among", "against",
    "between", "through", "during", "without", "within", "till", "until",
}


def load_strongs_js(filename):
    txt = open(os.path.join(SCRATCH, filename), encoding="utf-8").read()
    body = txt[txt.index("{"):txt.rindex("}") + 1]
    return json.loads(body)


def load_en_am_dict():
    en_am = {}
    with open(os.path.join(SCRATCH, "en_am_dict.txt"), encoding="utf-8", errors="replace") as f:
        for line in f.read().splitlines()[1:]:
            parts = line.split("\t")
            if len(parts) >= 4:
                en = parts[0].strip().lower()
                am = parts[3].strip()
                if en and am and "\ufffd" not in am and any("\u1200" <= c <= "\u137f" for c in am):
                    en_am.setdefault(en, [])
                    if am not in en_am[en] and len(en_am[en]) < 3:
                        en_am[en].append(am)

    nmsu_files = [
        "NMSU-Say-Nouns.txt",
        "NMSU-Say-Adjectives.csv",
        "NMSU-Say-Adverbs.csv",
        "NMSU-Say-IntransitiveVerbs.csv",
        "NMSU-Say-TransitiveVerbs.csv",
    ]
    for fn in nmsu_files:
        path = os.path.join(SCRATCH, fn)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) >= 3:
                    am = parts[0].strip().replace("፡", " ")
                    glosses = parts[2].strip()
                    if not am or "\ufffd" in am or not glosses:
                        continue
                    if not any("\u1200" <= c <= "\u137f" for c in am):
                        continue
                    for g in re.split(r"[,;]", glosses):
                        g = re.sub(r"\([^)]*\)", "", g).strip().lower()
                        if g and len(g.split()) <= 2 and re.match(r"^[a-z][a-z\s'-]*$", g):
                            if g not in en_am:
                                en_am[g] = [am]
                            elif len(en_am[g]) < 2 and am not in en_am[g]:
                                en_am[g].append(am)
    return en_am


def normalize_english_token(tok):
    tok = tok.strip(" ,.;:!?\"'()-[]").lower()
    if not tok or len(tok) < 3 or tok in STOP_WORDS:
        return []
    candidates = [tok]
    if tok.endswith("eth") and len(tok) > 5:
        candidates.extend([tok[:-3], tok[:-3] + "e"])
    if tok.endswith("ing") and len(tok) > 5:
        candidates.extend([tok[:-3], tok[:-3] + "e"])
    if tok.endswith("ed") and len(tok) > 4:
        candidates.extend([tok[:-2], tok[:-1]])
    if tok.endswith("es") and len(tok) > 4:
        candidates.append(tok[:-2])
    if tok.endswith("s") and len(tok) > 3:
        candidates.append(tok[:-1])
    if tok.endswith("est") and len(tok) > 5:
        candidates.append(tok[:-3])
    return candidates


def build_amharic_gloss(kjv_def, strongs_def, en_am):
    seen_am = []
    seen_en = set()

    def scan_text(text, max_terms=4):
        if not text:
            return
        cleaned = re.sub(r"\[[^\]]*\]", " ", text)
        cleaned = re.sub(r"compare\s+[^.;]+", " ", cleaned, flags=re.I)
        cleaned = re.sub(r"\{[^}]*\}", " ", cleaned)
        for chunk in re.split(r"[,;.]", cleaned):
            phrase = re.sub(r"\([^)]*\)", "", chunk).strip().lower()
            phrase = re.sub(r"^x\s+", "", phrase).strip()
            phrase = re.sub(r"\s+", " ", phrase)
            if not phrase or len(phrase) < 3 or phrase in STOP_WORDS or phrase in seen_en:
                continue
            if phrase in en_am and len(seen_am) < max_terms:
                seen_en.add(phrase)
                am = en_am[phrase][0]
                if am not in seen_am:
                    seen_am.append(f"{phrase}: {am}")
            elif len(phrase.split()) <= 3:
                for tok in phrase.split():
                    if tok in seen_en or len(seen_am) >= max_terms:
                        continue
                    for cand in normalize_english_token(tok):
                        if cand in en_am and cand not in seen_en and cand not in STOP_WORDS:
                            seen_en.add(cand)
                            am = en_am[cand][0]
                            if am not in seen_am:
                                seen_am.append(f"{cand}: {am}")
                            break

    scan_text(kjv_def, max_terms=4)
    if len(seen_am) < 2:
        scan_text(strongs_def, max_terms=4)
    return "; ".join(seen_am[:4])


def clean_def_text(s):
    if not s:
        return ""
    return re.sub(r"\s+", " ", s.replace("\r", " ").replace("\n", " ")).strip()


def extract_word_strongs_pairs(tagged_text, valid_ids):
    """Extract (english_word_lower, strongs_id) pairs from KJV text with {H#}/{G#} tags.
    Example: 'God{H430} created{H1254}{H853}' -> [('god','H430'), ('created','H1254')]
    Notice we skip H853 (Hebrew untranslated direct object marker 'eth').
    """
    pairs = []
    # Match a word immediately followed by one or more {H#}/{G#} tags
    pattern = re.compile(r"([A-Za-z][A-Za-z'\-]*)((?:\{[HG]\d+\})+)")
    tag_re = re.compile(r"\{([HG]\d+)\}")
    for m in pattern.finditer(tagged_text):
        word = m.group(1).lower().strip("'-")
        if len(word) < 2 or word in ANALYTICAL_SKIP:
            continue
        tags = []
        for tm in tag_re.finditer(m.group(2)):
            sid = tm.group(1)
            norm_id = f"{sid[0]}{int(sid[1:])}"
            if norm_id in valid_ids and norm_id != "H853":
                tags.append(norm_id)
        if tags:
            # First Strong's tag after the word is its primary root
            pairs.append((word, tags[0]))
    return pairs


def main():
    os.makedirs(os.path.dirname(OUT_DB), exist_ok=True)
    if os.path.exists(OUT_DB):
        os.remove(OUT_DB)

    print("Loading English-Amharic dictionary...")
    en_am = load_en_am_dict()
    print(f"  Loaded {len(en_am)} English->Amharic headwords")

    print("Loading Strong's Hebrew & Greek dictionaries...")
    hebrew = load_strongs_js("strongs_hebrew.js")
    greek = load_strongs_js("strongs_greek.js")
    valid_ids = set(hebrew.keys()) | set(greek.keys())
    print(f"  Hebrew: {len(hebrew)}, Greek: {len(greek)}")

    print("Loading KJV with Strong's numbers...")
    kjv_verses = json.load(open(os.path.join(SCRATCH, "kjv_strongs.json"), encoding="utf-8"))["verses"]
    print(f"  KJV Strong's verses: {len(kjv_verses)}")

    conn = sqlite3.connect(OUT_DB)
    cur = conn.cursor()
    cur.executescript("""
        PRAGMA journal_mode=OFF;
        PRAGMA synchronous=OFF;

        CREATE TABLE strongs (
            id TEXT PRIMARY KEY,
            lang TEXT NOT NULL,
            lemma TEXT NOT NULL,
            translit TEXT,
            pron TEXT,
            derivation TEXT,
            strongs_def TEXT,
            kjv_def TEXT,
            amharic_gloss TEXT,
            occurrences INTEGER DEFAULT 0
        );

        CREATE TABLE verses (
            book INTEGER NOT NULL,
            chapter INTEGER NOT NULL,
            verse INTEGER NOT NULL,
            kjv_strongs TEXT NOT NULL,
            strongs_nums TEXT,
            PRIMARY KEY (book, chapter, verse)
        );

        CREATE TABLE occurrences (
            strongs_id TEXT NOT NULL,
            ref_int INTEGER NOT NULL,
            PRIMARY KEY (strongs_id, ref_int)
        ) WITHOUT ROWID;

        -- True Analytical Concordance index (Young's method):
        -- Maps every English KJV word -> every distinct Hebrew/Greek Strong's root translated as it
        CREATE TABLE analytical_map (
            en_word TEXT NOT NULL,
            strongs_id TEXT NOT NULL,
            count INTEGER NOT NULL,
            PRIMARY KEY (en_word, strongs_id)
        ) WITHOUT ROWID;

        CREATE TABLE en_am_gloss (
            en TEXT PRIMARY KEY,
            am TEXT NOT NULL
        );

        CREATE TABLE metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
    """)

    occ_counter = Counter()
    occ_rows = []
    verse_rows = []
    analytical_counts = Counter()
    tag_re = re.compile(r"\{([HG]\d+)\}")

    for v in kjv_verses:
        b_idx = int(v["book"]) - 1
        ch = int(v["chapter"])
        vs = int(v["verse"])
        ref_int = b_idx * 1000000 + ch * 1000 + vs

        # Strip TVM morphology tags like {(H8804)} / {(G5656)}
        clean_text = re.sub(r"\{\([HG]\d+\)\}", "", v["text"])
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        def norm_tag(m):
            s = m.group(1)
            return "{" + s[0] + str(int(s[1:])) + "}"
        clean_text = tag_re.sub(norm_tag, clean_text)

        nums = []
        seen_in_verse = set()
        for m in tag_re.finditer(clean_text):
            norm_id = m.group(1)
            if norm_id in valid_ids and norm_id not in seen_in_verse:
                seen_in_verse.add(norm_id)
                nums.append(norm_id)
                occ_counter[norm_id] += 1
                occ_rows.append((norm_id, ref_int))

        # Analytical mapping: English KJV word -> original Hebrew/Greek Strong's ID
        for en_word, sid in extract_word_strongs_pairs(clean_text, valid_ids):
            analytical_counts[(en_word, sid)] += 1

        verse_rows.append((b_idx, ch, vs, clean_text, ",".join(nums)))

    print("Inserting verses...")
    cur.executemany("INSERT OR REPLACE INTO verses VALUES (?, ?, ?, ?, ?)", verse_rows)

    print(f"Inserting {len(occ_rows)} verse-level Strong's occurrences...")
    cur.executemany("INSERT OR IGNORE INTO occurrences VALUES (?, ?)", occ_rows)

    print(f"Inserting {len(analytical_counts)} analytical (English word -> Hebrew/Greek root) mappings...")
    cur.executemany(
        "INSERT INTO analytical_map VALUES (?, ?, ?)",
        [(w, sid, cnt) for (w, sid), cnt in analytical_counts.items()],
    )

    print("Inserting Strong's Hebrew & Greek entries...")
    strongs_rows = []
    for sid, entry in hebrew.items():
        s_def = clean_def_text(entry.get("strongs_def", ""))
        k_def = clean_def_text(entry.get("kjv_def", ""))
        am_gloss = build_amharic_gloss(k_def, s_def, en_am)
        strongs_rows.append((
            sid, "H",
            entry.get("lemma", ""),
            entry.get("xlit", ""),
            entry.get("pron", ""),
            clean_def_text(entry.get("derivation", "")),
            s_def, k_def, am_gloss,
            occ_counter.get(sid, 0),
        ))
    for sid, entry in greek.items():
        s_def = clean_def_text(entry.get("strongs_def", ""))
        k_def = clean_def_text(entry.get("kjv_def", ""))
        am_gloss = build_amharic_gloss(k_def, s_def, en_am)
        strongs_rows.append((
            sid, "G",
            entry.get("lemma", ""),
            entry.get("translit", entry.get("xlit", "")),
            entry.get("pron", ""),
            clean_def_text(entry.get("derivation", "")),
            s_def, k_def, am_gloss,
            occ_counter.get(sid, 0),
        ))
    cur.executemany(
        "INSERT INTO strongs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        strongs_rows,
    )

    print("Inserting English->Amharic dictionary gloss table...")
    dict_rows = [(en, "; ".join(ams[:2])) for en, ams in en_am.items()]
    cur.executemany("INSERT OR REPLACE INTO en_am_gloss VALUES (?, ?)", dict_rows)

    meta = [
        ("strongs_source", "Open Scriptures Strong's Hebrew & Greek Dictionaries (James Strong 1890/1894, Public Domain; digital compilation CC-BY-SA)"),
        ("strongs_url", "https://github.com/openscriptures/strongs"),
        ("kjv_strongs_source", "Authorized King James Version (1769) tagged with Strong's numbers (mattatanner/kjv_strongs, Public Domain text)"),
        ("kjv_strongs_url", "https://github.com/mattatanner/kjv_strongs"),
        ("analytical_source", "Analytical Concordance Index (Young's method: English KJV word subdivided by distinct Hebrew/Greek original roots), compiled cleanly from KJV+Strong's tagged verses and Open Scriptures Strong's lexicons. Note: Robert Young's 1879 print Analytical Concordance exists online only as raw OCR scans with garbled Hebrew/Greek text on archive.org, so this clean verified analytical index is used instead."),
        ("en_am_source", "English-Amharic Dictionary (admas-net/dictionaries, CC0 1.0) & NMSU-Say Amharic-English Dictionary (geezorg/data, CC-BY-SA 4.0)"),
        ("hebrew_count", str(len(hebrew))),
        ("greek_count", str(len(greek))),
        ("verse_count", str(len(verse_rows))),
        ("analytical_pairs", str(len(analytical_counts))),
        ("dict_count", str(len(dict_rows))),
    ]
    cur.executemany("INSERT INTO metadata VALUES (?, ?)", meta)

    print("Creating indexes & vacuuming...")
    cur.executescript("""
        CREATE INDEX idx_strongs_lang ON strongs(lang);
        CREATE INDEX idx_analytical_word ON analytical_map(en_word);
        VACUUM;
    """)
    conn.commit()
    conn.close()

    sz_mb = os.path.getsize(OUT_DB) / 1024 / 1024
    print(f"DONE! Built {OUT_DB} ({sz_mb:.2f} MB)")

    # Demo: Young's-style Analytical lookup for 'love', 'world', 'hell', 'create'
    conn = sqlite3.connect(OUT_DB)
    conn.row_factory = sqlite3.Row
    for word in ["love", "world", "hell", "created", "spirit"]:
        rows = conn.execute(
            "SELECT a.en_word, a.strongs_id, a.count, s.lang, s.lemma, s.translit, s.strongs_def, s.amharic_gloss "
            "FROM analytical_map a JOIN strongs s ON s.id = a.strongs_id "
            "WHERE a.en_word = ? ORDER BY a.count DESC LIMIT 5",
            (word,),
        ).fetchall()
        print(f"\n=== Analytical Concordance for '{word}' ===")
        for r in rows:
            print(f"  {r['strongs_id']} ({r['lang']}) {r['lemma']} [{r['translit']}] x{r['count']} | {r['strongs_def'][:55]} | AM: {r['amharic_gloss'][:40]}")
    conn.close()


if __name__ == "__main__":
    main()
