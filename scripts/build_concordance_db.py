import json
import os
import re
import sqlite3
from collections import Counter

SCRATCH = r"C:\Users\Administrator\.gemini\antigravity\brain\aeb92b97-3312-4931-88a8-818b36a6f029\scratch"
OUT_DB = r"E:\proj\bible-amharic-included\globalPlugins\bible\bibleData\concordance.db"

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

def load_strongs_js(filename):
    txt = open(os.path.join(SCRATCH, filename), encoding="utf-8").read()
    body = txt[txt.index("{"):txt.rindex("}") + 1]
    return json.loads(body)

def load_en_am_dict():
    """Load CC0 English-Amharic dictionary enriched with CC-BY-SA NMSU-Say."""
    en_am = {}
    # 1. admas-net (CC0 1.0)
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

    # 2. NMSU-Say inverted (CC-BY-SA 4.0)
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
        candidates.append(tok[:-3])
        candidates.append(tok[:-3] + "e")
    if tok.endswith("ing") and len(tok) > 5:
        candidates.append(tok[:-3])
        candidates.append(tok[:-3] + "e")
    if tok.endswith("ed") and len(tok) > 4:
        candidates.append(tok[:-2])
        candidates.append(tok[:-1])
    if tok.endswith("es") and len(tok) > 4:
        candidates.append(tok[:-2])
    if tok.endswith("s") and len(tok) > 3:
        candidates.append(tok[:-1])
    if tok.endswith("est") and len(tok) > 5:
        candidates.append(tok[:-3])
    return candidates

