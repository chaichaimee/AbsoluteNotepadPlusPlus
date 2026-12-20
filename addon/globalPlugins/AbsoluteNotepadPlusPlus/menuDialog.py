# menuDialog.py

import addonHandler
import core
import gui
import speech
import ui
import wx
from gui import settingsDialogs

from . import nppTools, settingsStore

addonHandler.initTranslation()

FIRST_ITEM_DELAY_MS = 150
ACTION_DELAY_MS = 300

TOGGLE_ITEMS = (
	("addonEnabled", _("Absolute Notepad++")),
	("sayLineNumber", _("Say line number")),
	("sayIndentLevel", _("Say indent level")),
	("sayColumn", _("Say column")),
	("bookmarkSpeech", _("Say bookmarks")),
	("sayLineCommands", _("Say line commands")),
	("sayTabStatus", _("Say tab number on switch")),
	("mouseTracking", _("Mouse tracking")),
	("sayTabAfterClose", _("Say new tab when closing a tab")),
	("moveByWordCjk", _("Move by word in Thai and CJK")),
	("fixLastBlankLine", _("Fix last blank line")),
	("rememberPosition", _("Remember last position")),
	("autoSaveOnClose", _("Save when closing")),
	("keepNewestTab", _("Keep newest tab only")),
	("ownWindowPerFile", _("Each file in its own window")),
	("fixSlowOpen", _("Fix slow file open")),
)


def _stateText(enabled):
	return _("on") if enabled else _("off")


def _toggle(name, title):
	newValue = not settingsStore.get(name)
	settingsStore.update({name: newValue})
	ui.message("{title} {state}".format(title=title, state=_stateText(newValue)))


def openSettings():
	from . import settingsPanel
	gui.mainFrame.popupSettingsDialog(settingsDialogs.NVDASettingsDialog, settingsPanel.AbsoluteNotepadPlusPlusPanel)


def buildMenuItems():
	items = []
	for name, title in TOGGLE_ITEMS:
		items.append({
			"label": "{title} {state}".format(title=title, state=_stateText(settingsStore.get(name))),
			"action": lambda name=name, title=title: _toggle(name, title),
			"restoreFocus": True,
		})
	items.append({"label": _("Settings"), "action": openSettings, "restoreFocus": False})
	return items


class NppMenuDialog(wx.Dialog):
	def __init__(self, parent, items):
		super().__init__(parent, title="", style=wx.BORDER_SIMPLE | wx.STAY_ON_TOP | wx.FRAME_FLOAT_ON_PARENT)
		self._items = items
		self.chosen = None
		panel = wx.Panel(self)
		sizer = wx.BoxSizer(wx.VERTICAL)
		self._listbox = wx.ListBox(panel, choices=[item["label"] for item in items], style=wx.LB_SINGLE)
		self._listbox.SetSelection(0)
		sizer.Add(self._listbox, 1, wx.EXPAND | wx.ALL, 5)
		panel.SetSizer(sizer)
		self.Fit()
		self.CentreOnScreen()
		self.Bind(wx.EVT_CHAR_HOOK, self._onCharHook)
		self.Bind(wx.EVT_SHOW, self._onShow)
		self._listbox.SetFocus()
		self.Raise()

	def _onShow(self, event):
		if event.IsShown():
			previousMode = speech.getState()
			speech.setSpeechMode(speech.SpeechMode.off)
			core.callLater(FIRST_ITEM_DELAY_MS, self._announceFirstItem, previousMode)
		event.Skip()

	def _announceFirstItem(self, previousMode):
		speech.setSpeechMode(previousMode)
		ui.message(self._items[0]["label"])

	def _onCharHook(self, event):
		key = event.GetKeyCode()
		if key == wx.WXK_RETURN:
			self.chosen = self._items[self._listbox.GetSelection()]
			self.EndModal(wx.ID_OK)
		elif key == wx.WXK_ESCAPE:
			self.EndModal(wx.ID_CANCEL)
		elif key == wx.WXK_UP:
			self._move(-1)
		elif key == wx.WXK_DOWN:
			self._move(1)
		elif key == wx.WXK_HOME:
			self._listbox.SetSelection(0)
		elif key == wx.WXK_END:
			self._listbox.SetSelection(len(self._items) - 1)
		else:
			event.Skip()

	def _move(self, step):
		selection = self._listbox.GetSelection()
		self._listbox.SetSelection((selection + step) % len(self._items))


def showMenu(returnWindow):
	gui.mainFrame.prePopup()
	try:
		dialog = NppMenuDialog(gui.mainFrame, buildMenuItems())
		dialog.ShowModal()
		chosen = dialog.chosen
		dialog.Destroy()
	finally:
		gui.mainFrame.postPopup()
	if chosen is None or chosen["restoreFocus"]:
		nppTools.activateWindow(returnWindow)
	if chosen is not None:
		core.callLater(ACTION_DELAY_MS, chosen["action"])
