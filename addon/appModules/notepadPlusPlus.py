# notepadPlusPlus.py

import ctypes
import json
import os
import re
import time
from collections import OrderedDict
from ctypes import wintypes
from xml.etree import ElementTree

from comtypes import COMError

import addonHandler
import api
import controlTypes
import core
import globalCommands
import globalVars
import speech
import textInfos
import ui
import winUser
from logHandler import log
from scriptHandler import script
from nvdaBuiltin.appModules.notepadPlusPlus import AppModule as BuiltinAppModule, NppEdit

from globalPlugins.AbsoluteNotepadPlusPlus import nppTools, sentenceRules, settingsStore, wordSplit

addonHandler.initTranslation()

SCI_GETLENGTH = 2006
SCI_GETCURRENTPOS = 2008
SCI_GOTOPOS = 2025
SCI_MARKERGET = 2046
SCI_MARKERNEXT = 2047
SCI_LINEFROMPOSITION = 2166
NPPM_SAVECURRENTFILE = 0x400 + 1000 + 38
NPPM_MENUCOMMAND = 0x400 + 1000 + 48
IDM_FILE_CLOSEALL_BUT_CURRENT = 41005
BM_CLICK = 0x00F5
MF_BYCOMMAND = 0
IDYES = 6
IDNO = 7
IDCANCEL = 2
STATIC_TEXT_ID = -1
SMTO_ABORTIFHUNG = 0x0002
SEND_TIMEOUT_MS = 250
ANNOUNCE_DELAY_MS = 150
MAX_BOOKMARK_SCAN = 20000

POSITIONS_FILE_NAME = "AbsoluteNotepadPlusPlus_positions.json"
MAX_REMEMBERED_FILES = 500
FLUSH_DELAY_MS = 2000
TICK_MS = 30000
PROMPT_ANSWER_DELAY_MS = 120
PROMPT_CHECK_DELAY_MS = 900
SAVE_PROMPT_TITLE = "Save"
_PATH_PATTERN = re.compile(r"[A-Za-z]:\\|\\\\")
SYNC_DELAY_MS = 150
LINE_INFO_DELAY_MS = 180
CLOSE_ANNOUNCE_WINDOW_S = 2
MAIN_WINDOW_CLASS = "Notepad++"
_TITLE_PATTERN = re.compile(r"^\*?(?P<name>.+?) - Notepad\+\+")
_UNTITLED_PATTERN = re.compile(r"^new \d+$", re.IGNORECASE)

# Notepad++ moved its bookmark marker between releases, so the bit is learned at runtime.
BOOKMARK_BIT_GUESSES = (20, 24)

# Private handle so the shared user32 argtypes used by NVDA are left untouched.
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_user32.SendMessageTimeoutW.argtypes = (
	wintypes.HWND,
	wintypes.UINT,
	wintypes.WPARAM,
	wintypes.LPARAM,
	wintypes.UINT,
	wintypes.UINT,
	ctypes.POINTER(ctypes.c_size_t),
)
_user32.SendMessageTimeoutW.restype = wintypes.LPARAM
_user32.FindWindowExW.argtypes = (wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR)
_user32.FindWindowExW.restype = wintypes.HWND
_user32.GetDlgItem.argtypes = (wintypes.HWND, ctypes.c_int)
_user32.GetDlgItem.restype = wintypes.HWND
_user32.PostMessageW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
_user32.PostMessageW.restype = wintypes.BOOL
_user32.GetMenu.argtypes = (wintypes.HWND,)
_user32.GetMenu.restype = wintypes.HMENU
_user32.GetMenuStringW.argtypes = (wintypes.HMENU, wintypes.UINT, wintypes.LPWSTR, ctypes.c_int, wintypes.UINT)
_user32.GetMenuStringW.restype = ctypes.c_int


def _scintillaSend(hwnd, message, wParam=0, lParam=0):
	"""Returns the message result, or None if Notepad++ did not answer in time or refused the call."""
	reply = ctypes.c_size_t(0)
	ok = _user32.SendMessageTimeoutW(
		hwnd, message, wParam, lParam, SMTO_ABORTIFHUNG, SEND_TIMEOUT_MS, ctypes.byref(reply),
	)
	if not ok:
		return None
	return reply.value


def _menuCommandText(mainWindow, commandId):
	menu = _user32.GetMenu(mainWindow)
	if not menu:
		return ""
	buffer = ctypes.create_unicode_buffer(128)
	if _user32.GetMenuStringW(menu, commandId, buffer, len(buffer), MF_BYCOMMAND) <= 0:
		return ""
	return buffer.value


def _toSigned32(value):
	value &= 0xFFFFFFFF
	return value - 0x100000000 if value & 0x80000000 else value


def _readLineMarkers(hwnd):
	position = _scintillaSend(hwnd, SCI_GETCURRENTPOS)
	if position is None:
		return None
	line = _scintillaSend(hwnd, SCI_LINEFROMPOSITION, position)
	if line is None:
		return None
	mask = _scintillaSend(hwnd, SCI_MARKERGET, line)
	if mask is None:
		return None
	return line, mask & 0xFFFFFFFF


