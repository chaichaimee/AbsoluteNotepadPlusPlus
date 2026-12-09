# nppTools.py

import ctypes
from ctypes import wintypes

import winUser

MAIN_WINDOW_CLASS = "Notepad++"
TAB_CONTROL_CLASS = "SysTabControl32"
SMTO_ABORTIFHUNG = 0x0002
SEND_TIMEOUT_MS = 250
SW_RESTORE = 9
VK_UNLOCK_KEY = 0x87
KEYEVENTF_KEYUP = 0x0002
TCM_GETITEMCOUNT = 0x1304
TCM_GETCURSEL = 0x130B
SCI_GETLENGTH = 2006
SCI_GETCURRENTPOS = 2008
SCI_GETTABWIDTH = 2121
SCI_GETINDENT = 2123
SCI_GETLINEINDENTATION = 2127
SCI_GETCOLUMN = 2129
SCI_GETLINECOUNT = 2154
SCI_LINEFROMPOSITION = 2166
SCI_POSITIONFROMLINE = 2167
DEFAULT_INDENT_WIDTH = 4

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
_user32.IsWindowVisible.argtypes = (wintypes.HWND,)
_user32.IsWindowVisible.restype = wintypes.BOOL
_user32.IsWindow.argtypes = (wintypes.HWND,)
_user32.IsWindow.restype = wintypes.BOOL
_user32.IsIconic.argtypes = (wintypes.HWND,)
_user32.IsIconic.restype = wintypes.BOOL
_user32.ShowWindow.argtypes = (wintypes.HWND, ctypes.c_int)
_user32.ShowWindow.restype = wintypes.BOOL
_user32.SetForegroundWindow.argtypes = (wintypes.HWND,)
_user32.SetForegroundWindow.restype = wintypes.BOOL
_user32.keybd_event.argtypes = (wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t)
_user32.keybd_event.restype = None

_EnumChildProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
_user32.EnumChildWindows.argtypes = (wintypes.HWND, _EnumChildProc, wintypes.LPARAM)
_user32.EnumChildWindows.restype = wintypes.BOOL


def sendMessage(hwnd, message, wParam=0, lParam=0):
	"""Returns the message result, or None if the window did not answer in time."""
	reply = ctypes.c_size_t(0)
	ok = _user32.SendMessageTimeoutW(
		hwnd, message, wParam, lParam, SMTO_ABORTIFHUNG, SEND_TIMEOUT_MS, ctypes.byref(reply),
	)
	if not ok:
		return None
	return reply.value


def _visibleTabControls(mainWindow):
	found = []

	@_EnumChildProc
	def collect(childHandle, _lParam):
		if winUser.getClassName(childHandle) == TAB_CONTROL_CLASS and _user32.IsWindowVisible(childHandle):
			found.append(childHandle)
		return True

	_user32.EnumChildWindows(mainWindow, collect, 0)
	return found


def tabStatus(mainWindow):
	"""Returns (number, total) of the selected tab, or None when it cannot be read."""
	for tabControl in _visibleTabControls(mainWindow):
		total = sendMessage(tabControl, TCM_GETITEMCOUNT)
		selected = sendMessage(tabControl, TCM_GETCURSEL)
		if not total or selected is None or selected >= total:
			continue
		return selected + 1, total
	return None


def notepadWindows():
	"""Visible top-level Notepad++ windows in a stable order."""
	windows = []
	handle = None
	while True:
		handle = _user32.FindWindowExW(None, handle, MAIN_WINDOW_CLASS, None)
		if not handle:
			break
		if _user32.IsWindowVisible(handle):
			windows.append(handle)
	return sorted(windows)


def activateWindow(hwnd):
	if not _user32.IsWindow(hwnd):
		return False
	if _user32.IsIconic(hwnd):
		_user32.ShowWindow(hwnd, SW_RESTORE)
	if _user32.SetForegroundWindow(hwnd):
		return True
	# A bare Alt tap would open the target's menu bar, so a harmless key unlocks the foreground instead.
	_user32.keybd_event(VK_UNLOCK_KEY, 0, 0, 0)
	_user32.keybd_event(VK_UNLOCK_KEY, 0, KEYEVENTF_KEYUP, 0)
	return bool(_user32.SetForegroundWindow(hwnd))


def lineInfo(editHandle):
	"""Returns (line, indentLevel, column), all 1-based except indentLevel, or None."""
	position = sendMessage(editHandle, SCI_GETCURRENTPOS)
	if position is None:
		return None
	line = sendMessage(editHandle, SCI_LINEFROMPOSITION, position)
	column = sendMessage(editHandle, SCI_GETCOLUMN, position)
	indentation = sendMessage(editHandle, SCI_GETLINEINDENTATION, line or 0)
	if line is None or column is None or indentation is None:
		return None
	indentWidth = sendMessage(editHandle, SCI_GETINDENT) or sendMessage(editHandle, SCI_GETTABWIDTH) or DEFAULT_INDENT_WIDTH
	return line + 1, indentation // indentWidth, column + 1


def endsWithBlankLine(editHandle):
	length = sendMessage(editHandle, SCI_GETLENGTH)
	lineCount = sendMessage(editHandle, SCI_GETLINECOUNT)
	if not length or not lineCount or lineCount < 2:
		return False
	return sendMessage(editHandle, SCI_POSITIONFROMLINE, lineCount - 1) == length
