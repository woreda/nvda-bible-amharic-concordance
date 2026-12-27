import addonHandler
import ui
import wx

addonHandler.initTranslation()


class BookmarksDialog(wx.Dialog):
    """Accessible manager for saved Bible bookmarks and personal verse notes."""

    def __init__(self, parent, bible_frame):
        self.bible_frame = bible_frame
        self.settings = bible_frame.settings
        self.entries = []

        display_size = wx.DisplaySize()
        width = int(display_size[0] * 0.8)
        height = int(display_size[1] * 0.75)
        super().__init__(
            parent,
            title=_("Bookmarks & Notes"),
            size=(width, height),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self.Centre()

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        hint = wx.StaticText(
            panel,
            label=_("Saved bookmarks & notes (Enter: open, Ctrl+Enter: new tab, Delete: remove):"),
        )
        main_sizer.Add(hint, 0, wx.ALL, 8)

        self.list_box = wx.ListBox(panel, style=wx.LB_SINGLE)
        main_sizer.Add(self.list_box, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        note_lbl = wx.StaticText(panel, label=_("Note for selected verse:"))
        main_sizer.Add(note_lbl, 0, wx.LEFT | wx.RIGHT, 8)

        self.note_ctrl = wx.TextCtrl(panel, style=wx.TE_MULTILINE, size=(-1, 100))
        main_sizer.Add(self.note_ctrl, 0, wx.EXPAND | wx.ALL, 8)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.open_btn = wx.Button(panel, label=_("Open"))
        self.new_tab_btn = wx.Button(panel, label=_("Open in new tab"))
        self.save_note_btn = wx.Button(panel, label=_("Save note"))
        self.delete_btn = wx.Button(panel, label=_("Delete"))
        self.export_btn = wx.Button(panel, label=_("Export to text file"))
        close_btn = wx.Button(panel, wx.ID_CLOSE, _("Close"))
        for b in (
            self.open_btn,
            self.new_tab_btn,
            self.save_note_btn,
            self.delete_btn,
            self.export_btn,
        ):
            btn_sizer.Add(b, 0, wx.RIGHT, 6)
        btn_sizer.Add(close_btn, 0)
        main_sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.BOTTOM, 8)

        panel.SetSizer(main_sizer)
        self._apply_font()

        self.list_box.Bind(wx.EVT_LISTBOX, self.on_select)
        self.list_box.Bind(wx.EVT_LISTBOX_DCLICK, lambda e: self.on_open(new_tab=False))
        self.list_box.Bind(wx.EVT_KEY_DOWN, self.on_list_key)
        self.open_btn.Bind(wx.EVT_BUTTON, lambda e: self.on_open(new_tab=False))
        self.new_tab_btn.Bind(wx.EVT_BUTTON, lambda e: self.on_open(new_tab=True))
        self.save_note_btn.Bind(wx.EVT_BUTTON, self.on_save_note)
        self.delete_btn.Bind(wx.EVT_BUTTON, self.on_delete)
        self.export_btn.Bind(wx.EVT_BUTTON, self.on_export)
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)

        self.refresh_list()
        self.list_box.SetFocus()

    def _apply_font(self):
        size = self.settings.get_setting("font_size", 12)
        for ctrl in (self.list_box, self.note_ctrl):
            font = ctrl.GetFont()
            font.SetPointSize(size)
            ctrl.SetFont(font)

    def refresh_list(self, keep_key=None):
        bookmarks = self.settings.get_bookmarks()
        notes = self.settings.get_all_notes()
        all_keys = sorted(
            set(bookmarks) | set(notes.keys()),
            key=lambda ref: tuple(int(p) for p in ref.split(".")),
        )
        self.entries = all_keys
        items = []
        sel_idx = 0
        for i, ref in enumerate(all_keys):
            parts = ref.split(".")
            if len(parts) != 3:
                continue
            b_idx, ch, vs = int(parts[0]), int(parts[1]), int(parts[2])
            bname = self.bible_frame.get_book_display_name(b_idx)
            am = self.settings.get_translation_verse("Amharic", b_idx, ch, vs)
            en = self.settings.get_translation_verse("English", b_idx, ch, vs)
            snippet = (am or en or "").strip()
            if len(snippet) > 65:
                snippet = snippet[:62] + "..."
            tags = []
            if ref in bookmarks:
                tags.append(_("Bookmark"))
            if notes.get(ref):
                tags.append(_("Note"))
            tag_str = f"[{', '.join(tags)}] " if tags else ""
            items.append(f"{tag_str}{bname} {ch}:{vs} - {snippet}")
            if ref == keep_key:
                sel_idx = i

        self.list_box.SetItems(items)
        if items:
            self.list_box.SetSelection(sel_idx)
            self.on_select(None)
        else:
            self.note_ctrl.SetValue("")
        has_items = bool(items)
        for b in (self.open_btn, self.new_tab_btn, self.save_note_btn, self.delete_btn, self.export_btn):
            b.Enable(has_items)

    def _current_ref(self):
        idx = self.list_box.GetSelection()
        if idx == wx.NOT_FOUND or idx >= len(self.entries):
            return None
        return self.entries[idx]

    def on_select(self, event):
        ref = self._current_ref()
        if not ref:
            self.note_ctrl.SetValue("")
            return
        self.note_ctrl.SetValue(self.settings.get_verse_note(ref))

    def on_open(self, new_tab=False):
        ref = self._current_ref()
        if not ref:
            return
        b_idx, ch, vs = [int(p) for p in ref.split(".")]
        self.bible_frame.navigate_to_verse_link(b_idx, ch, vs, open_in_main=not new_tab)
        self.EndModal(wx.ID_OK)

    def on_save_note(self, event):
        ref = self._current_ref()
        if not ref:
            return
        note = self.note_ctrl.GetValue().strip()
        self.settings.set_verse_note(ref, note)
        self.refresh_list(keep_key=ref)
        ui.message(_("Note saved."))

    def on_delete(self, event):
        ref = self._current_ref()
        if not ref:
            return
        self.settings.remove_bookmark(ref)
        self.settings.set_verse_note(ref, "")
        self.refresh_list()
        ui.message(_("Removed."))

    def on_export(self, event):
        if not self.entries:
            return
        dlg = wx.FileDialog(
            self,
            message=_("Export bookmarks and notes"),
            defaultFile="ethiopic-bible-bookmarks.txt",
            wildcard=_("Text files (*.txt)|*.txt"),
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
        )
        if dlg.ShowModal() == wx.ID_OK:
            path = dlg.GetPath()
            lines = []
            for ref in self.entries:
                b_idx, ch, vs = [int(p) for p in ref.split(".")]
                bname = self.bible_frame.get_book_display_name(b_idx)
                am = self.settings.get_translation_verse("Amharic", b_idx, ch, vs)
                en = self.settings.get_translation_verse("English", b_idx, ch, vs)
                note = self.settings.get_verse_note(ref)
                lines.append(f"{bname} {ch}:{vs}")
                if am:
                    lines.append(f"  Amharic: {am}")
                if en:
                    lines.append(f"  English: {en}")
                if note:
                    lines.append(f"  Note: {note}")
                lines.append("")
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines))
                ui.message(_("Exported."))
            except OSError as e:
                wx.MessageBox(str(e), _("Error"), wx.OK | wx.ICON_ERROR, parent=self)
        dlg.Destroy()

    def on_list_key(self, event):
        code = event.GetKeyCode()
        if code == wx.WXK_RETURN:
            self.on_open(new_tab=event.ControlDown())
            return
        if code == wx.WXK_DELETE:
            self.on_delete(None)
            return
        event.Skip()

    def on_char_hook(self, event):
        if event.GetKeyCode() == wx.WXK_ESCAPE:
            self.Close()
            return
        event.Skip()