def build_amharic_gloss(kjv_def, strongs_def, en_am):
    """Find concise, real dictionary Amharic glosses matching KJV/Strong's terms.
    Returns empty string if no dictionary match exists (never fabricates).
    """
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
    s = s.replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s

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
    print(f"  Hebrew: {len(hebrew)}, Greek: {len(greek)}")

    print("Loading KJV with Strong's numbers...")
    kjv_data = json.load(open(os.path.join(SCRATCH, "kjv_strongs.json"), encoding="utf-8"))
    kjv_verses = kjv_data["verses"]
    print(f"  KJV Strong's verses: {len(kjv_verses)}")

    print("Loading Young's Literal Translation (1898)...")
    ylt_books = json.load(open(os.path.join(SCRATCH, "en_ylt98.json"), encoding="utf-8-sig"))
    ylt_map = {}
    for b_idx, book in enumerate(ylt_books):
        for c_idx, ch_verses in enumerate(book["chapters"], start=1):
            for v_idx, v_text in enumerate(ch_verses, start=1):
                ylt_map[(b_idx, c_idx, v_idx)] = v_text.strip()
    print(f"  YLT verses mapped: {len(ylt_map)}")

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
            ylt_text TEXT,
            strongs_nums TEXT,
            PRIMARY KEY (book, chapter, verse)
        );

        CREATE TABLE occurrences (
            strongs_id TEXT NOT NULL,
            ref_int INTEGER NOT NULL,
            PRIMARY KEY (strongs_id, ref_int)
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

    # Valid Strong's IDs set (excludes TVM morphology tags like H8804, G5656)
    valid_ids = set(hebrew.keys()) | set(greek.keys())

    # Insert verses & collect occurrences
    occ_counter = Counter()
    occ_rows = []
    verse_rows = []
    # Match {H123} or {G456}, ignoring {(H8804)} morphology tags
    tag_re = re.compile(r"\{([HG]\d+)\}")

    for v in kjv_verses:
        b_idx = int(v["book"]) - 1  # 0-based (0=Genesis..65=Revelation)
        ch = int(v["chapter"])
        vs = int(v["verse"])
        raw_text = v["text"]
        # Strip TVM morphology tags like {(H8804)} / {(G5656)} for cleaner reading
        clean_text = re.sub(r"\{\([HG]\d+\)\}", "", raw_text)
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        nums = []
        seen_in_verse = set()
        for m in tag_re.finditer(clean_text):
            sid = m.group(1)
            # Normalize leading zeros if any
            prefix = sid[0]
            num_val = int(sid[1:])
            norm_id = f"{prefix}{num_val}"
            if norm_id in valid_ids and norm_id not in seen_in_verse:
                seen_in_verse.add(norm_id)
                nums.append(norm_id)
                occ_counter[norm_id] += 1
                occ_rows.append((norm_id, b_idx * 1000000 + ch * 1000 + vs))

        # Normalize tag numbers inside kjv_strongs text too
        def norm_tag(m):
            s = m.group(1)
            return "{" + s[0] + str(int(s[1:])) + "}"
        clean_text = tag_re.sub(norm_tag, clean_text)

        ylt_text = ylt_map.get((b_idx, ch, vs), "")
        verse_rows.append((b_idx, ch, vs, clean_text, ylt_text, ",".join(nums)))

    print("Inserting verses...")
    cur.executemany(
        "INSERT OR REPLACE INTO verses VALUES (?, ?, ?, ?, ?, ?)",
        verse_rows
    )

    print(f"Inserting {len(occ_rows)} verse-level Strong's occurrences...")
    cur.executemany(
        "INSERT OR IGNORE INTO occurrences VALUES (?, ?)",
        occ_rows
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
            s_def,
            k_def,
            am_gloss,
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
            s_def,
            k_def,
            am_gloss,
            occ_counter.get(sid, 0),
        ))
    cur.executemany(
        "INSERT INTO strongs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        strongs_rows
    )

    print("Inserting English->Amharic dictionary gloss table...")
    dict_rows = [(en, "; ".join(ams[:2])) for en, ams in en_am.items()]
    cur.executemany("INSERT OR REPLACE INTO en_am_gloss VALUES (?, ?)", dict_rows)

    # Metadata & source attribution
    meta = [
        ("strongs_source", "Open Scriptures Strong's Hebrew & Greek Dictionaries (derived from James Strong, 1890/1894, Public Domain; digital compilation CC-BY-SA)"),
        ("strongs_url", "https://github.com/openscriptures/strongs"),
        ("kjv_strongs_source", "Authorized King James Version (1769) tagged with Strong's numbers (mattatanner/kjv_strongs, Public Domain text)"),
        ("kjv_strongs_url", "https://github.com/mattatanner/kjv_strongs"),
        ("ylt_source", "Young's Literal Translation (1898) by Robert Young (Public Domain; via thiagobodruk/bible)"),
        ("ylt_url", "https://github.com/thiagobodruk/bible"),
        ("en_am_source", "English-Amharic Dictionary (admas-net/dictionaries, CC0 1.0) & NMSU-Say Amharic-English Dictionary (geezorg/data, CC-BY-SA 4.0)"),
        ("youngs_note", "Analytical concordance root-occurrence index derived from Strong's-tagged verses paired with Young's Literal Translation (YLT). Robert Young's 1879 printed Analytical Concordance is archived as OCR scans on archive.org."),
        ("hebrew_count", str(len(hebrew))),
        ("greek_count", str(len(greek))),
        ("verse_count", str(len(verse_rows))),
        ("dict_count", str(len(dict_rows))),
    ]
    cur.executemany("INSERT INTO metadata VALUES (?, ?)", meta)

    print("Creating indexes...")
    cur.executescript("""
        CREATE INDEX idx_strongs_lang ON strongs(lang);
        VACUUM;
    """)
    conn.commit()
    conn.close()

    sz_mb = os.path.getsize(OUT_DB) / 1024 / 1024
    print(f"DONE! Built {OUT_DB} ({sz_mb:.2f} MB)")

    # Quick sanity stats
    conn = sqlite3.connect(OUT_DB)
    c = conn.cursor()
    with_am = c.execute("SELECT COUNT(*) FROM strongs WHERE amharic_gloss != ''").fetchone()[0]
    total_s = c.execute("SELECT COUNT(*) FROM strongs").fetchone()[0]
    print(f"Strong's entries with Amharic dictionary gloss: {with_am}/{total_s} ({100*with_am/total_s:.1f}%)")
    for ref in [(0, 1, 1), (42, 3, 16)]:
        row = c.execute("SELECT kjv_strongs, ylt_text, strongs_nums FROM verses WHERE book=? AND chapter=? AND verse=?", ref).fetchone()
        print(f"\n=== Test {ref} ===")
        print("KJV+S:", row[0])
        print("YLT:  ", row[1])
        nums = row[2].split(",")[:4]
        for sid in nums:
            srow = c.execute("SELECT id, lemma, translit, pron, strongs_def, kjv_def, amharic_gloss, occurrences FROM strongs WHERE id=?", (sid,)).fetchone()
            print(" ", srow)
    conn.close()

if __name__ == "__main__":
    main()
