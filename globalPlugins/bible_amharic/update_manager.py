import addonHandler
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
import winsound
import core
import globalVars
import gui
import ui
import wx

addonHandler.initTranslation()


def _parse_version(version_str):
    """Parse version string like '2026.04.23' or 'v2026.12.25-beta' into numeric tuple."""
    if not version_str:
        return (0,)
    cleaned = str(version_str).strip().lstrip("vV")
    parts = re.findall(r"\d+", cleaned)
    return tuple(int(p) for p in parts) if parts else (0,)


LATEST_RELEASE_URL = "https://api.github.com/repos/woreda/nvda-bible-amharic-concordance/releases/latest"
GITHUB_HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "nvda-bible-amharic-concordance",
}


class UpdateManager:
    def __init__(self, plugin_instance):
        self.plugin_instance = plugin_instance
        self.pending_update = None

    def check_for_updates(self, is_start=False, callback=None):
        try:
            current_addon = addonHandler.getCodeAddon()
            current_version = current_addon.manifest["version"]
            current_version_tuple = _parse_version(current_version)

            req = urllib.request.Request(LATEST_RELEASE_URL, headers=GITHUB_HEADERS)
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Unexpected response from GitHub releases API.")

            tag_name = data.get('tag_name', '')
            last_version_str = tag_name.lstrip('vV')
            last_version_tuple = _parse_version(last_version_str)
            release_notes = data.get('body') or _("No release notes available.")

            download_url = None
            for asset in data.get('assets', []):
                if asset.get('name', '').endswith('.nvda-addon'):
                    download_url = asset.get('browser_download_url')
                    break

            if not download_url:
                if not is_start:
                    wx.CallAfter(gui.messageBox,
                                _("Could not find addon file in release"),
                                _("Update Error"), wx.OK | wx.ICON_ERROR)
                return

            if last_version_tuple > current_version_tuple:
                if callback:
                    callback(last_version_str, download_url, release_notes)
                else:
                    wx.CallAfter(self.show_update_dialog, last_version_str, download_url, release_notes)
            elif not is_start:
                wx.CallAfter(gui.messageBox,
                            _("No updates available"),
                            _("Bible Amharic Update"), wx.OK | wx.ICON_INFORMATION)
        except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError, KeyError) as e:
            if not is_start:
                wx.CallAfter(gui.messageBox,
                            _("Update check failed: ") + str(e),
                            _("Update Error"), wx.OK | wx.ICON_ERROR)

    def prompt_restart_dialog(self):
        def on_response():
            dlg = wx.MessageDialog(
                None,
                _("Changes have been made to the add-ons. To apply them, NVDA must be restarted. Would you like to restart it now?"),
                _("Restart NVDA"),
                wx.YES_NO | wx.ICON_QUESTION
            )
            result = dlg.ShowModal()
            dlg.Destroy()
            if result == wx.ID_YES:
                core.restart()
        wx.CallAfter(on_response)

    def play_beep_loop(self, stop_event):
        while not stop_event.is_set():
            try:
                winsound.Beep(500, 100)
            except RuntimeError:
                pass
            time.sleep(1)

    def download_and_install(self, version, download_url):
        stop_beep = threading.Event()
        beep_thread = threading.Thread(target=self.play_beep_loop, args=(stop_beep,), daemon=True)
        beep_thread.start()
        temp_path = os.path.join(globalVars.appArgs.configPath, "bible_amharic_update.nvda-addon")
        try:
            req = urllib.request.Request(
                download_url,
                headers={"User-Agent": GITHUB_HEADERS["User-Agent"]},
            )
            with urllib.request.urlopen(req, timeout=60) as response:
                addon_bytes = response.read()

            os.makedirs(os.path.dirname(temp_path), exist_ok=True)
            with open(temp_path, "wb") as f:
                f.write(addon_bytes)

            cur_addon = addonHandler.getCodeAddon()
            bundle = addonHandler.AddonBundle(temp_path)
            if cur_addon:
                cur_addon.requestRemove()
            addonHandler.installAddonBundle(bundle)

            wx.CallAfter(self.prompt_restart_dialog)
        except Exception as e:
            wx.CallAfter(
                gui.messageBox,
                _("Failed to install update: ") + str(e),
                _("Error"),
                wx.OK | wx.ICON_ERROR
            )
        finally:
            stop_beep.set()
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass

    def show_update_dialog(self, version, download_url, release_notes=None):
        dlg = UpdateDialog(gui.mainFrame, version, download_url, self, release_notes)
        dlg.ShowModal()

class UpdateDialog(wx.Dialog):
    def __init__(self, parent, version, download_url, update_manager, release_notes=None):
        title = _("Bible update")
        super().__init__(parent, title=title, size=(500, 400))
        self.version = version
        self.download_url = download_url
        self.update_manager = update_manager
        self.plugin_instance = getattr(update_manager, "plugin_instance", None)

        if release_notes:
            self.release_notes = f"{_('Version:')} {version}\n\n{_('What is new:')}\n{release_notes}"
        else:
            self.release_notes = f"{_('Version:')} {version}\n\n{_('What is new:')}\n{_('No release notes available.')}"

        main_sizer = wx.BoxSizer(wx.VERTICAL)

        text = wx.StaticText(
            self,
            label=_("A new version is available! Would you like to update?")
        )
        main_sizer.Add(text, 0, wx.ALL, 10)

        notes_text = wx.TextCtrl(
            self,
            value=self.release_notes,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2 | wx.HSCROLL,
            size=(-1, 150)
        )
        main_sizer.Add(notes_text, 0, wx.ALL | wx.EXPAND, 5)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.btn_yes = wx.Button(self, wx.ID_YES, label=_("Yes, update"))
        self.btn_no = wx.Button(self, wx.ID_NO, label=_("No, not now"))
        btn_sizer.Add(self.btn_yes, 0, wx.RIGHT, 5)
        btn_sizer.Add(self.btn_no, 0, wx.LEFT, 5)
        main_sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.BOTTOM, 10)

        self.SetSizer(main_sizer)
        self.Centre()
        self.Raise()
        self.btn_yes.SetFocus()
        self.btn_yes.Bind(wx.EVT_BUTTON, self.on_yes)
        self.btn_no.Bind(wx.EVT_BUTTON, self.on_no)
        self.Bind(wx.EVT_CLOSE, self.on_no)

    def on_yes(self, event):
        self.Destroy()
        threading.Thread(
            target=self.update_manager.download_and_install,
            args=(self.version, self.download_url),
            daemon=True
        ).start()
        wx.CallLater(100, ui.message, _("Please wait, application update in progress."))

    def on_no(self, event):
        self.Destroy()
        if self.plugin_instance and getattr(self.plugin_instance, "_bible_frame", None) is None:
            self.plugin_instance.openBibleWindow()
