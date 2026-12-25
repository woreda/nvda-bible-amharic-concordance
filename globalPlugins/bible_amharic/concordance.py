import os
import re
import sqlite3
import threading

import addonHandler
import ui
import wx

addonHandler.initTranslation()

PLUGIN_DIR = os.path.dirname(__file__)
CONCORDANCE_DB_PATH = os.path.join(PLUGIN_DIR, "bibleData", "concordance.db")


class ConcordanceDB:
    """Thread-safe offline SQLite reader for Strong's & Analytical (Young's-style) Concordance data."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls, db_path=CONCORDANCE_DB_PATH):
        with cls._lock:
            if cls._instance is None or cls._instance.db_path != db_path:
                inst = super().__new__(cls)
                inst.db_path = db_path
                inst._local = threading.local()
                cls._instance = inst
            return cls._instance

    def is_available(self):
        return os.path.exists(self.db_path)

    def _get_conn(self):
        conn = getattr(self._local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            self._local.conn = conn
        return conn

    def get_verse(self, book_idx, chapter, verse):
        """Return dict with kjv_strongs and list of Strong's entries for a verse."""
        if not self.is_available():
            return None
        conn = self._get_conn()
        row = conn.execute(
            "SELECT kjv_strongs, strongs_nums FROM verses "
            "WHERE book = ? AND chapter = ? AND verse = ?",
            (int(book_idx), int(chapter), int(verse)),
        ).fetchone()
        if not row:
            return None

        nums = [n for n in (row["strongs_nums"] or "").split(",") if n]
        entries = []
        if nums:
            placeholders = ",".join("?" for _ in nums)
            found = conn.execute(
                f"SELECT id, lang, lemma, translit, pron, derivation, "
                f"strongs_def, kjv_def, amharic_gloss, occurrences "
                f"FROM strongs WHERE id IN ({placeholders})",
                nums,
            ).fetchall()
            by_id = {r["id"]: dict(r) for r in found}
            entries = [by_id[n] for n in nums if n in by_id]

        return {
            "book": int(book_idx),
            "chapter": int(chapter),
            "verse": int(verse),
            "kjv_strongs": row["kjv_strongs"],
            "strongs_nums": nums,
            "entries": entries,
        }

    def get_strongs_entry(self, strongs_id):
        if not self.is_available() or not strongs_id:
            return None
        sid = strongs_id.strip().upper()
        m = re.match(r"^([HG])0*(\d+)$", sid)
        if not m:
            return None
        sid = f"{m.group(1)}{int(m.group(2))}"
        row = self._get_conn().execute(
            "SELECT id, lang, lemma, translit, pron, derivation, "
            "strongs_def, kjv_def, amharic_gloss, occurrences "
            "FROM strongs WHERE id = ?",
            (sid,),
        ).fetchone()
        return dict(row) if row else None

    def get_occurrences(self, strongs_id, limit=500):
        """Return list of (book_idx, chapter, verse) tuples where Strong's ID occurs."""
        if not self.is_available():
            return []
        sid = strongs_id.strip().upper()
        rows = self._get_conn().execute(
            "SELECT ref_int FROM occurrences WHERE strongs_id = ? "
            "ORDER BY ref_int LIMIT ?",
            (sid, int(limit)),
        ).fetchall()
        results = []
        for r in rows:
            ref = r["ref_int"]
            book = ref // 1000000
            chapter = (ref % 1000000) // 1000
            verse = ref % 1000
            results.append((book, chapter, verse))
        return results

    def search_strongs(self, query, lang_filter="ALL", limit=100):
        """Search Strong's Hebrew/Greek entries by ID, lemma, English, or Amharic."""
        if not self.is_available() or not query:
            return []
        q = query.strip()
        if not q:
            return []
        conn = self._get_conn()

        # Exact Strong's ID lookup (e.g. H7225, G26)
        m = re.match(r"^([HG])0*(\d+)$", q.upper())
        if m:
            sid = f"{m.group(1)}{int(m.group(2))}"
            entry = self.get_strongs_entry(sid)
            return [entry] if entry else []

        like = f"%{q}%"
        params = []
        lang_clause = ""
        if lang_filter in ("H", "G"):
            lang_clause = "AND lang = ? "
            params.append(lang_filter)

        # If Amharic characters are present, search amharic_gloss AND reverse-lookup en_am_gloss
        if any("\u1200" <= c <= "\u137f" for c in q):
            en_hits = [
                r["en"]
                for r in conn.execute(
                    "SELECT en FROM en_am_gloss WHERE am LIKE ? LIMIT 25",
                    (like,),
                ).fetchall()
            ]
            conds = ["amharic_gloss LIKE ?"]
            q_params = [like]
            for en_word in en_hits[:10]:
                if len(en_word) >= 3:
                    conds.append("kjv_def LIKE ?")
                    q_params.append(f"%{en_word}%")
            sql = (
                "SELECT id, lang, lemma, translit, pron, derivation, "
                "strongs_def, kjv_def, amharic_gloss, occurrences "
                f"FROM strongs WHERE ({' OR '.join(conds)}) {lang_clause}"
                "ORDER BY occurrences DESC LIMIT ?"
            )
            rows = conn.execute(sql, q_params + params + [int(limit)]).fetchall()
            return [dict(r) for r in rows]

        # General search (English, transliteration, Hebrew/Greek lemma)
        sql = (
            "SELECT id, lang, lemma, translit, pron, derivation, "
            "strongs_def, kjv_def, amharic_gloss, occurrences "
            "FROM strongs WHERE ("
            "  lemma LIKE ? OR translit LIKE ? OR kjv_def LIKE ? "
            "  OR strongs_def LIKE ? OR id LIKE ?"
            f") {lang_clause}"
            "ORDER BY occurrences DESC LIMIT ?"
        )
        rows = conn.execute(
            sql, [like, like, like, like, like] + params + [int(limit)]
        ).fetchall()
        return [dict(r) for r in rows]

    def search_analytical(self, en_word, lang_filter="ALL", limit=150):
        """Young's-style Analytical Concordance lookup:
        Given an English KJV word, return every distinct Hebrew/Greek Strong's root
        translated as that word, ordered by pair occurrence count.
        """
        if not self.is_available() or not en_word:
            return []
        w = en_word.strip().lower()
        if not w:
            return []
        conn = self._get_conn()
        params = [w]
        lang_clause = ""
        if lang_filter in ("H", "G"):
            lang_clause = "AND s.lang = ? "
            params.append(lang_filter)

        sql = (
            "SELECT a.en_word, a.count AS pair_count, "
            "s.id, s.lang, s.lemma, s.translit, s.pron, s.derivation, "
            "s.strongs_def, s.kjv_def, s.amharic_gloss, s.occurrences "
            "FROM analytical_map a JOIN strongs s ON s.id = a.strongs_id "
            f"WHERE a.en_word = ? {lang_clause}"
            "ORDER BY a.count DESC LIMIT ?"
        )
        rows = conn.execute(sql, params + [int(limit)]).fetchall()
        if not rows:
            # Prefix fallback (e.g. 'lov' -> 'love', 'loved', 'loveth')
            params = [f"{w}%"]
            if lang_filter in ("H", "G"):
                params.append(lang_filter)
            sql_like = (
                "SELECT a.en_word, a.count AS pair_count, "
                "s.id, s.lang, s.lemma, s.translit, s.pron, s.derivation, "
                "s.strongs_def, s.kjv_def, s.amharic_gloss, s.occurrences "
                "FROM analytical_map a JOIN strongs s ON s.id = a.strongs_id "
                f"WHERE a.en_word LIKE ? {lang_clause}"
                "ORDER BY a.count DESC LIMIT ?"
            )
            rows = conn.execute(sql_like, params + [int(limit)]).fetchall()
        return [dict(r) for r in rows]

    def get_metadata(self):
        if not self.is_available():
            return {}
        rows = self._get_conn().execute("SELECT key, value FROM metadata").fetchall()
        return {r["key"]: r["value"] for r in rows}


