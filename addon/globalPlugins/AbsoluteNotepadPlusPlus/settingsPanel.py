# settingsPanel.py

import addonHandler
import wx
from gui import guiHelper
from gui.settingsDialogs import SettingsPanel

from . import settingsStore

addonHandler.initTranslation()


class AbsoluteNotepadPlusPlusPanel(SettingsPanel):
	title = _("Absolute Notepad++")

	def makeSettings(self, settingsSizer):
		rootHelper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
		self.fixSlowOpenCheck = rootHelper.addItem(
			wx.CheckBox(self, label=_("Fix slow file open"))
		)
		self.fixSlowOpenCheck.SetValue(settingsStore.get("fixSlowOpen"))
		self.fixLastBlankLineCheck = rootHelper.addItem(
			wx.CheckBox(self, label=_("Fix last blank line (numpad 9)"))
		)
		self.fixLastBlankLineCheck.SetValue(settingsStore.get("fixLastBlankLine"))
		self.moveByWordCheck = rootHelper.addItem(
			wx.CheckBox(self, label=_("Move by word in Thai and CJK (Ctrl+Left/Right)"))
		)
		self.moveByWordCheck.SetValue(settingsStore.get("moveByWordCjk"))

		bookmarkSizer = wx.StaticBoxSizer(wx.VERTICAL, self, label=_("Bookmarks"))
		bookmarkBox = bookmarkSizer.GetStaticBox()
		bookmarkGroup = guiHelper.BoxSizerHelper(self, sizer=bookmarkSizer)
		rootHelper.addItem(bookmarkGroup)
		self.bookmarkSpeechCheck = bookmarkGroup.addItem(
			wx.CheckBox(bookmarkBox, label=_("Say bookmarks"))
		)
		self.bookmarkSpeechCheck.SetValue(settingsStore.get("bookmarkSpeech"))
		self.bookmarkJumpChoice = bookmarkGroup.addLabeledControl(
			_("On jump, say:"),
			wx.Choice,
			choices=[_("Bookmark number"), _("Line text")],
		)
		self.bookmarkJumpChoice.SetSelection(
			settingsStore.CHOICE_VALUES["bookmarkJumpSays"].index(settingsStore.get("bookmarkJumpSays"))
		)

		positionSizer = wx.StaticBoxSizer(wx.VERTICAL, self, label=_("Last position"))
		positionBox = positionSizer.GetStaticBox()
		positionGroup = guiHelper.BoxSizerHelper(self, sizer=positionSizer)
		rootHelper.addItem(positionGroup)
		self.rememberCheck = positionGroup.addItem(
			wx.CheckBox(positionBox, label=_("Remember last position"))
		)
		self.rememberCheck.SetValue(settingsStore.get("rememberPosition"))
		self.positionSaysChoice = positionGroup.addLabeledControl(
			_("On open, say:"),
			wx.Choice,
			choices=[_("Line number"), _("Nothing")],
		)
		self.positionSaysChoice.SetSelection(
			settingsStore.CHOICE_VALUES["positionSays"].index(settingsStore.get("positionSays"))
		)
		self.sayFirstLineCheck = positionGroup.addItem(
			wx.CheckBox(positionBox, label=_("Say first line on open"))
		)
		self.sayFirstLineCheck.SetValue(settingsStore.get("sayFirstLine"))
		self.skipSessionCheck = positionGroup.addItem(
			wx.CheckBox(positionBox, label=_("Skip if Notepad++ keeps its session"))
		)
		self.skipSessionCheck.SetValue(settingsStore.get("skipWhenSessionKept"))

		savingSizer = wx.StaticBoxSizer(wx.VERTICAL, self, label=_("Saving"))
		savingBox = savingSizer.GetStaticBox()
		savingGroup = guiHelper.BoxSizerHelper(self, sizer=savingSizer)
		rootHelper.addItem(savingGroup)
		self.saveOnCloseCheck = savingGroup.addItem(
			wx.CheckBox(savingBox, label=_("Save when closing"))
		)
		self.saveOnCloseCheck.SetValue(settingsStore.get("autoSaveOnClose"))
		self.saveTimedCheck = savingGroup.addItem(
			wx.CheckBox(savingBox, label=_("Save every few minutes"))
		)
		self.saveTimedCheck.SetValue(settingsStore.get("autoSaveTimed"))
		self.saveMinutesChoice = savingGroup.addLabeledControl(
			_("Minutes:"),
			wx.Choice,
			choices=[str(minutes) for minutes in settingsStore.MINUTE_CHOICES],
		)
		self.saveMinutesChoice.SetSelection(
			settingsStore.MINUTE_CHOICES.index(settingsStore.get("autoSaveMinutes"))
		)

		tabsSizer = wx.StaticBoxSizer(wx.VERTICAL, self, label=_("Tabs"))
		tabsBox = tabsSizer.GetStaticBox()
		tabsGroup = guiHelper.BoxSizerHelper(self, sizer=tabsSizer)
		rootHelper.addItem(tabsGroup)
		self.keepNewestTabCheck = tabsGroup.addItem(
			wx.CheckBox(tabsBox, label=_("Keep newest tab only"))
		)
		self.keepNewestTabCheck.SetValue(settingsStore.get("keepNewestTab"))
		self.ownWindowCheck = tabsGroup.addItem(
			wx.CheckBox(tabsBox, label=_("Each file in its own window"))
		)
		self.ownWindowCheck.SetValue(settingsStore.get("ownWindowPerFile"))

		speakSizer = wx.StaticBoxSizer(wx.VERTICAL, self, label=_("Announcements"))
		speakBox = speakSizer.GetStaticBox()
		speakGroup = guiHelper.BoxSizerHelper(self, sizer=speakSizer)
		rootHelper.addItem(speakGroup)
		self.announceChecks = {}
		for name, title in (
			("sayTabAfterClose", _("Say new tab when closing a tab")),
			("sayTabStatus", _("Say tab number on switch")),
			("sayLineNumber", _("Say line number")),
			("sayIndentLevel", _("Say indent level")),
			("sayColumn", _("Say column")),
			("mouseTracking", _("Mouse tracking")),
		):
			checkBox = speakGroup.addItem(wx.CheckBox(speakBox, label=title))
			checkBox.SetValue(settingsStore.get(name))
			self.announceChecks[name] = checkBox

		self.saveTimedCheck.Bind(wx.EVT_CHECKBOX, self._refreshEnabledState)
		self.bookmarkSpeechCheck.Bind(wx.EVT_CHECKBOX, self._refreshEnabledState)
		self.rememberCheck.Bind(wx.EVT_CHECKBOX, self._refreshEnabledState)
		self._refreshEnabledState()

	def _refreshEnabledState(self, event=None):
		self.bookmarkJumpChoice.Enable(self.bookmarkSpeechCheck.GetValue())
		self.saveMinutesChoice.Enable(self.saveTimedCheck.GetValue())
		rememberOn = self.rememberCheck.GetValue()
		for control in (self.positionSaysChoice, self.sayFirstLineCheck, self.skipSessionCheck):
			control.Enable(rememberOn)

	def onSave(self):
		settingsStore.update({
			"fixSlowOpen": self.fixSlowOpenCheck.GetValue(),
			"fixLastBlankLine": self.fixLastBlankLineCheck.GetValue(),
			"moveByWordCjk": self.moveByWordCheck.GetValue(),
			"bookmarkSpeech": self.bookmarkSpeechCheck.GetValue(),
			"bookmarkJumpSays": settingsStore.CHOICE_VALUES["bookmarkJumpSays"][
				self.bookmarkJumpChoice.GetSelection()
			],
			"rememberPosition": self.rememberCheck.GetValue(),
			"positionSays": settingsStore.CHOICE_VALUES["positionSays"][
				self.positionSaysChoice.GetSelection()
			],
			"sayFirstLine": self.sayFirstLineCheck.GetValue(),
			"skipWhenSessionKept": self.skipSessionCheck.GetValue(),
			"autoSaveOnClose": self.saveOnCloseCheck.GetValue(),
			"autoSaveTimed": self.saveTimedCheck.GetValue(),
			"autoSaveMinutes": settingsStore.MINUTE_CHOICES[self.saveMinutesChoice.GetSelection()],
			"keepNewestTab": self.keepNewestTabCheck.GetValue(),
			"ownWindowPerFile": self.ownWindowCheck.GetValue(),
			**{name: checkBox.GetValue() for name, checkBox in self.announceChecks.items()},
		})
