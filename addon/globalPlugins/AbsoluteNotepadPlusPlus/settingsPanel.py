# settingsPanel.py

import copy

import addonHandler
import wx
from gui import guiHelper
from gui.settingsDialogs import SettingsPanel

from . import sentenceRules, settingsStore

addonHandler.initTranslation()


class AbsoluteNotepadPlusPlusPanel(SettingsPanel):
	title = _("Absolute Notepad++")

	def makeSettings(self, settingsSizer):
		rootHelper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
		self.addonEnabledCheck = rootHelper.addItem(
			wx.CheckBox(self, label=_("Enable Absolute Notepad++"))
		)
		self.addonEnabledCheck.SetValue(settingsStore.get("addonEnabled"))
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

		self._makeSentenceGroup(rootHelper)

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

		self.lineCommandsCheck = rootHelper.addItem(wx.CheckBox(self, label=_("Say line commands")))
		self.lineCommandsCheck.SetValue(settingsStore.get("sayLineCommands"))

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

	def _makeSentenceGroup(self, rootHelper):
		sentenceSizer = wx.StaticBoxSizer(wx.VERTICAL, self, label=_("Sentence jump"))
		sentenceBox = sentenceSizer.GetStaticBox()
		sentenceGroup = guiHelper.BoxSizerHelper(self, sizer=sentenceSizer)
		rootHelper.addItem(sentenceGroup)
		self.sentenceJumpCheck = sentenceGroup.addItem(
			wx.CheckBox(sentenceBox, label=_("Jump by sentence when Ctrl+Left/Right is pressed twice"))
		)
		self.sentenceJumpCheck.SetValue(settingsStore.get("sentenceJump"))
		self.sentenceDraft = copy.deepcopy(settingsStore.get("sentenceRules"))
		self.sentenceProfiles = sentenceRules.PROFILES
		self.sentenceProfileChoice = sentenceGroup.addLabeledControl(
			_("Rules for:"),
			wx.Choice,
			choices=[
				_("Languages with spaces, such as English"),
				_("Thai"),
				_("Chinese, Japanese and Korean"),
			],
		)
		self.sentenceProfileChoice.SetSelection(0)
		self.shownSentenceProfile = self.sentenceProfiles[0]
		self.sentenceTextControls = {}
		for name, label in (
			("breakers", _("Sentence end marks:")),
			("skippable", _("Closing marks allowed after an end mark:")),
			("abbreviations", _("Abbreviations that do not end a sentence, separated by spaces:")),
			("mergeWithNext", _("Words or segments that join the next sentence, separated by spaces:")),
			("attachToPrevious", _("Words or segments that join the previous sentence, separated by spaces:")),
		):
			self.sentenceTextControls[name] = sentenceGroup.addLabeledControl(label, wx.TextCtrl)
		self.sentenceNumberControls = {}
		for name, label in (
			("minWords", _("Shortest sentence in words (1 turns merging off):")),
			("minCharacters", _("Shortest sentence in characters (1 turns merging off):")),
		):
			self.sentenceNumberControls[name] = sentenceGroup.addLabeledControl(
				label, wx.SpinCtrl, min=1, max=sentenceRules.MAX_COUNT
			)
		self._loadSentenceProfile()
		self.sentenceProfileChoice.Bind(wx.EVT_CHOICE, self._onSentenceProfileChange)
		self.sentenceJumpCheck.Bind(wx.EVT_CHECKBOX, self._refreshSentenceEnabled)

	def _loadSentenceProfile(self):
		profile = self.shownSentenceProfile
		for name, control in {**self.sentenceTextControls, **self.sentenceNumberControls}.items():
			control.SetValue(self.sentenceDraft[profile][name])
		self._refreshSentenceEnabled()

	def _refreshSentenceEnabled(self, event=None):
		jumpOn = self.sentenceJumpCheck.GetValue()
		activeFields = sentenceRules.FIELDS_BY_PROFILE[self.shownSentenceProfile]
		self.sentenceProfileChoice.Enable(jumpOn)
		for name, control in {**self.sentenceTextControls, **self.sentenceNumberControls}.items():
			control.Enable(jumpOn and name in activeFields)

	def _storeSentenceProfile(self):
		profileDraft = self.sentenceDraft[self.shownSentenceProfile]
		for name, control in self.sentenceTextControls.items():
			profileDraft[name] = control.GetValue()
		for name, control in self.sentenceNumberControls.items():
			profileDraft[name] = control.GetValue()

	def _onSentenceProfileChange(self, event):
		self._storeSentenceProfile()
		self.shownSentenceProfile = self.sentenceProfiles[self.sentenceProfileChoice.GetSelection()]
		self._loadSentenceProfile()

	def _refreshEnabledState(self, event=None):
		self.bookmarkJumpChoice.Enable(self.bookmarkSpeechCheck.GetValue())
		self.saveMinutesChoice.Enable(self.saveTimedCheck.GetValue())
		rememberOn = self.rememberCheck.GetValue()
		for control in (self.positionSaysChoice, self.sayFirstLineCheck, self.skipSessionCheck):
			control.Enable(rememberOn)

	def onSave(self):
		self._storeSentenceProfile()
		settingsStore.update({
			"addonEnabled": self.addonEnabledCheck.GetValue(),
			"sentenceJump": self.sentenceJumpCheck.GetValue(),
			"sentenceRules": self.sentenceDraft,
			"fixSlowOpen": self.fixSlowOpenCheck.GetValue(),
			"fixLastBlankLine": self.fixLastBlankLineCheck.GetValue(),
			"moveByWordCjk": self.moveByWordCheck.GetValue(),
			"bookmarkSpeech": self.bookmarkSpeechCheck.GetValue(),
			"sayLineCommands": self.lineCommandsCheck.GetValue(),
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
