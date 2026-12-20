![NVDA Logo](https://www.nvaccess.org/files/nvda/documentation/userGuide/images/nvda.ico)

# AbsoluteNotepadPlusPlus

Notepad++ made fast, spoken and effortless: numbered bookmarks, remembered positions, automatic saving and Thai word movement.

**author:** chai chaimee

**url:** https://github.com/chaichaimee/AbsoluteNotepadPlusPlus

## Introduction

Absolute Notepad++ makes Notepad++ faster and friendlier to use with NVDA. It stops NVDA from freezing while a file opens, tells you the number of each bookmark, confirms line commands such as duplicate, cut and move, remembers where you stopped reading in every file, saves your work automatically, and keeps your tabs tidy.

It also lets you move word by word through Thai, Chinese, Japanese and Korean text, and jump from sentence to sentence. Everything can be switched on or off from a quick menu or from a settings page, so the add-on behaves the way you want.

The add-on works only while Notepad++ has the focus. In every other program, its keys do nothing.

## Hot Keys

**Alt+Windows+P**

- Single Tap : Open the Absolute Notepad++ menu
- Double Tap : Switch the add-on on or off
- Triple Tap : Open the add-on settings

**Alt+`**

- Switch to the next Notepad++ window

**Alt+Shift+`**

- Switch to the previous Notepad++ window

**Ctrl+F2**

- Add or remove a bookmark on the current line and hear its number

**F2**

- Go to the next bookmark and hear its number or its line

**Shift+F2**

- Go to the previous bookmark and hear its number or its line

**Ctrl+Right Arrow**

- Move to the next word, splitting Thai and CJK text (when enabled)
- Pressed twice in a row : Jump to the next sentence

**Ctrl+Left Arrow**

- Move to the previous word, splitting Thai and CJK text (when enabled)
- Pressed twice in a row : Jump to the previous sentence

**Numpad 9 (desktop keyboard layout) or NVDA+Down Arrow (laptop keyboard layout)**

- Move the review cursor to the next line, including a blank last line

**Ctrl+D**

- Duplicate the line or selection and hear "Duplicated"

**Ctrl+L**

- Cut the current line and hear "Line cut"

**Ctrl+Shift+L**

- Delete the current line and hear "Line deleted"

**Ctrl+T**

- Swap the current line with the previous line and hear "Line swapped with previous"

**Ctrl+Shift+Up Arrow**

- Move the line up and hear "Line moved up"

**Ctrl+Shift+Down Arrow**

- Move the line down and hear "Line moved down"

**Alt+F4, Ctrl+F4, Ctrl+W, Ctrl+Shift+W**

- Save the current file, then close

**Commands without a key**

- Say the line number
- Say the indent level
- Say the column
- Say the line number, indent level and column

Assign a key to each of these in NVDA's Input Gestures dialog, under the category Absolute Notepad++.

## Features

### Quick Menu

Press Alt+Windows+P once to open a small list of switches. Each item is spoken with its current state, for example "Say bookmarks on".

The list contains, in this order: Absolute Notepad++, Say line number, Say indent level, Say column, Say bookmarks, Say line commands, Say tab number on switch, Mouse tracking, Say new tab when closing a tab, Move by word in Thai and CJK, Fix last blank line, Remember last position, Save when closing, Keep newest tab only, Each file in its own window, Fix slow file open, and Settings.

**How to use it:**

1. Press Alt+Windows+P once. The menu opens on its first item.
2. Press Up Arrow or Down Arrow to move through the items. Home goes to the first item and End goes to the last.
3. Press Enter to flip the chosen switch. NVDA says its new state, for example "Mouse tracking on", and you return to Notepad++.
4. Choose Settings and press Enter to open the add-on settings instead.
5. Press Escape to close the menu without changing anything.

### Switching the Add-on On and Off

Press Alt+Windows+P twice to switch the whole add-on off. NVDA says "Absolute Notepad++ off", and Notepad++ behaves as it normally does with NVDA. Press the same key twice again to hear "Absolute Notepad++ on" and bring every feature back. This is the only key that stays active while the add-on is off.

### Fix Slow File Open

While Notepad++ is busy loading a large file, NVDA can freeze because it keeps asking Notepad++ for information it cannot give. With this option on, NVDA no longer asks, and the freeze when opening files is gone. This option is on by default.

### Bookmark Numbers

Bookmarks are numbered by their order in the file, from the top down. The first bookmarked line is Bookmark 1, the next is Bookmark 2, and so on.

**Example:** a file has bookmarks on lines 4, 10 and 30. Pressing F2 on line 4 takes you to line 10, and NVDA says "Bookmark 2".

1. Move to a line and press Ctrl+F2. NVDA says "Bookmark" followed by its number, for example "Bookmark 3".
2. Press Ctrl+F2 again on the same line to remove the bookmark. NVDA says, for example, "Bookmark 3 removed".
3. Press F2 to go to the next bookmark, or Shift+F2 to go to the previous one.
4. After the jump, NVDA says the bookmark number or reads the text of the line, depending on the setting "On jump, say".

If NVDA cannot work out the number, it says "Bookmark added", "Bookmark removed" or "Bookmark toggled" instead. The option "Say bookmarks" switches all of this speech on or off; when it is off, the keys work as usual in Notepad++.

### Line Commands

Notepad++ line commands are silent. With "Say line commands" on, NVDA confirms each one:

- Ctrl+D says "Duplicated".
- Ctrl+L says "Line cut".
- Ctrl+Shift+L says "Line deleted".
- Ctrl+T says "Line swapped with previous".
- Ctrl+Shift+Up Arrow says "Line moved up".
- Ctrl+Shift+Down Arrow says "Line moved down".

When a line cannot move any further, because it is already the first or the last line, NVDA says "Cannot move". This option is on by default.

### Remember Last Position

The add-on remembers the caret position of each saved file. When you open the same file again, the caret goes back to the place where you stopped, and NVDA says "Returned to line" followed by the line number.

Untitled files such as "new 1" are not remembered. The add-on keeps the positions of the 500 most recently used files.

Related options in the Last position group:

- **Remember last position:** switches the feature on or off.
- **On open, say:** choose Line number to hear "Returned to line", or Nothing to stay silent.
- **Say first line on open:** when on, NVDA reads the first line and then moves to your remembered place. When off, the caret moves first and NVDA reads the remembered line.
- **Skip if Notepad++ keeps its session:** when Notepad++ already restores your last session or snapshot by itself, the add-on steps aside.

### Automatic Saving

**Save when closing** (on by default): pressing Alt+F4, Ctrl+F4, Ctrl+W or Ctrl+Shift+W first saves the current file if it has unsaved changes, and then closes it. If Notepad++ still asks "Save file ... ?" for a named file, the add-on answers Yes for you. If that answer does not work, NVDA announces the question so you can answer it yourself. Untitled files are never saved automatically.

**Save every few minutes** (off by default): saves the current named file on a timer. Choose the interval in Minutes: 1, 2, 3, 5, 10, 15 or 30. If a dialog is open when the time comes, the add-on tries again a little later.

### Keep Newest Tab Only

With this option on (the default), each time a file is shown, all other tabs are closed using Notepad++'s own command Close All but Current Document. Only the file you have just opened stays open.

### Each File in Its Own Window

This option makes Notepad++ open every file in a separate window instead of a new tab. Use Alt+` and Alt+Shift+` to move between the windows.

1. Turn on "Each file in its own window" in the menu or in the settings.
2. Close Notepad++. The add-on changes the Notepad++ configuration at that moment.
3. Start Notepad++ again. Every file you open now gets its own window.
4. To go back, turn the option off and close Notepad++ again. The original behaviour returns.

### Switching Between Notepad++ Windows

Alt+` goes to the next Notepad++ window and Alt+Shift+` goes to the previous one, wrapping around at the ends. If only one Notepad++ window is open, NVDA says "No other Notepad++ window". A minimised window is restored when you switch to it.

### Spoken Tab and Line Information

These options are in the Announcements group. All of them are off by default.

- **Say new tab when closing a tab:** after you close a tab, NVDA says, for example, "Now on notes.txt, tab 2 of 5".
- **Say tab number on switch:** when you change tabs, NVDA says, for example, "Tab 2 of 5".
- **Say line number, Say indent level, Say column:** when you move to a new line, NVDA says what you have chosen, for example "line 12, indent 2, column 5". A line with no indentation is announced as "no indent".
- **Mouse tracking:** when off, NVDA does not speak what is under the mouse pointer in Notepad++. This lowers the chance of NVDA struggling with the editor.

You can also ask for this information at any time with the four commands that have no key assigned (see Hot Keys).

### Thai and CJK Word Movement

Thai, Chinese, Japanese and Korean are written without spaces, so Ctrl+Right Arrow and Ctrl+Left Arrow normally jump over whole phrases. When "Move by word in Thai and CJK" is on, each press selects and speaks exactly one word. This option is off by default.

1. Turn on "Move by word in Thai and CJK" in the menu or in the settings.
2. Place the caret in a line of Thai or CJK text.
3. Press Ctrl+Right Arrow. The next word is selected and spoken.
4. Keep pressing to go word by word. At the end of a line, the first word of the next line is selected. Ctrl+Left Arrow does the same in the other direction.

If the word splitting cannot be used on your computer, the keys act as normal Notepad++ word movement.

### Sentence Jump

While word movement is on, press Ctrl+Right Arrow twice in a row to jump to the start of the next sentence, or Ctrl+Left Arrow twice in a row to jump to the start of the previous one. The sentence is spoken. At the edge of a line, the jump continues into the neighbouring line. This works with the option "Jump by sentence when Ctrl+Left/Right is pressed twice", which is on by default.

The add-on looks at the writing in the line and chooses the matching rules by itself:

- **Languages with spaces, such as English:** a sentence ends at . ! or ? followed by a space. A full stop does not end a sentence after an abbreviation (the default list is Mr, Ms, Mrs, Dr, St, Prof, Sr, Jr, vs, etc, e.g, i.e), after a single capital letter, or when the next word starts with a small letter.
- **Thai:** sentences are separated by spaces. A piece shorter than two words joins the next one. Polite endings such as ค่ะ and ครับ stay with the sentence before them, and openings such as คุณคะ and คุณครับ join the sentence after them.
- **Chinese, Japanese and Korean:** a sentence ends at 。！？ or . ! ?.

**How to change the sentence rules:**

1. Open the settings with Alt+Windows+P pressed three times, and find the Sentence jump group.
2. In "Rules for", choose Languages with spaces, Thai, or Chinese, Japanese and Korean.
3. Edit the fields: Sentence end marks, Closing marks allowed after an end mark, Abbreviations that do not end a sentence, Words or segments that join the next sentence, Words or segments that join the previous sentence, and the shortest sentence in words or in characters. Entering 1 for the shortest sentence turns merging off.
4. Fields that do not apply to the chosen language are greyed out. Each language keeps its own values.
5. Press OK to save.

### Fix Last Blank Line

When a file ends with an empty line, the review cursor cannot normally reach it, because NVDA refuses to step from the last line of text onto the empty line. With this option on (the default), Numpad 9 on the desktop layout, or NVDA+Down Arrow on the laptop layout, takes the review cursor onto that blank last line and NVDA reads it.

### Settings

Open the settings with Alt+Windows+P pressed three times, or find Absolute Notepad++ in the NVDA Settings dialog. The page contains:

- Enable Absolute Notepad++
- Fix slow file open
- Fix last blank line (numpad 9)
- Move by word in Thai and CJK (Ctrl+Left/Right)
- Sentence jump group, with the rules described above
- Bookmarks group: Say bookmarks, and On jump, say (Bookmark number or Line text)
- Say line commands
- Last position group: Remember last position, On open, say (Line number or Nothing), Say first line on open, Skip if Notepad++ keeps its session
- Saving group: Save when closing, Save every few minutes, Minutes
- Tabs group: Keep newest tab only, Each file in its own window
- Announcements group: Say new tab when closing a tab, Say tab number on switch, Say line number, Say indent level, Say column, Mouse tracking

Your choices are saved in the ChaiChaimee folder inside your NVDA configuration folder.

## Support Me

If this tool has made your life easier, consider fueling the next update with a small donation.

[![Support me](https://img.shields.io/badge/Donate-Support%20Me-blue?style=for-the-badge&logo=stripe)](https://buy.stripe.com/dRm9AU1xQ3Ds22N6VK1VK01)

Your support means the world. Let's build something great together

© 2026 Chai Chaimee NVDA Add-on Released under GNU GPL