def _bookmarkOrdinal(hwnd, line, markerBit):
	"""1-based position of line among all bookmarked lines in document order, or None."""
	markerMask = 1 << markerBit
	count = 0
	searchFrom = 0
	for _step in range(MAX_BOOKMARK_SCAN):
		found = _scintillaSend(hwnd, SCI_MARKERNEXT, searchFrom, markerMask)
		if found is None:
			return None
		found = _toSigned32(found)
		if found < 0 or found > line:
			return None
		count += 1
		if found == line:
			return count
		searchFrom = found + 1
	return None


def _positionsDirectory():
	return settingsStore.dataDirectory()


def _positionsPath():
	return os.path.join(_positionsDirectory(), POSITIONS_FILE_NAME)


def _notepadConfigFile(exePath):
	exeFolder = os.path.dirname(exePath)
	if os.path.exists(os.path.join(exeFolder, "doLocalConf.xml")):
		return os.path.join(exeFolder, "config.xml")
	return os.path.join(os.environ.get("APPDATA", ""), "Notepad++", "config.xml")


def _readSessionKept(configFile):
	"""True when Notepad++ restores its session or snapshot itself; None if the file cannot be read."""
	try:
		root = ElementTree.parse(configFile).getroot()
	except (OSError, ElementTree.ParseError):
		return None
	keepsSession = False
	for node in root.iter("GUIConfig"):
		name = node.get("name")
		if name == "RememberLastSession" and (node.text or "").strip().lower() == "yes":
			keepsSession = True
		elif name == "Backup" and node.get("isSnapshotMode", "").lower() == "yes":
			keepsSession = True
	return keepsSession


_MULTI_INST_PATTERN = re.compile(rb'(<GUIConfig\s+name="multiInst"\s+setting=")(\d)(")')
MULTI_INST_ALWAYS = b"2"
MULTI_INST_OFF = b"0"


def _setMultiInstance(configFile, wantedValue):
	"""Rewrite the multi-instance mode in config.xml; returns the new value or None if unchanged."""
	try:
		with open(configFile, "rb") as configHandle:
			content = configHandle.read()
	except OSError:
		return None
	found = _MULTI_INST_PATTERN.search(content)
	if found:
		if found.group(2) == wantedValue:
			return None
		updated = _MULTI_INST_PATTERN.sub(lambda match: match.group(1) + wantedValue + match.group(3), content, count=1)
	elif wantedValue == MULTI_INST_ALWAYS and b"</GUIConfigs>" in content:
		newNode = b'<GUIConfig name="multiInst" setting="' + wantedValue + b'" />\r\n    </GUIConfigs>'
		updated = content.replace(b"</GUIConfigs>", newNode, 1)
	else:
		return None
	tempFile = configFile + ".tmp"
	try:
		with open(tempFile, "wb") as tempHandle:
			tempHandle.write(updated)
		os.replace(tempFile, configFile)
	except OSError:
		log.debugWarning("AbsoluteNotepadPlusPlus: could not update multi-instance mode", exc_info=True)
		return None
	return wantedValue


def _loadPositions():
	try:
		with open(_positionsPath(), "r", encoding="utf-8") as positionsFile:
			stored = json.load(positionsFile)
	except (OSError, ValueError):
		return OrderedDict()
	if not isinstance(stored, dict):
		return OrderedDict()
	return OrderedDict((key, value) for key, value in stored.items() if isinstance(value, int) and value > 0)


def _mergePositions(changedPositions):
	merged = _loadPositions()
	for key, position in changedPositions.items():
		merged.pop(key, None)
		merged[key] = position
	while len(merged) > MAX_REMEMBERED_FILES:
		merged.popitem(last=False)
	tempPath = _positionsPath() + ".tmp"
	try:
		os.makedirs(_positionsDirectory(), exist_ok=True)
		with open(tempPath, "w", encoding="utf-8") as positionsFile:
			json.dump(merged, positionsFile)
		os.replace(tempPath, _positionsPath())
	except OSError:
		log.debugWarning("AbsoluteNotepadPlusPlus: could not save remembered positions", exc_info=True)
	return merged


