# addonCore.py

import addonHandler
import api
import config
import core
import globalPluginHandler
import globalVars
import scriptHandler
import ui
import winUser
import wx
from gui.settingsDialogs import NVDASettingsDialog
from scriptHandler import script

from . import menuDialog, nppTools, settingsStore
from .settingsPanel import AbsoluteNotepadPlusPlusPanel

addonHandler.initTranslation()

NOTEPAD_APP_NAME = "notepad++"
TAP_MARGIN_MS = 30


def _focusedNotepadModule():
	appModule = getattr(api.getFocusObject(), "appModule", None)
	if getattr(appModule, "appName", "") != NOTEPAD_APP_NAME:
		return None
	return appModule


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	scriptCategory = _("Absolute Notepad++")
	_menuTimer = None

	def __init__(self):
		super().__init__()
		if globalVars.appArgs.secure:
			return
		NVDASettingsDialog.categoryClasses.append(AbsoluteNotepadPlusPlusPanel)

	def terminate(self):
		if self._menuTimer is not None:
			self._menuTimer.Stop()
			self._menuTimer = None
		try:
			NVDASettingsDialog.categoryClasses.remove(AbsoluteNotepadPlusPlusPanel)
		except ValueError:
			pass
		super().terminate()

	def getScript(self, gesture):
		# Listed in Input Gestures everywhere, but active only while Notepad++ has focus.
		foundScript = super().getScript(gesture)
		if foundScript is not None and _focusedNotepadModule() is None:
			return None
		if foundScript is not None and not settingsStore.get("addonEnabled"):
			# Only the switch itself stays active so the add-on can be turned on again.
			return foundScript if getattr(foundScript, "__name__", "") == "script_menuOrSettings" else None
		return foundScript

	@script(
		description=_("Opens the menu; pressed twice, switches the add-on on or off; pressed three times, opens the settings"),
		gesture="kb:alt+windows+p",
	)
	def script_menuOrSettings(self, gesture):
		if self._menuTimer is not None:
			self._menuTimer.Stop()
			self._menuTimer = None
		repeatCount = scriptHandler.getLastScriptRepeatCount()
		if repeatCount >= 2:
			wx.CallAfter(menuDialog.openSettings)
			return
		delay = config.conf["keyboard"]["multiPressTimeout"] + TAP_MARGIN_MS
		if repeatCount == 1:
			self._menuTimer = core.callLater(delay, self._toggleAddon)
			return
		self._menuTimer = core.callLater(delay, self._openMenu, winUser.getForegroundWindow())

	def _toggleAddon(self):
		self._menuTimer = None
		isEnabled = not settingsStore.get("addonEnabled")
		settingsStore.update({"addonEnabled": isEnabled})
		appModule = _focusedNotepadModule()
		if appModule is not None and hasattr(appModule, "onEnabledChanged"):
			appModule.onEnabledChanged(isEnabled)
		ui.message(_("Absolute Notepad++ on") if isEnabled else _("Absolute Notepad++ off"))

	def _openMenu(self, returnWindow):
		self._menuTimer = None
		wx.CallAfter(menuDialog.showMenu, returnWindow)

	@script(description=_("Switches to the next Notepad++ window"), gesture="kb:alt+`")
	def script_nextWindow(self, gesture):
		self._cycleWindow(1)

	@script(description=_("Switches to the previous Notepad++ window"), gesture="kb:alt+shift+`")
	def script_previousWindow(self, gesture):
		self._cycleWindow(-1)

	def _cycleWindow(self, step):
		windows = nppTools.notepadWindows()
		if len(windows) < 2:
			ui.message(_("No other Notepad++ window"))
			return
		current = winUser.getForegroundWindow()
		index = windows.index(current) if current in windows else -1
		nppTools.activateWindow(windows[(index + step) % len(windows)])

	@script(description=_("Says the line number"))
	def script_sayLineNumber(self, gesture):
		self._speakDetail("line")

	@script(description=_("Says the indent level"))
	def script_sayIndentLevel(self, gesture):
		self._speakDetail("indent")

	@script(description=_("Says the column"))
	def script_sayColumn(self, gesture):
		self._speakDetail("column")

	@script(description=_("Says line number, indent level and column"))
	def script_sayLineDetails(self, gesture):
		self._speakDetail("all")

	def _speakDetail(self, kind):
		appModule = _focusedNotepadModule()
		if appModule is not None and hasattr(appModule, "speakLineDetail"):
			appModule.speakLineDetail(kind)
