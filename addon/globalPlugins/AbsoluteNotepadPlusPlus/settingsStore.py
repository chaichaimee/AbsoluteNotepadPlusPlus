# settingsStore.py

import json
import os

import globalVars
from logHandler import log

from . import sentenceRules

ADDON_NAME = "AbsoluteNotepadPlusPlus"
SETTINGS_FILE_NAME = "AbsoluteNotepadPlusPlus_settings.json"

DEFAULTS = {
	"addonEnabled": True,
	"fixSlowOpen": True,
	"bookmarkSpeech": True,
	"sayLineCommands": True,
	"bookmarkJumpSays": "number",
	"rememberPosition": True,
	"positionSays": "line",
	"sayFirstLine": True,
	"skipWhenSessionKept": True,
	"autoSaveOnClose": True,
	"autoSaveTimed": False,
	"autoSaveMinutes": 5,
	"keepNewestTab": True,
	"ownWindowPerFile": False,
	"ownWindowApplied": False,
	"sayTabAfterClose": False,
	"sayTabStatus": False,
	"sayLineNumber": False,
	"sayIndentLevel": False,
	"sayColumn": False,
	"mouseTracking": False,
	"fixLastBlankLine": True,
	"moveByWordCjk": False,
	"sentenceJump": True,
	"sentenceRules": sentenceRules.defaultRules(),
}

MINUTE_CHOICES = (1, 2, 3, 5, 10, 15, 30)

CHOICE_VALUES = {
	"bookmarkJumpSays": ("number", "text"),
	"positionSays": ("line", "nothing"),
}

_values = None


def dataDirectory():
	return os.path.join(globalVars.appArgs.configPath, "ChaiChaimee", ADDON_NAME)


def settingsPath():
	return os.path.join(dataDirectory(), SETTINGS_FILE_NAME)


def _isValid(name, value):
	if name == "autoSaveMinutes":
		return isinstance(value, int) and not isinstance(value, bool) and value in MINUTE_CHOICES
	if name in CHOICE_VALUES:
		return value in CHOICE_VALUES[name]
	if name == "sentenceRules":
		return isinstance(value, dict)
	return isinstance(value, bool)


def _readFromDisk():
	values = dict(DEFAULTS)
	try:
		with open(settingsPath(), "r", encoding="utf-8") as settingsFile:
			stored = json.load(settingsFile)
	except (OSError, ValueError):
		return values
	if not isinstance(stored, dict):
		return values
	for name in DEFAULTS:
		if name in stored and _isValid(name, stored[name]):
			values[name] = stored[name]
	values["sentenceRules"] = sentenceRules.sanitize(values["sentenceRules"])
	return values


def get(name):
	global _values
	if _values is None:
		_values = _readFromDisk()
	return _values[name]


def update(newValues):
	global _values
	if _values is None:
		_values = _readFromDisk()
	for name, value in newValues.items():
		if name in DEFAULTS and _isValid(name, value):
			_values[name] = sentenceRules.sanitize(value) if name == "sentenceRules" else value
	tempPath = settingsPath() + ".tmp"
	try:
		os.makedirs(dataDirectory(), exist_ok=True)
		with open(tempPath, "w", encoding="utf-8") as settingsFile:
			json.dump(_values, settingsFile, indent="\t")
		os.replace(tempPath, settingsPath())
	except OSError:
		log.debugWarning("AbsoluteNotepadPlusPlus: could not save settings", exc_info=True)
