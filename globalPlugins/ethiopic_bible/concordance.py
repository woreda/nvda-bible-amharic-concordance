import gzip
import json
import os
import re
import threading

import addonHandler
import ui
import wx

addonHandler.initTranslation()

PLUGIN_DIR = os.path.dirname(__file__)
CONCORDANCE_DIR = os.path.join(PLUGIN_DIR, "bibleData", "concordance")


class ConcordanceDB:
    """Thread-safe offline JSON+gzip reader for Strong's & Analytical Concordance data.
    Uses only Python core builtins (gzip, json) so it works on every NVDA version (no sqlite3 needed).
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls, data_dir=CONCORDANCE_DIR):
        with cls._lock:
            if cls._instance is None or cls._instance.data_dir != data_dir:
                inst = super().__new__(cls)
                inst.data_dir = data_dir
                inst._loaded = False
                inst._load_lock = threading.Lock()
                inst._strongs = {}
                inst._verses_map = {}
                inst._verse_order = []
                inst._verse_pos = {}
                inst._occurrences = {}
                inst._analytical = {}
                inst._en_am = {}
                inst._bible_dict_am = {}
                inst._bible_dict_index = {}
                inst._metadata = {}
                cls._instance = inst
            return cls._instance

    def is_available(self):
        return os.path.isfile(os.path.join(self.data_dir, "strongs.json.gz")) and os.path.isfile(
            os.path.join(self.data_dir, "verses.json.gz")
        )

    def _ensure_loaded(self):
        if self._loaded:
            return True
        with self._load_lock:
            if self._loaded:
                return True
            if not self.is_available():
                return False

            with gzip.open(os.path.join(self.data_dir, "strongs.json.gz"), "rt", encoding="utf-8") as f:
                raw_s = json.load(f)
            strongs = {}
            for sid, arr in raw_s.items():
                strongs[sid] = {
                    "id": sid,
                    "lang": arr[0],
                    "lemma": arr[1],
                    "translit": arr[2],
                    "pron": arr[3],
                    "derivation": arr[4],
                    "strongs_def": arr[5],
                    "kjv_def": arr[6],
                    "amharic_gloss": arr[7],
                    "occurrences": arr[8],
                }

            with gzip.open(os.path.join(self.data_dir, "verses.json.gz"), "rt", encoding="utf-8") as f:
                raw_v = json.load(f)
            verses_map = {}
            verse_order = []
            verse_pos = {}
            occurrences = {}
            for i, row in enumerate(raw_v):
                b, c, v, text, nums_str = row[0], row[1], row[2], row[3], row[4]
                key = (b, c, v)
                nums = [n for n in nums_str.split(",") if n] if nums_str else []
                verses_map[key] = (text, nums)
                verse_order.append(key)
                verse_pos[key] = i
                for n in nums:
                    occurrences.setdefault(n, []).append(key)

            analytical_path = os.path.join(self.data_dir, "analytical.json.gz")
            if os.path.isfile(analytical_path):
                with gzip.open(analytical_path, "rt", encoding="utf-8") as f:
                    analytical = json.load(f)
            else:
                analytical = {}

            en_am_path = os.path.join(self.data_dir, "en_am_gloss.json.gz")
            if os.path.isfile(en_am_path):
                with gzip.open(en_am_path, "rt", encoding="utf-8") as f:
                    en_am = json.load(f)
            else:
                en_am = {}

            bible_dict_path = os.path.join(self.data_dir, "bible_dict_am.json.gz")
            if os.path.isfile(bible_dict_path):
                with gzip.open(bible_dict_path, "rt", encoding="utf-8") as f:
                    bible_dict_am = json.load(f)
            else:
                bible_dict_am = {}

            bible_dict_index = {}
            for term in bible_dict_am:
                base = re.sub(r"\s*\([^)]*\)", "", term).strip()
                for part in re.split(r"[፣,]+", base):
                    key = part.strip()
                    if len(key) >= 2 and key not in bible_dict_index:
                        bible_dict_index[key] = term

            meta_path = os.path.join(self.data_dir, "metadata.json")
            if os.path.isfile(meta_path):
                with open(meta_path, "r", encoding="utf-8") as f:
                    metadata = json.load(f)
            else:
                metadata = {}

            self._strongs = strongs
            self._verses_map = verses_map
            self._verse_order = verse_order
            self._verse_pos = verse_pos
            self._occurrences = occurrences
            self._analytical = analytical
            self._en_am = en_am
            self._bible_dict_am = bible_dict_am
            self._bible_dict_index = bible_dict_index
            self._metadata = metadata
            self._loaded = True
            return True

    def get_verse(self, book_idx, chapter, verse):
        """Return dict with kjv_strongs and list of Strong's entries for a verse."""
        if not self._ensure_loaded():
            return None
        key = (int(book_idx), int(chapter), int(verse))
        data = self._verses_map.get(key)
        if not data:
            return None
        text, nums = data
        entries = [self._strongs[n] for n in nums if n in self._strongs]
        return {
            "book": key[0],
            "chapter": key[1],
            "verse": key[2],
            "kjv_strongs": text,
            "strongs_nums": list(nums),
            "entries": entries,
        }

    def step_verse_ref(self, book_idx, chapter, verse, delta):
        """Return adjacent (book, chapter, verse) tuple or None if at boundary."""
        if not self._ensure_loaded():
            return None
        key = (int(book_idx), int(chapter), int(verse))
        pos = self._verse_pos.get(key)
        if pos is None:
            return None
        target = pos + (1 if delta > 0 else -1)
        if 0 <= target < len(self._verse_order):
            return self._verse_order[target]
        return None

    def get_strongs_entry(self, strongs_id):
        if not self._ensure_loaded() or not strongs_id:
            return None
        sid = strongs_id.strip().upper()
        m = re.match(r"^([HG])0*(\d+)$", sid)
        if not m:
            return None
        sid = f"{m.group(1)}{int(m.group(2))}"
        entry = self._strongs.get(sid)
        return dict(entry) if entry else None

    def get_occurrences(self, strongs_id, limit=500):
        """Return list of (book_idx, chapter, verse) tuples where Strong's ID occurs."""
        if not self._ensure_loaded():
            return []
        sid = strongs_id.strip().upper()
        return list(self._occurrences.get(sid, [])[: int(limit)])

    def search_strongs(self, query, lang_filter="ALL", limit=150):
        """Search Strong's Hebrew/Greek entries by ID, lemma, English, or Amharic."""
        if not self._ensure_loaded() or not query:
            return []
        q = query.strip()
        if not q:
            return []

        m = re.match(r"^([HG])0*(\d+)$", q.upper())
        if m:
            entry = self.get_strongs_entry(f"{m.group(1)}{int(m.group(2))}")
            return [entry] if entry else []

        q_low = q.lower()
        is_amharic = any("\u1200" <= c <= "\u137f" for c in q)
        en_terms = []
        if is_amharic:
            for en_w, am_w in self._en_am.items():
                if q in am_w and len(en_w) >= 3:
                    en_terms.append(en_w)
                    if len(en_terms) >= 12:
                        break

        hits = []
        for entry in self._strongs.values():
            if lang_filter in ("H", "G") and entry["lang"] != lang_filter:
                continue
            if is_amharic:
                am_gloss = entry["amharic_gloss"]
                kjv_low = entry["kjv_def"].lower()
                if q in am_gloss or any(t in kjv_low for t in en_terms):
                    hits.append(entry)
            else:
                if (
                    q in entry["lemma"]
                    or q_low in entry["translit"].lower()
                    or q_low in entry["kjv_def"].lower()
                    or q_low in entry["strongs_def"].lower()
                    or q_low in entry["id"].lower()
                ):
                    hits.append(entry)

        hits.sort(key=lambda e: e["occurrences"], reverse=True)
        return [dict(e) for e in hits[: int(limit)]]

    def search_analytical(self, en_word, lang_filter="ALL", limit=150):
        """Young's-style Analytical Concordance lookup:
        Given an English KJV word, return every distinct Hebrew/Greek Strong's root
        translated as that word, ordered by pair occurrence count.
        """
        if not self._ensure_loaded() or not en_word:
            return []
        w = en_word.strip().lower()
        if not w:
            return []

        pairs = []
        if w in self._analytical:
            for sid, cnt in self._analytical[w]:
                pairs.append((w, sid, cnt))
        else:
            for word, items in self._analytical.items():
                if word.startswith(w):
                    for sid, cnt in items:
                        pairs.append((word, sid, cnt))

        results = []
        for word, sid, cnt in pairs:
            entry = self._strongs.get(sid)
            if not entry:
                continue
            if lang_filter in ("H", "G") and entry["lang"] != lang_filter:
                continue
            item = dict(entry)
            item["en_word"] = word
            item["pair_count"] = cnt
            results.append(item)

        results.sort(key=lambda r: r["pair_count"], reverse=True)
        return results[: int(limit)]

    def get_bible_dict_matches(self, am_text, max_matches=3):
        """Return matching Amharic Bible Dictionary (term, definition) pairs for tokens in am_text."""
        if not self._ensure_loaded() or not am_text or not self._bible_dict_am:
            return []
        seen = set()
        matches = []
        # Extract candidate Amharic words/tokens (length >= 2)
        tokens = re.split(r"[\s፣፤,;:()（）/]+", am_text)
        for tok in tokens:
            t = tok.strip()
            if len(t) < 2:
                continue
            canonical = self._bible_dict_index.get(t)
            if canonical and canonical not in seen:
                seen.add(canonical)
                matches.append((canonical, self._bible_dict_am[canonical]))
                if len(matches) >= max_matches:
                    break
        return matches

    def search_bible_dict_am(self, query, limit=150):
        """Search the bundled Amharic Bible Dictionary (headwords first, then definitions)."""
        if not self._ensure_loaded() or not self._bible_dict_am:
            return []
        q = (query or "").strip()
        if not q:
            return [
                {"term": term, "definition": defn}
                for term, defn in sorted(self._bible_dict_am.items())[: int(limit)]
            ]
        head_hits = []
        body_hits = []
        for term, defn in self._bible_dict_am.items():
            if q == term:
                head_hits.insert(0, {"term": term, "definition": defn})
            elif q in term:
                head_hits.append({"term": term, "definition": defn})
            elif q in defn:
                body_hits.append({"term": term, "definition": defn})
        return (head_hits + body_hits)[: int(limit)]

    def get_metadata(self):
        if not self._ensure_loaded():
            return {}
        return dict(self._metadata)


