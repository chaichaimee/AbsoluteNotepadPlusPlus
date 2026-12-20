# sentenceRules.py

import copy
import re

PROFILE_SPACED = "spaced"
PROFILE_THAI = "thai"
PROFILE_CJK = "cjk"
PROFILES = (PROFILE_SPACED, PROFILE_THAI, PROFILE_CJK)

TEXT_FIELDS = ("breakers", "skippable", "abbreviations", "mergeWithNext", "attachToPrevious")
NUMBER_FIELDS = ("minWords", "minCharacters")
MAX_TEXT_LENGTH = 600
MAX_COUNT = 20
# Lines longer than this are treated as one sentence so pattern matching stays fast on minified text.
MAX_LINE_CHARS = 20000

# Fields that apply to each profile; the settings panel disables the others.
FIELDS_BY_PROFILE = {
	PROFILE_SPACED: ("breakers", "skippable", "abbreviations", "minWords", "mergeWithNext", "attachToPrevious"),
	PROFILE_THAI: ("breakers", "skippable", "minWords", "mergeWithNext", "attachToPrevious"),
	PROFILE_CJK: ("breakers", "skippable", "minCharacters", "mergeWithNext", "attachToPrevious"),
}

DEFAULT_RULES = {
	PROFILE_SPACED: {
		"breakers": ".!?",
		"skippable": "\"')]}\u201d\u2019\u00bb",
		"abbreviations": "Mr Ms Mrs Dr St Prof Sr Jr vs etc e.g i.e",
		"minWords": 1,
		"minCharacters": 1,
		"mergeWithNext": "",
		"attachToPrevious": "",
	},
	PROFILE_THAI: {
		"breakers": "",
		"skippable": "",
		"abbreviations": "",
		"minWords": 2,
		"minCharacters": 1,
		"mergeWithNext": (
			"\u0e04\u0e38\u0e13\u0e04\u0e30 \u0e04\u0e38\u0e13\u0e04\u0e23\u0e31\u0e1a "
			"\u0e04\u0e38\u0e13\u0e1e\u0e35\u0e48 \u0e17\u0e48\u0e32\u0e19\u0e04\u0e30 "
			"\u0e17\u0e48\u0e32\u0e19\u0e04\u0e23\u0e31\u0e1a \u0e1e\u0e35\u0e48\u0e04\u0e30 "
			"\u0e1e\u0e35\u0e48\u0e04\u0e23\u0e31\u0e1a \u0e19\u0e49\u0e2d\u0e07\u0e04\u0e30 "
			"\u0e19\u0e49\u0e2d\u0e07\u0e04\u0e23\u0e31\u0e1a"
		),
		"attachToPrevious": (
			"\u0e04\u0e48\u0e30 \u0e04\u0e23\u0e31\u0e1a \u0e04\u0e30 "
			"\u0e19\u0e30\u0e04\u0e30 \u0e19\u0e30\u0e04\u0e23\u0e31\u0e1a "
			"\u0e08\u0e49\u0e30 \u0e08\u0e4a\u0e30"
		),
	},
	PROFILE_CJK: {
		"breakers": "\u3002\uff01\uff1f.!?",
		"skippable": "\u300d\u300f\uff09\u201d\u2019)",
		"abbreviations": "",
		"minWords": 1,
		"minCharacters": 1,
		"mergeWithNext": "",
		"attachToPrevious": "",
	},
}


def defaultRules():
	return copy.deepcopy(DEFAULT_RULES)


def sanitize(stored):
	"""Returns a complete, valid rules dictionary built from stored data; unknown or invalid values fall back to defaults."""
	rules = defaultRules()
	if not isinstance(stored, dict):
		return rules
	for profile in PROFILES:
		profileData = stored.get(profile)
		if not isinstance(profileData, dict):
			continue
		for name in TEXT_FIELDS:
			value = profileData.get(name)
			if isinstance(value, str) and len(value) <= MAX_TEXT_LENGTH:
				rules[profile][name] = value
		for name in NUMBER_FIELDS:
			value = profileData.get(name)
			if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= MAX_COUNT:
				rules[profile][name] = value
	return rules


def detectProfile(text):
	"""Chooses the rule set from the script of the text rather than from the speech language."""
	thaiCount = cjkCount = latinCount = 0
	for char in text:
		code = ord(char)
		if 0x0E00 <= code <= 0x0E7F:
			thaiCount += 1
		elif (
			0x3040 <= code <= 0x30FF or 0x3400 <= code <= 0x4DBF or 0x4E00 <= code <= 0x9FFF
			or 0xAC00 <= code <= 0xD7AF or 0xFF66 <= code <= 0xFF9F
		):
			cjkCount += 1
		elif char.isalpha():
			latinCount += 1
	if thaiCount and thaiCount >= cjkCount and thaiCount >= latinCount:
		return PROFILE_THAI
	if cjkCount and cjkCount >= latinCount:
		return PROFILE_CJK
	return PROFILE_SPACED


def _charClass(characters):
	return "[" + "".join(re.escape(char) for char in characters) + "]"