def format_strongs_entry(entry, lang_mode="both"):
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
        am_gloss_label = _("Amharic gloss (dictionary)")
        if am_gloss:
            lines.append(f"  {am_gloss_label}: {am_gloss}")
        else:
            not_avail = _("Not available")
            lines.append(f"  {am_gloss_label}: {not_avail}")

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
        # Provide English fallback when Amharic gloss is unavailable so user still gets meaning
        fallback_label = _("Meaning (English fallback)")
        lines.append(f"  {fallback_label}: {entry['strongs_def']}")

    return "\n".join(lines)


class OccurrencesDialog(wx.Dialog):
    """Analytical Concordance occurrences dialog showing every verse containing a root."""

    def __init__(self, parent, bible_frame, db, entry):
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
        self.occurrences = []

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        summary = wx.TextCtrl(
            panel,
            value=format_strongs_entry(entry, lang_mode="both"),
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP | wx.TE_RICH2,
            size=(-1, 120),
        )
        sizer.Add(summary, 0, wx.EXPAND | wx.ALL, 8)

        hint = wx.StaticText(
            panel,
            label=_("Verses containing {id} (Enter: open, Ctrl+Enter: new tab):").format(
                id=entry["id"]
            ),
        )
        sizer.Add(hint, 0, wx.LEFT | wx.RIGHT, 8)

        self.results_list = wx.ListBox(panel, style=wx.LB_SINGLE)
        sizer.Add(self.results_list, 1, wx.EXPAND | wx.ALL, 8)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        open_btn = wx.Button(panel, label=_("Open in current tab"))
        new_tab_btn = wx.Button(panel, label=_("Open in new tab"))
        close_btn = wx.Button(panel, wx.ID_CLOSE, _("Close"))
        btn_sizer.Add(open_btn, 0, wx.RIGHT, 6)
        btn_sizer.Add(new_tab_btn, 0, wx.RIGHT, 6)
        btn_sizer.Add(close_btn, 0)
        sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.BOTTOM, 8)

        panel.SetSizer(sizer)
        self._apply_font(summary, self.results_list)

        open_btn.Bind(wx.EVT_BUTTON, lambda e: self._open_selected(new_tab=False))
        new_tab_btn.Bind(wx.EVT_BUTTON, lambda e: self._open_selected(new_tab=True))
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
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
        items = []
        for book_idx, ch, vs in self.occurrences:
            book_name = self.bible_frame.get_book_display_name(book_idx)
            am_text = self.bible_frame.settings.get_translation_verse("Amharic", book_idx, ch, vs)
            en_text = self.bible_frame.settings.get_translation_verse("English", book_idx, ch, vs)
            snippet = (en_text or am_text or "").strip()
            if len(snippet) > 90:
                snippet = snippet[:87] + "..."
            items.append(f"{book_name} {ch}:{vs} - {snippet}")
        self.results_list.SetItems(items)
        if items:
            self.results_list.SetSelection(0)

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
                _("Concordance database (concordance.db) not found in bibleData.")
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
                lines.append(format_strongs_entry(e, lang_mode=self.lang_mode))
                lines.append("")
        else:
            lines.append(_("No Strong's numbers tagged for this verse."))

        lines.append("-" * 60)
        lines.append(
            _("Note: Amharic word glosses are matched from open-source English-Amharic dictionaries "
              "(CC0 / CC-BY-SA) alongside the authoritative Amharic Bible verse above.")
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
        if not self.db.is_available():
            return
        conn = self.db._get_conn()
        if delta > 0:
            row = conn.execute(
                "SELECT book, chapter, verse FROM verses "
                "WHERE (book = ? AND chapter = ? AND verse > ?) "
                "   OR (book = ? AND chapter > ?) "
                "   OR (book > ?) "
                "ORDER BY book ASC, chapter ASC, verse ASC LIMIT 1",
                (self.book_idx, self.chapter, self.verse, self.book_idx, self.chapter, self.book_idx),
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT book, chapter, verse FROM verses "
                "WHERE (book = ? AND chapter = ? AND verse < ?) "
                "   OR (book = ? AND chapter < ?) "
                "   OR (book < ?) "
                "ORDER BY book DESC, chapter DESC, verse DESC LIMIT 1",
                (self.book_idx, self.chapter, self.verse, self.book_idx, self.chapter, self.book_idx),
            ).fetchone()
        if not row:
            ui.message(_("No more verses in this direction."))
            return
        self.book_idx, self.chapter, self.verse = int(row["book"]), int(row["chapter"]), int(row["verse"])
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
            f"- {meta.get('en_am_source', '')}",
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
            ],
        )
        self.scope_choice.SetSelection(0)
        row2.Add(scope_lbl, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        row2.Add(self.scope_choice, 0)
        main_sizer.Add(row2, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        self.results_list = wx.ListBox(panel, style=wx.LB_SINGLE)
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
        self.results_list.Bind(wx.EVT_LISTBOX, self.on_select)
        self.results_list.Bind(wx.EVT_LISTBOX_DCLICK, self.on_action)
        self.results_list.Bind(wx.EVT_KEY_DOWN, self.on_list_key)
        self.action_btn.Bind(wx.EVT_BUTTON, self.on_action)
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)

        self.query_ctrl.SetFocus()

    def _apply_font(self):
        size = self.settings.get_setting("font_size", 12)
        for ctrl in (self.query_ctrl, self.results_list, self.detail_text):
            font = ctrl.GetFont()
            font.SetPointSize(size)
            ctrl.SetFont(font)

    def on_search(self, event):
        if not self.db.is_available():
            ui.message(_("Concordance database not found."))
            return
        query = self.query_ctrl.GetValue().strip()
        if not query:
            ui.message(_("Please enter text to search."))
            return

        sel = self.scope_choice.GetSelection()
        if sel == 0 and not re.match(r"^[HG]\d+$", query.upper()) and not any("\u1200" <= c <= "\u137f" for c in query):
            self.mode = "analytical"
            self.results = self.db.search_analytical(query, lang_filter="ALL", limit=150)
            items = []
            for e in self.results:
                gloss = e.get("amharic_gloss") or ""
                short_def = (e.get("strongs_def") or "")[:65]
                lang_tag = "H" if e["lang"] == "H" else "G"
                label = f"{e['en_word']} -> {e['id']} ({lang_tag}) {e.get('lemma', '')} [{e.get('translit', '')}] x{e['pair_count']} - {short_def}"
                if gloss:
                    label += f" | {gloss[:35]}"
                items.append(label)
            self.results_list.SetItems(items)
            if items:
                self.results_list.SetSelection(0)
                self.on_select(None)
                self.results_list.SetFocus()
                ui.message(_("{count} roots found.").format(count=len(items)))
            else:
                self.detail_text.SetValue("")
                ui.message(_("No results found."))
        else:
            self.mode = "strongs"
            lang_filter = "ALL" if sel in (0, 1) else ("H" if sel == 2 else "G")
            self.results = self.db.search_strongs(query, lang_filter=lang_filter, limit=150)
            items = []
            for e in self.results:
                gloss = e.get("amharic_gloss") or ""
                short_def = (e.get("strongs_def") or "")[:70]
                label = f"{e['id']} {e.get('lemma', '')} [{e.get('translit', '')}] ({e['occurrences']}) - {short_def}"
                if gloss:
                    label += f" | {gloss[:40]}"
                items.append(label)
            self.results_list.SetItems(items)
            if items:
                self.results_list.SetSelection(0)
                self.on_select(None)
                self.results_list.SetFocus()
                ui.message(_("{count} entries found.").format(count=len(items)))
            else:
                self.detail_text.SetValue("")
                ui.message(_("No results found."))

    def on_select(self, event):
        idx = self.results_list.GetSelection()
        if idx == wx.NOT_FOUND or idx >= len(self.results):
            return
        entry = self.results[idx]
        text = format_strongs_entry(entry, lang_mode="both")
        if self.mode == "analytical":
            prefix = _("Analytical match: '{word}' translated from {id} ({count} times)\n\n").format(
                word=entry.get("en_word", ""),
                id=entry["id"],
                count=entry.get("pair_count", 0),
            )
            text = prefix + text
        self.detail_text.SetValue(text)

    def on_action(self, event):
        idx = self.results_list.GetSelection()
        if idx == wx.NOT_FOUND or idx >= len(self.results):
            return
        dlg = OccurrencesDialog(self, self.bible_frame, self.db, self.results[idx])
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