def format_strongs_entry(entry, lang_mode="both", bible_dict_matches=None):
    """Format a single Strong's lexicon entry for readable screen-reader output."""
    sid = entry["id"]
    orig_lang = _("Hebrew/Aramaic") if entry["lang"] == "H" else _("Greek")
    header_parts = [f"{sid} ({orig_lang})"]
    if entry.get("lemma"):
        header_parts.append(entry["lemma"])
    if entry.get("translit"):
        header_parts.append(f"[{entry['translit']}]")
    if entry.get("pron"):
        header_parts.append(f"/{entry['pron']}/")
    occ = entry.get("occurrences", 0)
    header_parts.append(_("({count} verses)").format(count=occ))

    lines = [" ".join(header_parts)]

    am_gloss = (entry.get("amharic_gloss") or "").strip()
    if lang_mode in ("both", "am"):
        am_label = _("Amharic meaning")
        if am_gloss:
            lines.append(f"  {am_label}: {am_gloss}")
        else:
            not_avail = _("Not available")
            lines.append(f"  {am_label}: {not_avail}")
        if bible_dict_matches:
            dict_label = _("Amharic Bible Dictionary")
            for term, defn in bible_dict_matches:
                lines.append(f"  {dict_label} ({term}): {defn}")

    if lang_mode in ("both", "en"):
        if entry.get("strongs_def"):
            meaning_label = _("Meaning (Strong's)")
            lines.append(f"  {meaning_label}: {entry['strongs_def']}")
        if entry.get("kjv_def"):
            kjv_label = _("KJV usage")
            lines.append(f"  {kjv_label}: {entry['kjv_def']}")
        if entry.get("derivation"):
            deriv_label = _("Derivation")
            lines.append(f"  {deriv_label}: {entry['derivation']}")
    elif lang_mode == "am" and not am_gloss and entry.get("strongs_def"):
        # Provide English fallback when Amharic meaning is unavailable so user still gets meaning
        fallback_label = _("Meaning (English fallback)")
        lines.append(f"  {fallback_label}: {entry['strongs_def']}")

    return "\n".join(lines)