def _markClasses(breakers, skippable):
	"""Character classes for break marks and closing marks, kept disjoint and free of whitespace.

	Overlapping classes next to each other let the regex engine try many ways to split one run of characters.
	"""
	breakerChars = "".join(dict.fromkeys(char for char in breakers if not char.isspace()))
	skippableChars = "".join(
		dict.fromkeys(char for char in skippable if not char.isspace() and char not in breakerChars)
	)
	return _charClass(breakerChars), (_charClass(skippableChars) if skippableChars else "")


def _wordBefore(text, end):
	start = end
	while start > 0 and not text[start - 1].isspace():
		start -= 1
	return text[start:end]


def _wordSet(text):
	return set(text.split())


def _splitAtBreakers(text, start, end, breakers, skippable):
	"""Cuts text[start:end] after each run of breaker characters and the skippable marks that follow it."""
	if not breakers:
		return [(start, end)]
	breakerClass, skippableClass = _markClasses(breakers, skippable)
	if breakerClass == "[]":
		return [(start, end)]
	pattern = re.compile("(?<!" + breakerClass + ")" + breakerClass + "+" + (skippableClass + "*" if skippableClass else ""))
	pieces = []
	cursor = start
	for match in pattern.finditer(text, start, end):
		pieces.append((cursor, match.end()))
		cursor = match.end()
	if cursor < end:
		pieces.append((cursor, end))
	return pieces


def _trim(text, start, end):
	while start < end and text[start].isspace():
		start += 1
	while end > start and text[end - 1].isspace():
		end -= 1
	return start, end


def _spacedSegments(text, rules):
	breakers = rules["breakers"]
	if not breakers:
		return [_trim(text, 0, len(text))]
	abbreviations = _wordSet(rules["abbreviations"])
	skippable = rules["skippable"]
	breakerClass, skippableClass = _markClasses(breakers, skippable)
	if breakerClass == "[]":
		return [_trim(text, 0, len(text))]
	pattern = re.compile(
		"(?<!" + breakerClass + ")(" + breakerClass + "+)" + (skippableClass + "*" if skippableClass else "") + r"(\s+)"
	)
	segments = []
	cursor = 0
	for match in pattern.finditer(text):
		if match.group(1) == ".":
			lastWord = _wordBefore(text, match.start())
			if lastWord in abbreviations or re.fullmatch(r"[A-Z]", lastWord):
				continue
			if text[match.end():match.end() + 1].islower():
				continue
		segments.append(_trim(text, cursor, match.end()))
		cursor = match.end()
	segments.append(_trim(text, cursor, len(text)))
	return segments


def _thaiSegments(text, rules):
	segments = []
	for match in re.finditer(r"\S+", text):
		segments.extend(_splitAtBreakers(text, match.start(), match.end(), rules["breakers"], rules["skippable"]))
	return segments


def _cjkSegments(text, rules):
	return [
		_trim(text, start, end)
		for start, end in _splitAtBreakers(text, 0, len(text), rules["breakers"], rules["skippable"])
	]


def _key(text, rules):
	"""The text of a segment without surrounding spaces, break marks and closing marks, used to match exception lists."""
	return text.strip().strip(rules["breakers"] + rules["skippable"]).strip()


def _isShort(profile, segmentText, rules, wordCounter):
	if profile == PROFILE_CJK:
		return rules["minCharacters"] > 1 and len(re.sub(r"\s", "", segmentText)) < rules["minCharacters"]
	if rules["minWords"] <= 1:
		return False
	if profile == PROFILE_THAI:
		count = wordCounter(segmentText) if wordCounter else None
		return count is not None and count < rules["minWords"]
	return len(re.findall(r"\w+", segmentText)) < rules["minWords"]


def sentenceSpans(text, profile, rules, wordCounter=None):
	"""Returns (start, end) character offsets of each sentence in one line of text.

	wordCounter is a callable returning the number of words in a Thai segment, or None when no word breaker is available.
	"""
	profileRules = rules[profile]
	if len(text) > MAX_LINE_CHARS:
		start, end = _trim(text, 0, len(text))
		return [(start, end)] if start < end else []
	if profile == PROFILE_THAI:
		rawSegments = _thaiSegments(text, profileRules)
	elif profile == PROFILE_CJK:
		rawSegments = _cjkSegments(text, profileRules)
	else:
		rawSegments = _spacedSegments(text, profileRules)
	mergeWithNext = _wordSet(profileRules["mergeWithNext"])
	attachToPrevious = _wordSet(profileRules["attachToPrevious"])
	merged = []
	for start, end in rawSegments:
		if start >= end:
			continue
		segmentText = text[start:end]
		key = _key(segmentText, profileRules)
		if merged and key in attachToPrevious:
			merged[-1][1] = end
			continue
		if merged and merged[-1][2]:
			merged[-1][1] = end
			merged[-1][2] = False
			continue
		isOpen = key in mergeWithNext or _isShort(profile, segmentText, profileRules, wordCounter)
		merged.append([start, end, isOpen])
	return [(start, end) for start, end, _ in merged]