class AppModule(BuiltinAppModule):

	_pendingAnnounce = None
	_pendingSync = None
	_pendingFlush = None
	_bookmarkBit = None
	_activeKey = None
	_sessionCache = None
	_tickTimer = None
	_isActive = True
	_infoTimer = None
	_lastInfoLine = None
	_lastTabName = None
	_closeAnnounceUntil = 0
	scriptCategory = _("Absolute Notepad++")

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self._positions = _loadPositions()
		self._dirtyKeys = OrderedDict()
		self._answeredPrompts = set()
		self._lastAutoSave = time.monotonic()
		self._tickTimer = core.callLater(TICK_MS, self._autoSaveTick)
		log.debug(f"AbsoluteNotepadPlusPlus: positions file path is {_positionsPath()}")
		log.info(f"AbsoluteNotepadPlusPlus: app module loaded for process {self.processID}")

	def terminate(self):
		self._isActive = False
		self._cancelPending()
		for timer in (self._pendingSync, self._pendingFlush, self._tickTimer, self._infoTimer):
			if timer is not None:
				timer.Stop()
		self._pendingSync = self._pendingFlush = self._tickTimer = self._infoTimer = None
		self._flushPositions()
		self._applyOwnWindowSetting()
		super().terminate()

	def _applyOwnWindowSetting(self):
		# Notepad++ rewrites config.xml on exit, so the change is made after it has closed.
		exePath = getattr(self, "appPath", None)
		if not exePath or globalVars.appArgs.secure:
			return
		wanted = settingsStore.get("ownWindowPerFile")
		if not wanted and not settingsStore.get("ownWindowApplied"):
			return
		configFile = _notepadConfigFile(exePath)
		result = _setMultiInstance(configFile, MULTI_INST_ALWAYS if wanted else MULTI_INST_OFF)
		log.info(f"AbsoluteNotepadPlusPlus: multi-instance update in {configFile} gave {result}")
		changed = result is not None
		settingsStore.update({"ownWindowApplied": bool(wanted) and (changed or settingsStore.get("ownWindowApplied"))})

	def getScript(self, gesture):
		if not settingsStore.get("addonEnabled"):
			return None
		return super().getScript(gesture)

	def onEnabledChanged(self, isEnabled):
		if isEnabled:
			return
		self._cancelPendingWord()
		self._cancelPending()
		if self._infoTimer is not None:
			self._infoTimer.Stop()
			self._infoTimer = None

	def isBadUIAWindow(self, hwnd):
		# Notepad++ exposes no useful UIA. Answering here keeps NVDA from sending the
		# blocking UiaHasServerSideProvider query to a window that may be busy loading.
		if not settingsStore.get("addonEnabled") or not settingsStore.get("fixSlowOpen"):
			return super().isBadUIAWindow(hwnd)
		return True

	def _notepadKeepsSession(self):
		exePath = getattr(self, "appPath", None)
		if not exePath:
			return False
		configFile = _notepadConfigFile(exePath)
		try:
			stamp = os.stat(configFile).st_mtime
		except OSError:
			return False
		if self._sessionCache and self._sessionCache[0] == stamp:
			return self._sessionCache[1]
		keepsSession = bool(_readSessionKept(configFile))
		self._sessionCache = (stamp, keepsSession)
		return keepsSession

	def _rememberingEnabled(self):
		if not settingsStore.get("rememberPosition"):
			return False
		return not (settingsStore.get("skipWhenSessionKept") and self._notepadKeepsSession())

	def _currentDocumentKey(self):
		if globalVars.appArgs.secure:
			return None
		foreground = winUser.getForegroundWindow()
		if winUser.getWindowThreadProcessID(foreground)[0] != self.processID:
			return None
		if winUser.getClassName(foreground) != MAIN_WINDOW_CLASS:
			return None
		match = _TITLE_PATTERN.match(winUser.getWindowText(foreground))
		if not match or _UNTITLED_PATTERN.match(match.group("name")):
			return None
		return match.group("name").lower()

	def event_foreground(self, obj, nextHandler):
		if not settingsStore.get("addonEnabled"):
			nextHandler()
			return
		if self._autoAnswerSavePrompt(obj, nextHandler):
			return
		nextHandler()

	def event_gainFocus(self, obj, nextHandler):
		if not settingsStore.get("addonEnabled"):
			nextHandler()
			return
		if self._autoAnswerSavePrompt(obj, nextHandler):
			return
		if not isinstance(obj, NppEdit):
			nextHandler()
			return
		restoredLine = None
		if not settingsStore.get("sayFirstLine"):
			# Jump first, so NVDA reads the restored line instead of the first one.
			restoredLine = self._handleDocumentChange(obj)
		nextHandler()
		if restoredLine is not None:
			self._announceRestored(restoredLine)
		self._scheduleSync()

	def event_nameChange(self, obj, nextHandler):
		nextHandler()
		if not settingsStore.get("addonEnabled"):
			return
		if getattr(obj, "windowClassName", "") == MAIN_WINDOW_CLASS:
			self._scheduleSync()

	def event_mouseMove(self, obj, nextHandler, x, y):
		# Skipping mouse speech lowers the chance of querying Scintilla while it misbehaves.
		if settingsStore.get("mouseTracking") or not settingsStore.get("addonEnabled"):
			nextHandler()

	def event_caret(self, obj, nextHandler):
		nextHandler()
		if not isinstance(obj, NppEdit) or not settingsStore.get("addonEnabled"):
			return
		self._scheduleLineInfo(obj)
		if not self._rememberingEnabled():
			return
		key = self._currentDocumentKey()
		if key is None:
			return
		if key != self._activeKey:
			self._scheduleSync()
			return
		position = _scintillaSend(obj.windowHandle, SCI_GETCURRENTPOS)
		if position is None:
			return
		self._rememberPosition(key, position)

	def _scheduleLineInfo(self, editObject):
		wantsInfo = any(settingsStore.get(name) for name in ("sayLineNumber", "sayIndentLevel", "sayColumn"))
		if not wantsInfo:
			return
		if self._infoTimer is not None:
			self._infoTimer.Stop()
		self._infoTimer = core.callLater(LINE_INFO_DELAY_MS, self._speakLineInfo, editObject.windowHandle)

	def _speakLineInfo(self, editHandle):
		self._infoTimer = None
		info = nppTools.lineInfo(editHandle)
		if info is None:
			return
		line, indentLevel, column = info
		if line == self._lastInfoLine:
			return
		self._lastInfoLine = line
		parts = []
		if settingsStore.get("sayLineNumber"):
			parts.append(_("line {number}").format(number=line))
		if settingsStore.get("sayIndentLevel"):
			parts.append(_("indent {level}").format(level=indentLevel) if indentLevel else _("no indent"))
		if settingsStore.get("sayColumn"):
			parts.append(_("column {number}").format(number=column))
		if parts:
			ui.message(", ".join(parts))

	def _announceTabChange(self):
		mainWindow = self._mainWindowHandle()
		if not mainWindow:
			return
		match = _TITLE_PATTERN.match(winUser.getWindowText(mainWindow))
		if not match:
			return
		name = match.group("name")
		previousName, self._lastTabName = self._lastTabName, name
		if previousName is None or previousName == name:
			return
		afterClose = time.monotonic() < self._closeAnnounceUntil
		self._closeAnnounceUntil = 0
		wantsClose = afterClose and settingsStore.get("sayTabAfterClose")
		if not wantsClose and not settingsStore.get("sayTabStatus"):
			return
		status = nppTools.tabStatus(mainWindow)
		if status is None:
			if wantsClose:
				ui.message(_("Now on {name}").format(name=name))
			return
		number, total = status
		if wantsClose:
			ui.message(_("Now on {name}, tab {number} of {total}").format(name=name, number=number, total=total))
		else:
			ui.message(_("Tab {number} of {total}").format(number=number, total=total))

	def _scheduleSync(self):
		if self._pendingSync is not None:
			self._pendingSync.Stop()
		self._pendingSync = core.callLater(SYNC_DELAY_MS, self._syncDocument)

	def _syncDocument(self):
		self._pendingSync = None
		self._announceTabChange()
		focus = api.getFocusObject()
		if not isinstance(focus, NppEdit):
			return
		restoredLine = self._handleDocumentChange(focus)
		if restoredLine is not None:
			self._announceRestored(restoredLine)

	def _handleDocumentChange(self, editObject):
		"""Runs once per newly shown file. Returns the 0-based line it jumped to, or None."""
		key = self._currentDocumentKey()
		if key is None:
			self._activeKey = None
			return None
		if key == self._activeKey:
			return None
		editHandle = editObject.windowHandle
		length = _scintillaSend(editHandle, SCI_GETLENGTH)
		if not length:
			# Not loaded yet; the next sync tries again.
			return None
		self._activeKey = key
		if settingsStore.get("keepNewestTab"):
			self._closeOtherTabs()
		if not self._rememberingEnabled():
			return None
		savedPosition = self._positions.get(key)
		if not savedPosition or _scintillaSend(editHandle, SCI_GETCURRENTPOS) != 0:
			return None
		targetPosition = min(savedPosition, length)
		if _scintillaSend(editHandle, SCI_GOTOPOS, targetPosition) is None:
			return None
		return _scintillaSend(editHandle, SCI_LINEFROMPOSITION, targetPosition)

	def _announceRestored(self, line):
		if settingsStore.get("positionSays") == "line":
			ui.message(_("Returned to line {number}").format(number=line + 1))

	def _rememberPosition(self, key, position):
		if self._positions.get(key) == position:
			return
		self._positions.pop(key, None)
		self._positions[key] = position
		self._dirtyKeys[key] = position
		if self._pendingFlush is None:
			self._pendingFlush = core.callLater(FLUSH_DELAY_MS, self._flushPositions)

	def _flushPositions(self):
		self._pendingFlush = None
		if not self._dirtyKeys:
			return
		changed = OrderedDict(self._dirtyKeys)
		self._dirtyKeys.clear()
		self._positions = _mergePositions(changed)

	def _mainWindowHandle(self):
		foreground = winUser.getForegroundWindow()
		if (
			winUser.getWindowThreadProcessID(foreground)[0] == self.processID
			and winUser.getClassName(foreground) == MAIN_WINDOW_CLASS
		):
			return foreground
		handle = None
		while True:
			handle = _user32.FindWindowExW(None, handle, MAIN_WINDOW_CLASS, None)
			if not handle:
				return 0
			if winUser.getWindowThreadProcessID(handle)[0] == self.processID:
				return handle

	def _saveCurrentDocument(self):
		mainWindow = self._mainWindowHandle()
		if not mainWindow:
			return
		title = winUser.getWindowText(mainWindow)
		match = _TITLE_PATTERN.match(title)
		isNamed = bool(match) and not _UNTITLED_PATTERN.match(match.group("name"))
		if isNamed and title.startswith("*"):
			_scintillaSend(mainWindow, NPPM_SAVECURRENTFILE)

	def _autoSaveTick(self):
		if not self._isActive:
			return
		self._tickTimer = core.callLater(TICK_MS, self._autoSaveTick)
		now = time.monotonic()
		if not settingsStore.get("addonEnabled") or not settingsStore.get("autoSaveTimed"):
			self._lastAutoSave = now
			return
		if now - self._lastAutoSave < settingsStore.get("autoSaveMinutes") * 60:
			return
		self._lastAutoSave = now
		foreground = winUser.getForegroundWindow()
		isOwnWindow = winUser.getWindowThreadProcessID(foreground)[0] == self.processID
		if isOwnWindow and winUser.getClassName(foreground) != MAIN_WINDOW_CLASS:
			# A dialog is open; try again at the next tick.
			self._lastAutoSave = 0
			return
		self._saveCurrentDocument()

	@script(
		description=_("Saves the current file, then closes"),
		gestures=["kb:alt+f4", "kb:control+f4", "kb:control+w", "kb:control+shift+w"],
	)
	def script_saveBeforeClose(self, gesture):
		if settingsStore.get("autoSaveOnClose") and isinstance(api.getFocusObject(), NppEdit):
			self._saveCurrentDocument()
		gesture.send()
		if settingsStore.get("sayTabAfterClose") and "alt" not in getattr(gesture, "modifierNames", ()):
			self._closeAnnounceUntil = time.monotonic() + CLOSE_ANNOUNCE_WINDOW_S

	def _closeOtherTabs(self):
		mainWindow = self._mainWindowHandle()
		if not mainWindow:
			return
		menuText = _menuCommandText(mainWindow, IDM_FILE_CLOSEALL_BUT_CURRENT)
		log.debug(f"AbsoluteNotepadPlusPlus: close-other-tabs menu text is {menuText!r}")
		if "close all but" not in menuText.lower():
			return
		_scintillaSend(mainWindow, NPPM_MENUCOMMAND, 0, IDM_FILE_CLOSEALL_BUT_CURRENT)

	def _savePromptHandle(self, windowHandle):
		"""Returns the handle of Notepad++'s 'Save file ... ?' prompt for a named file, else 0."""
		if not windowHandle:
			return 0
		dialog = winUser.getAncestor(windowHandle, winUser.GA_ROOT)
		if not dialog or winUser.getWindowThreadProcessID(dialog)[0] != self.processID:
			return 0
		if winUser.getClassName(dialog) != "#32770" or winUser.getWindowText(dialog) != SAVE_PROMPT_TITLE:
			return 0
		for buttonId in (IDYES, IDNO, IDCANCEL):
			if not _user32.GetDlgItem(dialog, buttonId):
				return 0
		promptText = winUser.getWindowText(_user32.GetDlgItem(dialog, STATIC_TEXT_ID) or 0)
		if not _PATH_PATTERN.search(promptText):
			return 0
		return dialog

	def _autoAnswerSavePrompt(self, obj, nextHandler):
		if not settingsStore.get("autoSaveOnClose"):
			return False
		dialog = self._savePromptHandle(getattr(obj, "windowHandle", 0))
		if not dialog:
			return False
		if dialog not in self._answeredPrompts:
			self._answeredPrompts.add(dialog)
			core.callLater(PROMPT_ANSWER_DELAY_MS, self._clickYes, dialog)
			core.callLater(PROMPT_CHECK_DELAY_MS, self._checkPromptClosed, dialog, nextHandler)
		return True

	def _clickYes(self, dialog):
		yesButton = _user32.GetDlgItem(dialog, IDYES)
		if yesButton:
			_user32.PostMessageW(yesButton, BM_CLICK, 0, 0)

	def _checkPromptClosed(self, dialog, nextHandler):
		self._answeredPrompts.discard(dialog)
		if winUser.isWindow(dialog):
			# The click did not work; let NVDA announce the prompt so the user can answer it.
			nextHandler()

	def _cancelPending(self):
		if self._pendingAnnounce is not None:
			self._pendingAnnounce.Stop()
			self._pendingAnnounce = None

	def _announceLater(self, handler, *args):
		self._cancelPending()
		self._pendingAnnounce = core.callLater(ANNOUNCE_DELAY_MS, self._runPending, handler, *args)

	def _runPending(self, handler, *args):
		self._pendingAnnounce = None
		handler(*args)

	def _focusedEditHandle(self):
		focus = api.getFocusObject()
		handle = getattr(focus, "windowHandle", 0)
		log.debug(
			f"AbsoluteNotepadPlusPlus: key handled, focus class="
			f"{getattr(focus, 'windowClassName', None)!r}, hwnd={handle}"
		)
		return handle

	@script(
		description=_("Toggles a bookmark on the current line and announces its number"),
		gesture="kb:control+f2",
	)
	def script_toggleBookmark(self, gesture):
		if not settingsStore.get("bookmarkSpeech"):
			gesture.send()
			return
		editHandle = self._focusedEditHandle()
		before = _readLineMarkers(editHandle) if editHandle else None
		numberBefore = None
		if before and self._bookmarkBit is not None and before[1] >> self._bookmarkBit & 1:
			numberBefore = _bookmarkOrdinal(editHandle, before[0], self._bookmarkBit)
		gesture.send()
		self._announceLater(self._announceToggle, editHandle, before, numberBefore)

	def _announceToggle(self, editHandle, before, numberBefore):
		after = _readLineMarkers(editHandle) if editHandle else None
		if before is None or after is None or before[0] != after[0]:
			ui.message(_("Bookmark toggled"))
			return
		changed = before[1] ^ after[1]
		if self._bookmarkBit is None and changed and changed & (changed - 1) == 0:
			self._bookmarkBit = changed.bit_length() - 1
			log.debug(f"AbsoluteNotepadPlusPlus: bookmark marker bit learned as {self._bookmarkBit}")
		bit = self._bookmarkBit
		if bit is None or not changed >> bit & 1:
			ui.message(_("Bookmark toggled"))
			return
		if after[1] >> bit & 1:
			number = _bookmarkOrdinal(editHandle, after[0], bit)
			if number is None:
				ui.message(_("Bookmark added"))
				return
			ui.message(_("Bookmark {number}").format(number=number))
			return
		if numberBefore is None:
			ui.message(_("Bookmark removed"))
			return
		ui.message(_("Bookmark {number} removed").format(number=numberBefore))

	def _lineCommand(self, gesture, message, directionStep=0):
		if not settingsStore.get("sayLineCommands"):
			gesture.send()
			return
		editHandle = self._focusedEditHandle()
		before = _readLineMarkers(editHandle) if directionStep and editHandle else None
		gesture.send()
		self._announceLater(self._announceLineCommand, editHandle, message, directionStep, before)

	def _announceLineCommand(self, editHandle, message, directionStep, before):
		if directionStep and before is not None:
			after = _readLineMarkers(editHandle) if editHandle else None
			if after is not None and after[0] == before[0]:
				ui.message(_("Cannot move"))
				return
		ui.message(message)

	@script(description=_("Duplicates the line or selection and announces it"), gesture="kb:control+d")
	def script_duplicateLine(self, gesture):
		self._lineCommand(gesture, _("Duplicated"))

	@script(description=_("Cuts the current line to the clipboard and announces it"), gesture="kb:control+l")
	def script_cutLine(self, gesture):
		self._lineCommand(gesture, _("Line cut"))

	@script(description=_("Deletes the current line without copying it and announces it"), gesture="kb:control+shift+l")
	def script_deleteLine(self, gesture):
		self._lineCommand(gesture, _("Line deleted"))

	@script(description=_("Swaps the current line with the previous line and announces it"), gesture="kb:control+t")
	def script_swapLine(self, gesture):
		self._lineCommand(gesture, _("Line swapped with previous"))

	@script(description=_("Moves the line up and announces it"), gesture="kb:control+shift+upArrow")
	def script_moveLineUp(self, gesture):
		self._lineCommand(gesture, _("Line moved up"), directionStep=-1)

	@script(description=_("Moves the line down and announces it"), gesture="kb:control+shift+downArrow")
	def script_moveLineDown(self, gesture):
		self._lineCommand(gesture, _("Line moved down"), directionStep=1)

	@script(
		description=_("Moves to the next bookmark and announces its number"),
		gesture="kb:f2",
	)
	def script_nextBookmark(self, gesture):
		self._navigateBookmark(gesture)

	@script(
		description=_("Moves to the previous bookmark and announces its number"),
		gesture="kb:shift+f2",
	)
	def script_previousBookmark(self, gesture):
		self._navigateBookmark(gesture)

	def _navigateBookmark(self, gesture):
		if not settingsStore.get("bookmarkSpeech"):
			gesture.send()
			return
		editHandle = self._focusedEditHandle()
		gesture.send()
		if editHandle:
			self._announceLater(self._announceBookmarkReached, editHandle)

	def _announceBookmarkReached(self, editHandle):
		landed = _readLineMarkers(editHandle)
		if landed is None:
			return
		line, mask = landed
		if self._bookmarkBit is None:
			for guess in BOOKMARK_BIT_GUESSES:
				if mask >> guess & 1:
					self._bookmarkBit = guess
					break
		bit = self._bookmarkBit
		if bit is None or not mask >> bit & 1:
			return
		if settingsStore.get("bookmarkJumpSays") == "text":
			self._speakCurrentLine()
			return
		number = _bookmarkOrdinal(editHandle, line, bit)
		if number is not None:
			ui.message(_("Bookmark {number}").format(number=number))

	def _speakCurrentLine(self):
		focus = api.getFocusObject()
		if not isinstance(focus, NppEdit):
			return
		try:
			lineInfo = focus.makeTextInfo(textInfos.POSITION_CARET)
			lineInfo.expand(textInfos.UNIT_LINE)
		except (RuntimeError, NotImplementedError):
			log.debugWarning("AbsoluteNotepadPlusPlus: could not read the bookmark line", exc_info=True)
			return
		ui.message(lineInfo.text.strip() or _("blank"))

	@script(description=_("Moves the review cursor to the next line"), gestures=["kb(desktop):numpad9", "kb(laptop):NVDA+downArrow"])
	def script_reviewNextLine(self, gesture):
		if settingsStore.get("fixLastBlankLine") and self._moveReviewToBlankLastLine():
			return
		globalCommands.commands.script_review_nextLine(gesture)

	def _moveReviewToBlankLastLine(self):
		"""Handles the one step NVDA refuses: from the last text line onto a trailing blank line."""
		navigator = api.getNavigatorObject()
		if not isinstance(navigator, NppEdit) or not nppTools.endsWithBlankLine(navigator.windowHandle):
			return False
		originalInfo = api.getReviewPosition().copy()
		originalInfo.collapse()
		movedInfo = originalInfo.copy()
		moveResult = movedInfo.move(textInfos.UNIT_LINE, 1)
		newLine = movedInfo.copy()
		newLine.expand(textInfos.UNIT_LINE)
		if moveResult != 0 and newLine.start > originalInfo.start:
			return False
		endInfo = navigator.makeTextInfo(textInfos.POSITION_LAST)
		if originalInfo.compareEndPoints(endInfo, "startToStart") >= 0:
			return False
		api.setReviewPosition(endInfo)
		blankLine = endInfo.copy()
		blankLine.expand(textInfos.UNIT_LINE)
		speech.speakTextInfo(blankLine, unit=textInfos.UNIT_LINE, reason=controlTypes.OutputReason.CARET)
		return True

	def speakLineDetail(self, kind):
		focus = api.getFocusObject()
		info = nppTools.lineInfo(focus.windowHandle) if isinstance(focus, NppEdit) else None
		if info is None:
			ui.message(_("Not available"))
			return
		line, indentLevel, column = info
		parts = []
		if kind in ("line", "all"):
			parts.append(_("line {number}").format(number=line))
		if kind in ("indent", "all"):
			parts.append(_("indent {level}").format(level=indentLevel) if indentLevel else _("no indent"))
		if kind in ("column", "all"):
			parts.append(_("column {number}").format(number=column))
		ui.message(", ".join(parts))

	@script(description=_("Moves to the next word, splitting Thai and CJK text"), gesture="kb:control+rightArrow")
	def script_wordRight(self, gesture):
		self._moveByWord(gesture, 1)

	@script(description=_("Moves to the previous word, splitting Thai and CJK text"), gesture="kb:control+leftArrow")
	def script_wordLeft(self, gesture):
		self._moveByWord(gesture, -1)

	def _moveByWord(self, gesture, direction):
		focus = api.getFocusObject()
		if isinstance(focus, NppEdit) and settingsStore.get("moveByWordCjk"):
			now = time.monotonic()
			isQuickRepeat = direction == self._lastWordDirection and now - self._lastWordTime < self.PHRASE_JUMP_WINDOW
			self._lastWordDirection = direction
			self._lastWordTime = now
			if isQuickRepeat and self._jumpToPhrase(focus, direction):
				return
			if self._stepWord(focus, direction):
				return
		defaultMove = getattr(focus, "script_caret_moveByWord", None)
		if defaultMove is None:
			gesture.send()
			return
		defaultMove(gesture)

	PHRASE_JUMP_WINDOW = 0.5
	WORD_SPEECH_DELAY_MS = 200
	_lastWordTime = 0.0
	_lastWordDirection = 0
	_pendingWordSpeech = None

	def _jumpToPhrase(self, editObject, direction):
		"""Moves the caret to the start of the next or previous sentence, as defined by the sentence rules, and speaks it."""
		position = self._currentPosition(editObject)
		if position is None:
			return False
		lineInfo, lineText, spans, column, selectedIndex = position
		if not settingsStore.get("sentenceJump"):
			return False
		profile = sentenceRules.detectProfile(lineText)
		charSpans = sentenceRules.sentenceSpans(lineText, profile, settingsStore.get("sentenceRules"), self._thaiWordCount)
		phrases = [
			(wordSplit.utf16Length(lineText[:start]), wordSplit.utf16Length(lineText[:end]))
			for start, end in charSpans
		]
		if direction > 0:
			target = next((phrase for phrase in phrases if phrase[0] > column), None)
		else:
			target = next((phrase for phrase in reversed(phrases) if phrase[0] < column), None)
		if target is None:
			return self._stepIntoNeighbourLine(lineInfo, direction)
		caretInfo = lineInfo.copy()
		caretInfo.collapse()
		offsetChars = len(wordSplit.sliceByUnits(lineText, 0, target[0]))
		if offsetChars and caretInfo.move(textInfos.UNIT_CHARACTER, offsetChars) == 0:
			return False
		self._cancelPendingWord()
		self._updateCaretQuietly(caretInfo)
		log.debug(f"AbsoluteNotepadPlusPlus: sentence jump {direction} profile {profile} from {column} to {target[0]}")
		self._speakWord(wordSplit.sliceByUnits(lineText, *target))
		return True

	@staticmethod
	def _thaiWordCount(segmentText):
		spans = wordSplit.wordSpans(segmentText)
		return None if spans is None else len(spans)

	def _currentPosition(self, editObject):
		"""Returns (lineInfo, lineText, spans, column, selectedIndex); selectedIndex is set when exactly one word is selected."""
		selection = editObject.makeTextInfo(textInfos.POSITION_SELECTION)
		anchor = selection.copy()
		if selection.isCollapsed:
			anchor = editObject.makeTextInfo(textInfos.POSITION_CARET)
		anchor.collapse()
		lineInfo = anchor.copy()
		lineInfo.expand(textInfos.UNIT_LINE)
		lineText = lineInfo.text.rstrip("\r\n")
		spans = wordSplit.wordSpans(lineText)
		if spans is None:
			return None
		before = lineInfo.copy()
		before.setEndPoint(anchor, "endToStart")
		column = wordSplit.utf16Length(before.text)
		selectedIndex = None
		if not selection.isCollapsed:
			selectedEnd = column + wordSplit.utf16Length(selection.text)
			selectedIndex = next((i for i, span in enumerate(spans) if span == (column, selectedEnd)), None)
		return lineInfo, lineText, spans, column, selectedIndex

	def _selectSpan(self, lineInfo, lineText, span):
		startInfo = lineInfo.copy()
		startInfo.collapse()
		offsetChars = len(wordSplit.sliceByUnits(lineText, 0, span[0]))
		if offsetChars and startInfo.move(textInfos.UNIT_CHARACTER, offsetChars) == 0:
			return False
		endInfo = startInfo.copy()
		lengthChars = len(wordSplit.sliceByUnits(lineText, *span))
		if endInfo.move(textInfos.UNIT_CHARACTER, lengthChars) == 0:
			return False
		selection = startInfo.copy()
		selection.setEndPoint(endInfo, "endToEnd")
		self._updateSelectionQuietly(selection)
		return True

	def _updateCaretQuietly(self, caretInfo):
		editObject = caretInfo.obj
		wasEnabled = getattr(editObject, "_autoSelectDetectionEnabled", False)
		editObject._autoSelectDetectionEnabled = False
		try:
			caretInfo.updateCaret()
		finally:
			editObject._autoSelectDetectionEnabled = wasEnabled
		self._syncSelectionState(editObject)

	def _updateSelectionQuietly(self, selection):
		editObject = selection.obj
		wasEnabled = getattr(editObject, "_autoSelectDetectionEnabled", False)
		editObject._autoSelectDetectionEnabled = False
		try:
			selection.updateSelection()
		finally:
			editObject._autoSelectDetectionEnabled = wasEnabled
		self._syncSelectionState(editObject)

	def _cancelPendingWord(self):
		if self._pendingWordSpeech is None:
			return
		self._pendingWordSpeech.Stop()
		self._pendingWordSpeech = None

	def _speakWordDeferred(self, word):
		self._cancelPendingWord()
		self._pendingWordSpeech = core.callLater(self.WORD_SPEECH_DELAY_MS, self._speakPendingWord, word)

	def _speakPendingWord(self, word):
		self._pendingWordSpeech = None
		self._speakWord(word)

	def _syncSelectionState(self, editObject):
		"""Records the selection as already reported so NVDA does not announce selected and unselected for it."""
		if not hasattr(editObject, "_lastSelectionPos"):
			return
		try:
			editObject._lastSelectionPos = editObject.makeTextInfo(textInfos.POSITION_SELECTION)
		except (COMError, RuntimeError, NotImplementedError):
			return
		editObject.hasContentChangedSinceLastSelection = False

	def _stepWord(self, editObject, direction):
		"""Selects and speaks one Thai/CJK word; False hands the key back to the normal word move."""
		position = self._currentPosition(editObject)
		if position is None:
			return False
		lineInfo, lineText, spans, column, selectedIndex = position
		if selectedIndex is not None:
			targetIndex = selectedIndex + direction
		elif direction > 0:
			targetIndex = next((i for i, span in enumerate(spans) if span[0] > column or (span[0] == column == 0)), len(spans))
		else:
			targetIndex = next((i for i in range(len(spans) - 1, -1, -1) if spans[i][0] < column), -1)
		if targetIndex < 0 or targetIndex >= len(spans):
			return self._stepIntoNeighbourLine(lineInfo, direction)
		target = spans[targetIndex]
		if not self._selectSpan(lineInfo, lineText, target):
			return False
		log.debug(f"AbsoluteNotepadPlusPlus: word select {direction} index {targetIndex} span {target}")
		word = wordSplit.sliceByUnits(lineText, *target)
		self._speakWordDeferred(word)
		return True

	def _stepIntoNeighbourLine(self, lineInfo, direction):
		"""At a line edge: select the first word of the next line, or the last word of the previous one."""
		neighbour = lineInfo.copy()
		neighbour.collapse()
		if neighbour.move(textInfos.UNIT_LINE, 1 if direction > 0 else -1) == 0:
			return False
		neighbour.expand(textInfos.UNIT_LINE)
		neighbourText = neighbour.text.rstrip("\r\n")
		spans = wordSplit.wordSpans(neighbourText) or []
		if not spans:
			landing = neighbour.copy()
			landing.collapse()
			self._updateCaretQuietly(landing)
			self._speakWord("")
			return True
		span = spans[0] if direction > 0 else spans[-1]
		if not self._selectSpan(neighbour, neighbourText, span):
			return False
		log.debug(f"AbsoluteNotepadPlusPlus: word select {direction} into the neighbour line")
		self._speakWord(wordSplit.sliceByUnits(neighbourText, *span))
		return True

	def _speakWord(self, word, emptyText=None):
		self._cancelPendingWord()
		if word:
			speech.speakText(word)
		else:
			ui.message(emptyText or _("Blank"))
