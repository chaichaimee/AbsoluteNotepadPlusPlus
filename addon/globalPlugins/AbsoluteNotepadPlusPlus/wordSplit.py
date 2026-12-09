# wordSplit.py

import ctypes

from logHandler import log

LIBRARY_NAMES = ("icu.dll", "icuuc.dll")
UBRK_WORD = 1
UBRK_DONE = -1
WORD_STATUS_FLOOR = 100
MIN_SUFFIX_VERSION = 50
MAX_SUFFIX_VERSION = 99
THAI_SELF_TEST = "\u0e09\u0e31\u0e19\u0e23\u0e31\u0e01\u0e40\u0e18\u0e2d"

_engine = None
_engineLoaded = False


def utf16Length(text):
	return len(text.encode("utf-16-le", "surrogatepass")) // 2


def sliceByUnits(text, startUnit, endUnit):
	data = text.encode("utf-16-le", "surrogatepass")
	return data[startUnit * 2:endUnit * 2].decode("utf-16-le", "surrogatepass")


class _Engine:
	def __init__(self, library, suffix):
		self._open = self._bind(
			library, "ubrk_open", suffix, ctypes.c_void_p,
			[ctypes.c_int, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int32, ctypes.c_void_p],
		)
		self._first = self._bind(library, "ubrk_first", suffix, ctypes.c_int32, [ctypes.c_void_p])
		self._next = self._bind(library, "ubrk_next", suffix, ctypes.c_int32, [ctypes.c_void_p])
		self._status = self._bind(library, "ubrk_getRuleStatus", suffix, ctypes.c_int32, [ctypes.c_void_p])
		self._close = self._bind(library, "ubrk_close", suffix, None, [ctypes.c_void_p])

	@staticmethod
	def _bind(library, name, suffix, restype, argtypes):
		function = getattr(library, name + suffix)
		function.restype = restype
		function.argtypes = argtypes
		return function

	def spans(self, text):
		"""Returns (startUnit, endUnit) pairs, in UTF-16 units, of the word-like pieces of text."""
		data = text.encode("utf-16-le", "surrogatepass")
		unitCount = len(data) // 2
		buffer = ctypes.create_string_buffer(data, len(data) + 2)
		errorCode = ctypes.c_int32(0)
		iterator = self._open(UBRK_WORD, b"", buffer, unitCount, ctypes.byref(errorCode))
		if errorCode.value > 0 or not iterator:
			raise OSError(f"ubrk_open failed with ICU error {errorCode.value}")
		found = []
		try:
			start = self._first(iterator)
			while True:
				end = self._next(iterator)
				if end == UBRK_DONE:
					break
				piece = data[start * 2:end * 2].decode("utf-16-le", "surrogatepass")
				if self._status(iterator) >= WORD_STATUS_FLOOR and any(char.isalnum() for char in piece):
					found.append((start, end))
				start = end
		finally:
			self._close(iterator)
		return found


def _suffixFor(library):
	if hasattr(library, "ubrk_open"):
		return ""
	for version in range(MAX_SUFFIX_VERSION, MIN_SUFFIX_VERSION - 1, -1):
		if hasattr(library, f"ubrk_open_{version}"):
			return f"_{version}"
	return None


def _loadEngine():
	for name in LIBRARY_NAMES:
		try:
			library = ctypes.CDLL(name)
		except OSError:
			continue
		suffix = _suffixFor(library)
		if suffix is None:
			continue
		try:
			engine = _Engine(library, suffix)
			sample = engine.spans(THAI_SELF_TEST)
		except (AttributeError, OSError):
			log.debugWarning(f"AbsoluteNotepadPlusPlus: word breaker {name} could not be used", exc_info=True)
			continue
		if len(sample) < 2:
			log.warning(f"AbsoluteNotepadPlusPlus: {name} has no Thai word data, word move is unavailable")
			return None
		log.info(f"AbsoluteNotepadPlusPlus: word breaking ready through {name}")
		return engine
	log.warning("AbsoluteNotepadPlusPlus: no ICU library found, word move is unavailable")
	return None


def wordSpans(text):
	"""Returns word spans of text, or None when no word breaker is available."""
	global _engine, _engineLoaded
	if not _engineLoaded:
		_engineLoaded = True
		_engine = _loadEngine()
	if _engine is None:
		return None
	try:
		return _engine.spans(text)
	except OSError:
		log.debugWarning("AbsoluteNotepadPlusPlus: word breaking failed", exc_info=True)
		return None
