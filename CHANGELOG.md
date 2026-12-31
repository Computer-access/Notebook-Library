# Changelog

## 2.6.0

### Closing a note
* **Control+W closes a note; Escape no longer does**, so a note can't be closed by accident.
  Escape still stops a large note that is loading. The note menu shows Close with Control+W.
* **Control+Shift+T opens again the note you closed last** (up to the last ten), also from the
  File menu: Reopen Closed Note.

### Faster editing
* **Control+Shift+K deletes the line the caret is on** and says the line you are now on.
  Control+Z brings it back.
* **Alt+Up and Alt+Down move the current line** up or down and say the line that moved.
* **Redo (Control+Y)** is in the note menu's Edit group.
* All of these are in the note menu (F10), the shortcut list (Shift+F1) and the manuals.

### Menus of the Applications key
* **The details box, the search results, the Trash, the list of sounds, the lists to choose from
  and the help pages have a menu** for the Applications key, Shift+F10 and right click: open,
  restore, delete forever, copy the line, copy all the text, tick, and the menu of the selected
  note. Before, only the tree, the note and the Find what box had one.
* The menu of the tree opens at the selected note, not where the mouse happens to be, and the
  menu of a note opens at the caret.

## 2.5.0

### One window
* **A note opens as a tab beside the list of notes, in the same window**, not as a second
  window. Alt+Tab lists Notebook Library once, however many notes are open.
  * F6 moves between the list of notes and the open note (it says the note's name).
  * Control+Tab and Control+Shift+Tab go to the next and previous open note.
  * Escape or Control+W closes the note, asking about unsaved changes as before; the next open
    note, or the list, gets the keyboard.
  * Previous and next note (Control+Page Up and Page Down) open in the same tab place.
  * The tab shows the note's name and "not saved" or "reading mode".
  * While the keyboard is in a note, F2, F5, Control+F, Control+I and Delete keep doing what
    they do in a note, not the main window's commands of the same keys.
* Changing Settings closes the open tabs (asking about unsaved changes) and opens them again
  afterwards, because the window is built again.
* **Settings, Notes: "Open each note in a window of its own"** brings back the separate note
  windows of 2.2.

### Fixed
* **Large notes open about four times faster in a tab.** The text box was filled while it still
  had its small first size and was then widened, so a large note was wrapped twice: a note of
  2.6 million characters took 13 seconds to show, and now takes about 3.

### Building
* **`run_from_source.cmd`** starts the program straight from the source code: it makes the
  `.venv` and installs the packages the first time, and runs no tests and builds nothing.
* The large-note test no longer stops `build.bat` on a slower computer (or with a screen reader
  reading along): it allows 90 seconds, which still catches the old two-minute hang, and prints
  how long reading, filling and showing the note took.

### Installer
* **You choose who it is for.** The installer asks on one page with plain radio buttons and
  check boxes (easy with a screen reader): only for me (no administrator rights,
  `%LOCALAPPDATA%\Programs\Notebook Library`) or everyone who uses the computer
  (`Program Files`, needs an administrator account). Administrators are asked once by Windows
  when the installer starts; standard users are not asked and install for themselves.
* **Start menu folder** "Notebook Library" with the program, the manual in English, Hindi and
  Kannada (web pages made from the program's own help and shortcut list, so they always match
  the program), and Uninstall.
* **An older copy is removed first**: one installed the other way (for me / for everyone) or in
  another folder, and the Inno Setup version from before 2.1. Settings, Apps then shows Notebook
  Library once. An update keeps the way it was installed, the desktop shortcut and starting with
  Windows as they were.
* The finish page starts the program without the installer's administrator rights.
* Silent install for administrators: `/S` with `/ALLUSERS` or `/CURRENTUSER`, `/NODESKTOP`,
  `/AUTOSTART` and `/D=folder`.
* Every build now installs and uninstalls the installer both ways on Windows and checks the
  files, the Start menu, Settings, Apps and that notes are never touched.

## 2.2.0

### Fixed
* **The program no longer hangs with Kannada, Hindi and other Indian-language notes.** The
  Windows text box looked for a font for every run of Indian letters by itself, which with a
  long note took minutes and made the window stop answering (it could not be focused or even
  closed, often after switching to other programs and back, when the window is drawn again).
  The text box now uses Nirmala UI, which has Latin and every Indian script, and that search
  is off: a note of 2.6 million Kannada characters now opens in about half a second instead
  of more than two minutes.
* **No more hidden message boxes.** An error that came while another program was in front
  (an autosave that failed, a note or a search that finished in the background) opened a
  message box that Windows kept hidden behind that program, while it locked the note window:
  the note could not be focused or closed. Such a message now waits until you come back to
  Notebook Library (the taskbar button flashes meanwhile), and Alt+Tab or the taskbar brings
  an open question forward. An autosave that keeps failing says so once, not every few
  minutes, and two autosaves can no longer pile up behind each other.
* If the window ever stops answering for 15 seconds, the program writes to error.log where it
  was, so the cause can be found.

### Changed
* **Each note opens in its own window.** Before, an open note locked the main window, and
  after going to another program and back the note could be hidden behind the main window or
  the main window could stay disabled. Now a note is a normal window with its own place on the
  taskbar and in Alt+Tab, the main window stays free, and several notes can be open at once.
  Opening a note that is already open brings its window to the front. A note that is open
  can't be renamed, moved or deleted until it is closed, and Restore from backup asks you to
  close open notes first. Closing the program closes every open note (unsaved changes are
  asked about one by one, and Cancel keeps the program open).
* **Quick note (Control+Q, Control+Alt+N) with today's note open** adds the line at the end of
  the open note and saves it, instead of writing the file behind the editor's back.

### Faster
* **Big notes open and save much faster.** Reading and writing RTF notes is 3 to 5 times
  faster. Going to a line, bookmarks and "line N" are instant in very long notes. While a big
  note is put into the window, the window no longer scrolls and redraws after every piece.
* **Control+Z right after opening a big note** no longer removes part of the note.
* **Find in a note** builds a list of matches once, so F3, Shift+F3, "match N of M", Count
  matches and List all matches are instant even with hundreds of thousands of matches. Earlier,
  numbering stopped above about 3 million characters; now it works for any size.
* **Find notes** keeps recently read notes in memory (up to about 48 million characters), so a
  second search over the same notes is much quicker. A change to a note is always seen.

### New in Find notes (Control+F in the main window)
* **Notebooks:** all notebooks, or only the selected one.
* **Match case, Whole word only, Regular expression.** Whole word works for Kannada and Hindi
  too (ಮನೆ does not match ಮನೆಯಲ್ಲಿ).
* Each result says **how many times** the word is in that note, and the total is spoken.
* The opened note starts with the same search, so F3 goes on to the next match.
* A new search cancels the one still running, and a wrong regular expression is reported
  instead of searching.


## 2.1.1

### Fixed
* **Keyboard focus after switching programs.** With a note open, coming back to Notebook
  Library from another program (taskbar, Alt+Tab) could leave the keyboard focus nowhere:
  Windows activated the main window, which is disabled while the note is open. Now the open
  note (or dialog) comes to the front and the keyboard goes back into the text box.

## 2.1.0

### New
* **RTF notes.** `.rtf` files in a notebook folder are listed and opened as notes, just like
  `.txt` files. Search, rename, move, Trash and backups handle them too. The editor works with
  plain text, so saving an RTF note writes simple RTF (text, paragraphs, tabs; Kannada and Hindi
  as Unicode, font Nirmala UI). Before an RTF file made by another program (WordPad, Word) is
  rewritten, the program asks once, and auto-save never rewrites such a file on its own.
* **Settings, Notes, "Save new notes as":** Text file (.txt, the default) or RTF file (.rtf).
  Existing notes keep their kind.
* **Control+O** copies an RTF file from anywhere into the selected notebook as an RTF note.
* **New Find window.** *Find what* is always an editable box. *Search mode* is a list: Normal
  text or Regular expression. In *Find what*, the Applications key, Shift+F10 or a right click
  opens a menu with the edit commands and *Insert regular expression* (building blocks such as
  any digit or start of line, and ready-made searches such as number, date, email, Kannada word).
  The pattern goes in at the cursor next to your own words, and the mode switches to Regular
  expression by itself; text already typed is protected (`page 1.5 ` + Number gives
  `page 1\.5 \d+`). The *Insert pattern* button opens the same menu. *List all matches* and
  *Count matches* left the window (Control+Shift+L in the note still lists all matches).
* **Menu for notes and notebooks in the tree** (Applications key, Shift+F10 or right click):
  open the note with Notepad, WordPad (if Windows has it), the default program or a program you
  choose; show it in its folder; copy its path; rename, move, export, delete. Notebooks have
  new note, open folder, copy path, rename, export, delete. Coming back to the window refreshes
  the details of the selected note.
* **Search history.** The search box of the main-window search (Control+F) remembers the last
  25 searches: Up and Down arrow or Alt+Down. A button clears the history.
* The installer is made with NSIS instead of Inno Setup. It shows the license and installs
  `LICENSE.txt` next to the program.
* Released under the GNU General Public License version 3 (GPL-3.0).

### Fixed
* `build.bat` failed after the project folder was moved (the `.venv` launchers point to the old
  folder) and had Unix line ends. It now calls `python -m ...`, repairs a broken `.venv`, says
  clearly when a running copy locks `dist`, and waits for a key so errors can be read.
* The Import window did not show `.nbl` backups.
* Whole-word search backwards (Shift+F3) could stop inside a longer word.
* A text file with a few damaged bytes was read as ANSI; UTF-16 files did not open.
* The auto-save timer kept running after a loading note was closed.
* Wrong values in `settings.json` (font size, auto-save minutes ...) are put back in range.

## 2.0.0

* **The rich editor is back for every note**, large ones too. The plain edit box tried in 1.1.1
  has no paragraph keys (Control+Shift+Down / Up did not select a paragraph), so it was dropped.
  Large notes are read in a background thread, the text box stays hidden while it is filled in
  pieces, and everything slow is prepared in the background. Escape, F10 and Alt+F4 work while
  loading.
* **No buttons inside the note.** Save, Save and done and Close are in a popup *note menu*:
  press **F10**, the **Applications key** or **Shift+F10**. It also holds Edit, Search,
  Bookmarks, Go to and View commands, each with its shortcut.
* **Searches without regular expressions**: ready-made searches for numbers, dates, emails,
  lines, Kannada and Hindi words, repeated words, and lines or words by what you type. They are
  listed in `notebooklibrary/patterns.py`, one line each.

## 1.1

* **New name: Notebook Library** (ನೋಟ್‌ಬುಕ್ ಲೈಬ್ರರಿ). Notes and settings from the older
  *NoteDiary* or *NoteKosha* folders are found automatically. Backups are `.nbl` files; `.nkb`
  and `.ndn` backups can still be imported.
* **Original sounds**, made from scratch by `tools/make_sounds.py`, with a volume setting.
* **Large text files** load in the background with spoken progress.
* **Search tools in the editor**: match case, whole word (correct for Kannada and Hindi),
  regular expression, "match 3 of 17", list all, replace, bookmarks, reading mode, previous and
  next note, "where am I" with percent.
* Editor keys: Control+H replace, Control+Shift+L list all matches, F3 / Shift+F3 next /
  previous match, Control+B bookmark, F2 / Shift+F2 next / previous bookmark, Control+Shift+B
  list bookmarks, Control+R reading mode, Control+Page Down / Page Up next / previous note.
