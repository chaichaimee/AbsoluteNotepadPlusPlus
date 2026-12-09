![NVDA Logo](https://www.nvaccess.org/files/nvda/documentation/userGuide/images/nvda.ico)

# Absolute Notepad++

Notepad++ made fast, spoken and effortless: numbered bookmarks, remembered positions, automatic saving and Thai word movement.

**author:** chai chaimee

**url:** https://github.com/chaichaimee/AbsoluteNotepadPlusPlus

## Introduction

Absolute Notepad++ makes Notepad++ comfortable to use with NVDA. It stops NVDA from freezing when you open files, tells you which bookmark you are on, remembers where you stopped reading in every file and takes you back there when you reopen it, saves your work for you, and lets you move word by word through Thai and Chinese, Japanese and Korean text.

It also reports your line number, indent level and column on request, switches between several Notepad++ windows with one key, and gives you a single menu and a settings page to turn each feature on or off.

All of its keys work only while Notepad++ has focus.

## Hot Keys

**Alt+Windows+P**

- Single Tap : Open the Absolute Notepad++ menu
- Double Tap : Open the Absolute Notepad++ settings

**Alt+\`**

- Switch to the next Notepad++ window

**Alt+Shift+\`**

- Switch to the previous Notepad++ window

**Ctrl+F2**

- Toggle a bookmark on the current line and hear its number

**F2**

- Go to the next bookmark and hear its number or its line

**Shift+F2**

- Go to the previous bookmark and hear its number or its line

**Ctrl+Right Arrow**

- Move to the next word, splitting Thai and CJK text (when enabled)

**Ctrl+Left Arrow**

- Move to the previous word, splitting Thai and CJK text (when enabled)

**Numpad 9 (desktop keyboard layout) or NVDA+Down Arrow (laptop keyboard layout)**

- Move the review cursor to the next line, including a blank last line

**Alt+F4, Ctrl+F4, Ctrl+W, Ctrl+Shift+W**

- Save the current file, then close

**Unassigned commands**

- Says the line number
- Says the indent level
- Says the column
- Says line number, indent level and column

These four commands have no key by default. Assign your own keys to them in NVDA's Input Gestures dialog, under the category "Absolute Notepad++".

## Features

### The Menu and the Settings

Press **Alt+Windows+P** once to open a small menu. It lists every on/off feature with its current state, for example "Say bookmarks on" or "Mouse tracking off", and a Settings item at the end. Press **Alt+Windows+P** twice to go straight to the settings page instead. The same page is also available in NVDA's own settings dialog under "Absolute Notepad++".

The menu contains these items, in this order: Say line number, Say indent level, Say column, Say bookmarks, Say tab number on switch, Mouse tracking, Say new tab when closing a tab, Move by word in Thai and CJK, Fix last blank line, Remember last position, Save when closing, Keep newest tab only, Each file in its own window, Fix slow file open, and Settings.

**How to use the menu:**

1. Press Alt+Windows+P once while you are in Notepad++.
2. Use Up Arrow and Down Arrow to move through the items. Home goes to the first item and End goes to the last. Moving past either end wraps around.
3. Press Enter on an item to switch it. NVDA announces the new state, for example "Fix last blank line off", and focus returns to Notepad++.
4. Press Enter on Settings to open the settings page, or press Escape to close the menu without changing anything.

Settings are saved automatically in your NVDA configuration folder and are kept between sessions.

### Fix Slow File Open

Notepad++ can make NVDA freeze for a while when a large file is loading. With this option on, NVDA no longer asks Notepad++ to answer accessibility queries that it cannot use anyway, so opening files stays smooth. It is on by default. If you turn it off, NVDA goes back to its normal behavior.

### Numbered Bookmarks

Notepad++ bookmarks are normally silent. With "Say bookmarks" on, you hear exactly what happened. The number of a bookmark is its place among all bookmarked lines in the file, counting from the top.

**Example:** You have bookmarks on lines 5, 20 and 40. Pressing F2 from the top lands on line 5 and you hear "Bookmark 1". The next F2 says "Bookmark 2", and so on.

**How it works:**

1. Press **Ctrl+F2** on a line. NVDA says "Bookmark 3" when the bookmark is added, or "Bookmark 3 removed" when you take it off again.
2. Press **F2** to jump to the next bookmark or **Shift+F2** to jump to the previous one.
3. On arrival you hear either the bookmark number or the text of the line. Choose which one with "On jump, say" in the settings: "Bookmark number" or "Line text".

If the number cannot be worked out, NVDA says "Bookmark added", "Bookmark removed" or "Bookmark toggled". When "Say bookmarks" is off, the keys behave exactly as Notepad++ normally does. The "On jump, say" choice is available only while "Say bookmarks" is on.

### Remember Last Position

The add-on keeps track of where your cursor was in each saved file. When you open that file again, or switch back to its tab, the cursor jumps to the place where you left off and NVDA says, for example, "Returned to line 128". Up to 500 files are remembered, and the oldest ones are forgotten first. New files that have no name yet, such as "new 1", are not remembered.

A saved position is used only when the cursor is still at the very start of the file, so it never moves you away from a place you have already chosen.

**Options (all in the "Last position" group of the settings):**

1. **Remember last position:** turns the feature on or off.
2. **On open, say:** "Line number" announces "Returned to line N". "Nothing" jumps silently.
3. **Say first line on open:** when on, NVDA reads the first line of the file as usual and then jumps. When off, the jump happens first, so NVDA reads the line you returned to instead of the first line.
4. **Skip if Notepad++ keeps its session:** when Notepad++ is already set to restore your last session or to use snapshot backup, it brings the cursor back by itself. With this option on, the add-on steps aside and does not interfere.

### Automatic Saving

Two options protect your work. Both save only files that already have a name and have unsaved changes. A new file that has not been named yet is never saved for you.

**Save when closing** (on by default)

1. When you close with **Alt+F4**, **Ctrl+F4**, **Ctrl+W** or **Ctrl+Shift+W**, the current file is saved first and then the close command is sent.
2. If Notepad++ still shows its "Save" question for a named file, the add-on answers Yes for you. If that does not work, NVDA announces the question so you can answer it yourself.

**Save every few minutes** (off by default)

1. Open the settings with Alt+Windows+P pressed twice.
2. In the "Saving" group, tick "Save every few minutes".
3. Choose how often with "Minutes": 1, 2, 3, 5, 10, 15 or 30.
4. Press OK. The current file is now saved at that interval. If a dialog is open at that moment, the save is simply tried again a little later.

### Keep Newest Tab Only

When this option is on, every time a different saved file comes into view, Notepad++'s own "Close All But Current" command is run, so that only the file you just opened stays in the tab bar. It is on by default. Turn it off in the menu or in the "Tabs" group of the settings if you prefer to keep many tabs open.

### Each File in Its Own Window

This option makes Notepad++ open every file in a separate window instead of a new tab. Notepad++ saves its settings when it closes, so the change is written to its configuration after Notepad++ has exited.

**How to use it:**

1. Turn on "Each file in its own window" in the "Tabs" group of the settings, or in the menu.
2. Close Notepad++ completely.
3. Start Notepad++ again. Each file you open now gets its own window.
4. To go back, turn the option off and close Notepad++ again. The add-on then restores the normal single-window behavior.

### Switching Between Notepad++ Windows

With several Notepad++ windows open, press **Alt+\`** to move to the next one and **Alt+Shift+\`** to move to the previous one. Minimized windows are restored. If only one window is open, NVDA says "No other Notepad++ window".

### Spoken Tab Information

**Say tab number on switch:** when you change to another file, NVDA says its position, for example "Tab 2 of 5".

**Say new tab when closing a tab:** after you close a file with Ctrl+F4, Ctrl+W or Ctrl+Shift+W, NVDA tells you where you landed, for example "Now on notes.txt, tab 1 of 4". If the tab number cannot be read, you hear only the file name.

Both options are off by default.

### Line, Indent and Column Information

Three options let NVDA tell you where you are in the text: "Say line number", "Say indent level" and "Say column". They are off by default.

**Automatic announcements:** when any of them is on, NVDA announces the chosen details each time the cursor arrives on a different line, for example "line 42, indent 2, column 5". If a line has no indentation you hear "no indent". The indent level is the indentation of the line divided by Notepad++'s indent width.

**On request:** the four unassigned commands under "Absolute Notepad++" in Input Gestures say the line number, the indent level, the column, or all three together at any time. If the information cannot be read, you hear "Not available".

**How to assign a key:**

1. Open NVDA menu, Preferences, Input Gestures.
2. Find the category "Absolute Notepad++".
3. Select "Says line number, indent level and column" (or any of the other three).
4. Press Add, then press the key you want to use.
5. Press OK.

### Mouse Tracking

Notepad++ can behave badly when NVDA reads text under the mouse. By default, mouse movement is therefore not spoken inside Notepad++. Turn on "Mouse tracking" in the menu or in the "Announcements" group of the settings if you want NVDA to read text under the mouse pointer.

### Move by Word in Thai and CJK

Normally Ctrl+Left Arrow and Ctrl+Right Arrow cannot find word boundaries in Thai, Chinese, Japanese or Korean, because these languages are written without spaces between words. With "Move by word in Thai and CJK" on, the add-on uses the word breaking data that comes with Windows to find real words.

**How it works:**

1. Turn on "Move by word in Thai and CJK" in the menu or in the first group of the settings.
2. Press **Ctrl+Right Arrow** or **Ctrl+Left Arrow**. The cursor jumps to the start of the next or previous word and NVDA speaks that word.
3. At the end or start of a line, the cursor continues to the first word of the next line or the last word of the previous line.
4. On an empty position you hear "Blank", or "End of line" when you reach the end of a line.

If Windows word breaking data for Thai is not available on the computer, or the feature is turned off, the keys work as normal. This option is off by default.

### Fix Last Blank Line

When a file ends with an empty line, NVDA's review cursor normally refuses to step from the last line of text onto that empty line. With this option on (the default), pressing **Numpad 9** on a desktop layout, or **NVDA+Down Arrow** on a laptop layout, moves the review cursor onto the blank last line and NVDA reads it. In every other situation the key does its normal job of moving the review cursor to the next line.

### Settings Page at a Glance

The settings page groups everything in one place:

**General:** Fix slow file open, Fix last blank line, Move by word in Thai and CJK.

**Bookmarks:** Say bookmarks, On jump say (Bookmark number or Line text).

**Last position:** Remember last position, On open say (Line number or Nothing), Say first line on open, Skip if Notepad++ keeps its session.

**Saving:** Save when closing, Save every few minutes, Minutes.

**Tabs:** Keep newest tab only, Each file in its own window.

**Announcements:** Say new tab when closing a tab, Say tab number on switch, Say line number, Say indent level, Say column, Mouse tracking.

Options that depend on another option are dimmed until that option is ticked.

## Support Me

If this tool has made your life easier, consider fueling the next update with a small donation.

[![Support me](https://img.shields.io/badge/Donate-Support%20Me-blue?style=for-the-badge&logo=stripe)](https://buy.stripe.com/dRm9AU1xQ3Ds22N6VK1VK01)

Your support means the world. Let's build something great together

© 2026 Chai Chaimee NVDA Add-on Released under GNU GPL