class OccurrencesDialog(wx.Dialog):
    """Analytical Concordance occurrences dialog showing every verse containing a root."""

    def __init__(self, parent, bible_frame, db, entry, lang_mode="both"):
        display_size = wx.DisplaySize()
        width = int(display_size[0] * 0.8)
        height = int(display_size[1] * 0.75)
        super().__init__(
            parent,
            title=f"{entry['id']} {entry.get('lemma', '')} - {_('Analytical Concordance Occurrences')}",
            size=(width, height),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self.Centre()
        self.bible_frame = bible_frame
        self.db = db
        self.entry = entry
        self.lang_mode = lang_mode if lang_mode in ("both", "en", "am") else "both"
        self.occurrences = []
        self._occ_rows = []
        self._occ_details = []

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        self._bd_matches = db.get_bible_dict_matches(entry.get("amharic_gloss") or "")
        self.summary = wx.TextCtrl(
            panel,
            value=format_strongs_entry(entry, lang_mode=self.lang_mode, bible_dict_matches=self._bd_matches),
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP | wx.TE_RICH2,
            size=(-1, 130),
        )
        sizer.Add(self.summary, 0, wx.EXPAND | wx.ALL, 8)

        filter_sizer = wx.BoxSizer(wx.HORIZONTAL)
        lang_lbl = wx.StaticText(panel, label=_("Display language:"))
        self.lang_choice = wx.Choice(
            panel,
            choices=[
                _("Both (English & Amharic)"),
                _("English only"),
                _("Amharic only"),
            ],
        )
        self.lang_choice.SetSelection(("both", "en", "am").index(self.lang_mode))
        filter_sizer.Add(lang_lbl, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        filter_sizer.Add(self.lang_choice, 0)
        sizer.Add(filter_sizer, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        hint = wx.StaticText(
            panel,
            label=_("Verses containing {id} (Enter: open, Ctrl+Enter: new tab):").format(
                id=entry["id"]
            ),
        )
        sizer.Add(hint, 0, wx.LEFT | wx.RIGHT, 8)

        self.results_list = wx.ListBox(panel, style=wx.LB_SINGLE | wx.LB_HSCROLL)
        sizer.Add(self.results_list, 1, wx.EXPAND | wx.ALL, 8)

        verse_lbl = wx.StaticText(panel, label=_("Full verse text:"))
        sizer.Add(verse_lbl, 0, wx.LEFT | wx.RIGHT, 8)

        self.verse_detail = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP | wx.TE_RICH2,
            size=(-1, 120),
        )
        sizer.Add(self.verse_detail, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        open_btn = wx.Button(panel, label=_("Open in current tab"))
        new_tab_btn = wx.Button(panel, label=_("Open in new tab"))
        close_btn = wx.Button(panel, wx.ID_CLOSE, _("Close"))
        btn_sizer.Add(open_btn, 0, wx.RIGHT, 6)
        btn_sizer.Add(new_tab_btn, 0, wx.RIGHT, 6)
        btn_sizer.Add(close_btn, 0)
        sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.BOTTOM, 8)

        panel.SetSizer(sizer)
        self._apply_font(self.summary, self.lang_choice, self.results_list, self.verse_detail)

        self.lang_choice.Bind(wx.EVT_CHOICE, self._on_lang_changed)
        open_btn.Bind(wx.EVT_BUTTON, lambda e: self._open_selected(new_tab=False))
        new_tab_btn.Bind(wx.EVT_BUTTON, lambda e: self._open_selected(new_tab=True))
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        self.results_list.Bind(wx.EVT_LISTBOX, self._on_select)
        self.results_list.Bind(wx.EVT_LISTBOX_DCLICK, lambda e: self._open_selected(new_tab=False))
        self.results_list.Bind(wx.EVT_KEY_DOWN, self._on_list_key)
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)

        self._load_occurrences()
        self.results_list.SetFocus()

    def _apply_font(self, *widgets):
        size = self.bible_frame.settings.get_setting("font_size", 12)
        for w in widgets:
            font = w.GetFont()
            font.SetPointSize(size)
            w.SetFont(font)

    def _load_occurrences(self):
        self.occurrences = self.db.get_occurrences(self.entry["id"], limit=500)
        rows = []
        for book_idx, ch, vs in self.occurrences:
            book_name = self.bible_frame.get_book_display_name(book_idx)
            am_text = (self.bible_frame.settings.get_translation_verse("Amharic", book_idx, ch, vs) or "").strip()
            en_text = (self.bible_frame.settings.get_translation_verse("English", book_idx, ch, vs) or "").strip()
            rows.append((book_name, ch, vs, am_text, en_text))
        self._occ_rows = rows
        self._render_occurrences(keep_selection=False)

    def _render_occurrences(self, keep_selection=True):
        prev_idx = self.results_list.GetSelection() if keep_selection else 0
        self.summary.SetValue(
            format_strongs_entry(self.entry, lang_mode=self.lang_mode, bible_dict_matches=self._bd_matches)
        )
        self.summary.SetInsertionPoint(0)

        items = []
        details = []
        for book_name, ch, vs, am_text, en_text in self._occ_rows:
            # Display the full verse (never truncated) in the chosen language(s)
            parts = []
            detail_lines = [f"{book_name} {ch}:{vs}"]
            if self.lang_mode == "both":
                if am_text:
                    parts.append(am_text)
                    detail_lines.append(f"{_('Amharic')}: {am_text}")
                if en_text:
                    parts.append(en_text)
                    detail_lines.append(f"{_('English (KJV)')}: {en_text}")
            elif self.lang_mode == "en":
                chosen = en_text or am_text
                if chosen:
                    parts.append(chosen)
                    label = _("English (KJV)") if en_text else _("Amharic")
                    detail_lines.append(f"{label}: {chosen}")
            else:  # "am"
                chosen = am_text or en_text
                if chosen:
                    parts.append(chosen)
                    label = _("Amharic") if am_text else _("English (KJV)")
                    detail_lines.append(f"{label}: {chosen}")

            items.append(f"{book_name} {ch}:{vs} - {' | '.join(parts)}")
            details.append("\n".join(detail_lines))

        self._occ_details = details
        self.results_list.SetItems(items)
        if items:
            sel = prev_idx if 0 <= prev_idx < len(items) else 0
            self.results_list.SetSelection(sel)
            self._on_select(None)
        else:
            self.verse_detail.SetValue("")

    def _on_lang_changed(self, event):
        sel = self.lang_choice.GetSelection()
        self.lang_mode = ("both", "en", "am")[sel if 0 <= sel < 3 else 0]
        self._render_occurrences(keep_selection=True)

    def _on_select(self, event):
        idx = self.results_list.GetSelection()
        if idx == wx.NOT_FOUND or idx >= len(self._occ_details):
            self.verse_detail.SetValue("")
            return
        self.verse_detail.SetValue(self._occ_details[idx])
        self.verse_detail.SetInsertionPoint(0)

    def _open_selected(self, new_tab=False):
        idx = self.results_list.GetSelection()
        if idx == wx.NOT_FOUND or idx >= len(self.occurrences):
            return
        book_idx, ch, vs = self.occurrences[idx]
        self.bible_frame.navigate_to_verse_link(book_idx, ch, vs, open_in_main=not new_tab)
        self.EndModal(wx.ID_OK)

    def _on_list_key(self, event):
        if event.GetKeyCode() == wx.WXK_RETURN:
            self._open_selected(new_tab=event.ControlDown())
            return
        event.Skip()

    def _on_char_hook(self, event):
        if event.GetKeyCode() == wx.WXK_ESCAPE:
            self.Close()
            return
        event.Skip()


class ConcordanceDialog(wx.Dialog):
    """Verse-level Strong's & Young's Concordance dialog (English & Amharic, Hebrew & Greek)."""

    def __init__(self, parent, bible_frame, book_idx, chapter, verse):
        self.bible_frame = bible_frame
        self.settings = bible_frame.settings
        self.db = ConcordanceDB()
        self.book_idx = int(book_idx)
        self.chapter = int(chapter)
        self.verse = int(verse)
        self.verse_data = None
        self.lang_mode = "both"

        display_size = wx.DisplaySize()
        width = int(display_size[0] * 0.9)
        height = int(display_size[1] * 0.85)
        book_name = bible_frame.get_book_display_name(self.book_idx)
        lang_label = _("Hebrew") if self.book_idx < 39 else _("Greek")
        conc_title = _("Strong's & Analytical Concordance")
        super().__init__(
            parent,
            title=f"{book_name} {self.chapter}:{self.verse} - {conc_title} ({lang_label})",
            size=(width, height),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self.Centre()

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Top controls: language view mode + word selector + occurrences button
        top_sizer = wx.BoxSizer(wx.HORIZONTAL)
        lang_lbl = wx.StaticText(panel, label=_("Display language:"))
        self.lang_choice = wx.Choice(
            panel,
            choices=[
                _("Both (English & Amharic)"),
                _("English only"),
                _("Amharic only"),
            ],
        )
        self.lang_choice.SetSelection(0)
        top_sizer.Add(lang_lbl, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        top_sizer.Add(self.lang_choice, 0, wx.RIGHT, 12)

        word_lbl = wx.StaticText(panel, label=_("Strong's word:"))
        self.word_choice = wx.Choice(panel, choices=[])
        top_sizer.Add(word_lbl, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        top_sizer.Add(self.word_choice, 1, wx.EXPAND | wx.RIGHT, 8)

        self.occ_btn = wx.Button(panel, label=_("Show all verses"))
        top_sizer.Add(self.occ_btn, 0)

        main_sizer.Add(top_sizer, 0, wx.EXPAND | wx.ALL, 8)

        # Main readable concordance text display
        self.text_display = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP | wx.TE_RICH2,
        )
        main_sizer.Add(self.text_display, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        # Bottom action buttons
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.prev_verse_btn = wx.Button(panel, label=_("Previous Verse (Alt+Left)"))
        self.next_verse_btn = wx.Button(panel, label=_("Next Verse (Alt+Right)"))
        self.copy_bilingual_btn = wx.Button(panel, label=_("Copy Verse (AM+EN)"))
        self.search_btn = wx.Button(panel, label=_("Search Concordance (Ctrl+Shift+Y)"))
        self.copy_btn = wx.Button(panel, label=_("Copy All (Ctrl+Shift+C)"))
        self.sources_btn = wx.Button(panel, label=_("Sources"))
        self.close_btn = wx.Button(panel, wx.ID_CLOSE, _("Close"))
        for b in (
            self.prev_verse_btn,
            self.next_verse_btn,
            self.copy_bilingual_btn,
            self.search_btn,
            self.copy_btn,
            self.sources_btn,
        ):
            btn_sizer.Add(b, 0, wx.RIGHT, 6)
        btn_sizer.Add(self.close_btn, 0)
        main_sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.BOTTOM, 8)

        panel.SetSizer(main_sizer)
        self._apply_font()

        self.lang_choice.Bind(wx.EVT_CHOICE, self.on_lang_changed)
        self.occ_btn.Bind(wx.EVT_BUTTON, self.on_show_occurrences)
        self.prev_verse_btn.Bind(wx.EVT_BUTTON, lambda e: self.step_verse(-1))
        self.next_verse_btn.Bind(wx.EVT_BUTTON, lambda e: self.step_verse(1))
        self.copy_bilingual_btn.Bind(wx.EVT_BUTTON, self.on_copy_bilingual)
        self.search_btn.Bind(wx.EVT_BUTTON, self.on_open_search)
        self.copy_btn.Bind(wx.EVT_BUTTON, self.on_copy)
        self.sources_btn.Bind(wx.EVT_BUTTON, self.on_show_sources)
        self.close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)

        self.load_data()
        self.text_display.SetFocus()

    def _apply_font(self):
        font_size = self.settings.get_setting("font_size", 12)
        for ctrl in (self.text_display, self.lang_choice, self.word_choice):
            font = ctrl.GetFont()
            font.SetPointSize(font_size)
            ctrl.SetFont(font)

    def load_data(self):
        if not self.db.is_available():
            self.text_display.SetValue(
                _("Concordance data folder (bibleData/concordance) not found.")
            )
            self.occ_btn.Disable()
            return

        self.verse_data = self.db.get_verse(self.book_idx, self.chapter, self.verse)
        if not self.verse_data:
            self.text_display.SetValue(
                _("No concordance data found for this verse.")
            )
            self.occ_btn.Disable()
            return

        entries = self.verse_data["entries"]
        word_items = [
            f"{e['id']} - {e.get('lemma', '')} ({e.get('translit', '')})"
            for e in entries
        ]
        self.word_choice.SetItems(word_items)
        if word_items:
            self.word_choice.SetSelection(0)
            self.occ_btn.Enable(True)
        else:
            self.occ_btn.Disable()

        self.render_text()

    def render_text(self):
        if not self.verse_data:
            return
        book_name = self.bible_frame.get_book_display_name(self.book_idx)
        orig_lang = _("Hebrew (Old Testament)") if self.book_idx < 39 else _("Greek (New Testament)")
        am_verse = self.settings.get_translation_verse("Amharic", self.book_idx, self.chapter, self.verse)
        en_verse = self.settings.get_translation_verse("English", self.book_idx, self.chapter, self.verse)
        kjv_strongs = self.verse_data.get("kjv_strongs", "")

        lines = [
            f"{book_name} {self.chapter}:{self.verse} [{orig_lang}]",
            "=" * 60,
            "",
        ]

        if self.lang_mode in ("both", "am"):
            lines.append(_("--- Amharic Bible ---"))
            lines.append(am_verse if am_verse else _("(Amharic verse not found)"))
            lines.append("")

        if self.lang_mode in ("both", "en"):
            lines.append(_("--- English (KJV) ---"))
            lines.append(en_verse if en_verse else _("(KJV verse not found)"))
            lines.append("")
            lines.append(_("--- KJV Tagged with Strong's Numbers ---"))
            lines.append(kjv_strongs)
            lines.append("")

        lines.append(_("--- Strong's Hebrew/Greek Words in This Verse ---"))
        lines.append("")
        entries = self.verse_data.get("entries", [])
        if entries:
            for e in entries:
                bd_matches = self.db.get_bible_dict_matches(e.get("amharic_gloss") or "")
                lines.append(format_strongs_entry(e, lang_mode=self.lang_mode, bible_dict_matches=bd_matches))
                lines.append("")
        else:
            lines.append(_("No Strong's numbers tagged for this verse."))

        lines.append("-" * 60)
        lines.append(
            _("Note: Amharic word meanings combine the Amharic Bible Dictionary (fasik1377, Ge'ez letters ሀ–መ) "
              "with the open-source English–Amharic lexicon (ahun.sqlite & NMSU-Say) alongside the authoritative Amharic Bible verse above.")
        )

        self.text_display.SetValue("\n".join(lines))
        self.text_display.SetInsertionPoint(0)

    def on_lang_changed(self, event):
        sel = self.lang_choice.GetSelection()
        self.lang_mode = ("both", "en", "am")[sel if 0 <= sel < 3 else 0]
        self.render_text()

    def on_show_occurrences(self, event):
        if not self.verse_data:
            return
        idx = self.word_choice.GetSelection()
        entries = self.verse_data.get("entries", [])
        if idx == wx.NOT_FOUND or idx >= len(entries):
            return
        entry = entries[idx]
        dlg = OccurrencesDialog(self, self.bible_frame, self.db, entry)
        result = dlg.ShowModal()
        dlg.Destroy()
        if result == wx.ID_OK:
            self.Close()

    def on_open_search(self, event):
        dlg = ConcordanceSearchDialog(self, self.bible_frame)
        result = dlg.ShowModal()
        dlg.Destroy()
        if result == wx.ID_OK:
            self.Close()

    def step_verse(self, delta):
        """Move to the previous (-1) or next (+1) verse inside the concordance dialog."""
        next_ref = self.db.step_verse_ref(self.book_idx, self.chapter, self.verse, delta)
        if not next_ref:
            ui.message(_("No more verses in this direction."))
            return
        self.book_idx, self.chapter, self.verse = next_ref
        book_name = self.bible_frame.get_book_display_name(self.book_idx)
        lang_label = _("Hebrew") if self.book_idx < 39 else _("Greek")
        conc_title = _("Strong's & Analytical Concordance")
        self.SetTitle(f"{book_name} {self.chapter}:{self.verse} - {conc_title} ({lang_label})")
        self.load_data()
        ui.message(f"{book_name} {self.chapter}:{self.verse}")

    def on_copy_bilingual(self, event):
        if not self.verse_data:
            return
        book_name = self.bible_frame.get_book_display_name(self.book_idx)
        am = self.settings.get_translation_verse("Amharic", self.book_idx, self.chapter, self.verse)
        en = self.settings.get_translation_verse("English", self.book_idx, self.chapter, self.verse)
        parts = [f"{book_name} {self.chapter}:{self.verse}"]
        if am:
            parts.append(f"AM: {am}")
        if en:
            parts.append(f"KJV: {en}")
        text = "\n".join(parts)
        if wx.TheClipboard.Open():
            wx.TheClipboard.SetData(wx.TextDataObject(text))
            wx.TheClipboard.Close()
            ui.message(_("Copied."))

    def on_copy(self, event):
        text = self.text_display.GetValue()
        if text and wx.TheClipboard.Open():
            wx.TheClipboard.SetData(wx.TextDataObject(text))
            wx.TheClipboard.Close()
            ui.message(_("Copied."))

    def on_show_sources(self, event):
        meta = self.db.get_metadata()
        msg_lines = [
            _("Concordance Data Sources & Licenses:"),
            "",
            f"- {meta.get('strongs_source', '')}",
            f"  {meta.get('strongs_url', '')}",
            "",
            f"- {meta.get('kjv_strongs_source', '')}",
            f"  {meta.get('kjv_strongs_url', '')}",
            "",
            f"- {meta.get('analytical_source', '')}",
            "",
            f"- {meta.get('amharic_bible_dict_source', '')}",
            f"  {meta.get('amharic_bible_dict_url', '')}",
            "",
            f"- {meta.get('en_am_source', '')}",
            f"  {meta.get('en_am_url', '')}",
        ]
        wx.MessageBox(
            "\n".join(msg_lines),
            _("Concordance Sources"),
            wx.OK | wx.ICON_INFORMATION,
            parent=self,
        )

    def on_char_hook(self, event):
        key = event.GetKeyCode()
        ctrl = event.ControlDown()
        shift = event.ShiftDown()
        alt = event.AltDown()
        if key == wx.WXK_ESCAPE:
            self.Close()
            return
        if alt and key == wx.WXK_LEFT:
            self.step_verse(-1)
            return
        if alt and key == wx.WXK_RIGHT:
            self.step_verse(1)
            return
        if ctrl and shift and key == ord("C"):
            self.on_copy(None)
            return
        if ctrl and shift and key == ord("Y"):
            self.on_open_search(None)
            return
        if key == wx.WXK_F1:
            msg = _(
                "Concordance Hotkeys:\n"
                "Tab / Shift+Tab: Move between controls\n"
                "Alt+Left / Alt+Right: Previous / Next verse\n"
                "Ctrl+Shift+C: Copy all concordance notes\n"
                "Ctrl+Shift+Y: Open Concordance Search\n"
                "Esc: Close dialog"
            )
            wx.MessageBox(msg, _("Concordance Help"), wx.OK | wx.ICON_INFORMATION, parent=self)
            return
        event.Skip()


class ConcordanceSearchDialog(wx.Dialog):
    """Search Analytical Concordance (Young's method) & Strong's Hebrew/Greek offline."""

    def __init__(self, parent, bible_frame):
        self.bible_frame = bible_frame
        self.settings = bible_frame.settings
        self.db = ConcordanceDB()
        self.results = []
        self.mode = "analytical"
        self.lang_mode = "both"

        display_size = wx.DisplaySize()
        width = int(display_size[0] * 0.85)
        height = int(display_size[1] * 0.8)
        super().__init__(
            parent,
            title=_("Search Strong's & Analytical Concordance"),
            size=(width, height),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self.Centre()

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        row1 = wx.BoxSizer(wx.HORIZONTAL)
        lbl = wx.StaticText(panel, label=_("Search query (English word, H#, G#, Hebrew, Greek, or Amharic):"))
        self.query_ctrl = wx.TextCtrl(panel, style=wx.TE_PROCESS_ENTER)
        self.search_btn = wx.Button(panel, label=_("Search"))
        row1.Add(lbl, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        row1.Add(self.query_ctrl, 1, wx.EXPAND | wx.RIGHT, 5)
        row1.Add(self.search_btn, 0)
        main_sizer.Add(row1, 0, wx.EXPAND | wx.ALL, 8)

        row2 = wx.BoxSizer(wx.HORIZONTAL)
        scope_lbl = wx.StaticText(panel, label=_("Scope:"))
        self.scope_choice = wx.Choice(
            panel,
            choices=[
                _("Analytical Concordance (English Word -> Hebrew/Greek Roots)"),
                _("Strong's Hebrew & Greek Lexicon"),
                _("Strong's Hebrew only (H)"),
                _("Strong's Greek only (G)"),
                _("Amharic Bible Dictionary (መጽሐፍ ቅዱስ መዝገበ ቃላት)"),
            ],
        )
        self.scope_choice.SetSelection(0)
        row2.Add(scope_lbl, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        row2.Add(self.scope_choice, 0, wx.RIGHT, 12)

        lang_lbl = wx.StaticText(panel, label=_("Display language:"))
        self.lang_choice = wx.Choice(
            panel,
            choices=[
                _("Both (English & Amharic)"),
                _("English only"),
                _("Amharic only"),
            ],
        )
        self.lang_choice.SetSelection(0)
        row2.Add(lang_lbl, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        row2.Add(self.lang_choice, 0)
        main_sizer.Add(row2, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        self.results_list = wx.ListBox(panel, style=wx.LB_SINGLE | wx.LB_HSCROLL)
        main_sizer.Add(self.results_list, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        self.detail_text = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP | wx.TE_RICH2,
            size=(-1, 160),
        )
        main_sizer.Add(self.detail_text, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.action_btn = wx.Button(panel, label=_("Show Occurrences"))
        close_btn = wx.Button(panel, wx.ID_CLOSE, _("Close"))
        btn_sizer.Add(self.action_btn, 0, wx.RIGHT, 8)
        btn_sizer.Add(close_btn, 0)
        main_sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.BOTTOM, 8)

        panel.SetSizer(main_sizer)
        self._apply_font()

        self.query_ctrl.Bind(wx.EVT_TEXT_ENTER, self.on_search)
        self.search_btn.Bind(wx.EVT_BUTTON, self.on_search)
        self.lang_choice.Bind(wx.EVT_CHOICE, self.on_lang_changed)
        self.results_list.Bind(wx.EVT_LISTBOX, self.on_select)
        self.results_list.Bind(wx.EVT_LISTBOX_DCLICK, self.on_action)
        self.results_list.Bind(wx.EVT_KEY_DOWN, self.on_list_key)
        self.action_btn.Bind(wx.EVT_BUTTON, self.on_action)
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)

        self.query_ctrl.SetFocus()

    def _apply_font(self):
        size = self.settings.get_setting("font_size", 12)
        for ctrl in (self.query_ctrl, self.scope_choice, self.lang_choice, self.results_list, self.detail_text):
            font = ctrl.GetFont()
            font.SetPointSize(size)
            ctrl.SetFont(font)

    def _format_result_item(self, e):
        if self.mode == "bible_dict":
            return f"{e['term']} - {e['definition']}"
        gloss = (e.get("amharic_gloss") or "").strip()
        sdef = (e.get("strongs_def") or "").strip()
        if self.mode == "analytical":
            lang_tag = "H" if e["lang"] == "H" else "G"
            head = f"{e['en_word']} -> {e['id']} ({lang_tag}) {e.get('lemma', '')} [{e.get('translit', '')}] x{e['pair_count']}"
        else:
            head = f"{e['id']} {e.get('lemma', '')} [{e.get('translit', '')}] ({e['occurrences']})"
        if self.lang_mode == "en":
            return f"{head} - {sdef}" if sdef else head
        if self.lang_mode == "am":
            body = gloss or sdef
            return f"{head} - {body}" if body else head
        # both
        label = f"{head} - {sdef}" if sdef else head
        if gloss:
            label += f" | {gloss}"
        return label

    def _render_results(self, keep_selection=False):
        if not self.results:
            self.results_list.SetItems([])
            self.detail_text.SetValue("")
            return
        prev_idx = self.results_list.GetSelection() if keep_selection else 0
        items = [self._format_result_item(e) for e in self.results]
        self.results_list.SetItems(items)
        sel = prev_idx if 0 <= prev_idx < len(items) else 0
        self.results_list.SetSelection(sel)
        self.on_select(None)

    def on_lang_changed(self, event):
        sel = self.lang_choice.GetSelection()
        self.lang_mode = ("both", "en", "am")[sel if 0 <= sel < 3 else 0]
        if self.results:
            self._render_results(keep_selection=True)

    def on_search(self, event):
        if not self.db.is_available():
            ui.message(_("Concordance database not found."))
            return
        query = self.query_ctrl.GetValue().strip()
        if not query:
            ui.message(_("Please enter text to search."))
            return

        sel = self.scope_choice.GetSelection()
        if sel == 4:
            self.mode = "bible_dict"
            self.action_btn.SetLabel(_("Read Entry"))
            self.results = self.db.search_bible_dict_am(query, limit=150)
            self._render_results(keep_selection=False)
            if self.results:
                self.results_list.SetFocus()
                ui.message(_("{count} entries found.").format(count=len(self.results)))
            else:
                ui.message(_("No results found."))
        elif sel == 0 and not re.match(r"^[HG]\d+$", query.upper()) and not any("\u1200" <= c <= "\u137f" for c in query):
            self.mode = "analytical"
            self.action_btn.SetLabel(_("Show Occurrences"))
            self.results = self.db.search_analytical(query, lang_filter="ALL", limit=150)
            self._render_results(keep_selection=False)
            if self.results:
                self.results_list.SetFocus()
                ui.message(_("{count} roots found.").format(count=len(self.results)))
            else:
                ui.message(_("No results found."))
        else:
            self.mode = "strongs"
            self.action_btn.SetLabel(_("Show Occurrences"))
            lang_filter = "ALL" if sel in (0, 1) else ("H" if sel == 2 else "G")
            self.results = self.db.search_strongs(query, lang_filter=lang_filter, limit=150)
            self._render_results(keep_selection=False)
            if self.results:
                self.results_list.SetFocus()
                ui.message(_("{count} entries found.").format(count=len(self.results)))
            else:
                ui.message(_("No results found."))

    def on_select(self, event):
        idx = self.results_list.GetSelection()
        if idx == wx.NOT_FOUND or idx >= len(self.results):
            return
        entry = self.results[idx]
        if self.mode == "bible_dict":
            text = f"{entry['term']}\n{'=' * 40}\n{_('Amharic Bible Dictionary')}:\n{entry['definition']}"
            self.detail_text.SetValue(text)
            self.detail_text.SetInsertionPoint(0)
            return
        bd_matches = self.db.get_bible_dict_matches(entry.get("amharic_gloss") or "")
        text = format_strongs_entry(entry, lang_mode=self.lang_mode, bible_dict_matches=bd_matches)
        if self.mode == "analytical":
            prefix = _("Analytical match: '{word}' translated from {id} ({count} times)\n\n").format(
                word=entry.get("en_word", ""),
                id=entry["id"],
                count=entry.get("pair_count", 0),
            )
            text = prefix + text
        self.detail_text.SetValue(text)
        self.detail_text.SetInsertionPoint(0)

    def on_action(self, event):
        idx = self.results_list.GetSelection()
        if idx == wx.NOT_FOUND or idx >= len(self.results):
            return
        if self.mode == "bible_dict":
            entry = self.results[idx]
            wx.MessageBox(
                entry["definition"],
                f"{entry['term']} - {_('Amharic Bible Dictionary')}",
                wx.OK | wx.ICON_INFORMATION,
                parent=self,
            )
            return
        dlg = OccurrencesDialog(self, self.bible_frame, self.db, self.results[idx], lang_mode=self.lang_mode)
        res = dlg.ShowModal()
        dlg.Destroy()
        if res == wx.ID_OK:
            self.EndModal(wx.ID_OK)

    def on_list_key(self, event):
        if event.GetKeyCode() == wx.WXK_RETURN:
            self.on_action(None)
            return
        event.Skip()

    def on_char_hook(self, event):
        if event.GetKeyCode() == wx.WXK_ESCAPE:
            self.Close()
            return
        event.Skip()
