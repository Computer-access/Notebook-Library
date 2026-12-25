# Notebook Library

**A simple, screen-reader friendly notes program for Windows.**
Made for blind and low-vision users: every action is spoken through NVDA, JAWS or other screen
readers (or the Windows voice), every command is on the keyboard, and soft sounds mark events.
The program speaks **English, Hindi (हिन्दी) and Kannada (ಕನ್ನಡ)**.

Notes are ordinary files that stay yours, readable with any other program:

    Documents\NotebookLibrary\<Notebook>\<Note>.txt   (or .rtf)

## Features

* **Notebooks and notes in one tree.** The Applications key, Shift+F10 or a right click on a
  note opens a menu: open it in Notepad, WordPad, the default program or a program you choose,
  show it in its folder, copy its path, rename, move, export, delete.
* **One window.** A note opens as a tab beside the tree, so Alt+Tab lists Notebook Library once.
  F6 moves between the tree and the note, Control+Tab between open notes, Control+W
  closes a note and Control+Shift+T opens it again. Notes can open in windows of their own instead (Settings, Notes).
* **Today's note** (Control+T), made for you with today's date. **Quick note** (Control+Q, or
  Control+Alt+N from any program) adds one line with the time to today's note.
* **Text and RTF notes.** `.txt` by default; `.rtf` files in the notes folder are notes too, and
  new notes can be saved as RTF (Settings, Notes). Control+O adds an RTF file from anywhere.
* **An editor built for reading long notes** with a screen reader: very large files load in the
  background with spoken progress, "where am I" (line, column, percent), go to line, bookmarks,
  reading mode, delete or move a line (Control+Shift+K, Alt+Up, Alt+Down), previous and next note (yesterday and tomorrow for daily notes). All commands are
  in a note menu: F10 or the Applications key.
* **Find and replace** with match case and whole word (correct for Kannada and Hindi words), and
  a *Regular expression* mode. Patterns (any digit, start of line, number, date, email, Kannada
  word, repeated word ...) can be inserted at the cursor from a menu, next to your own words, so
  no one needs to remember the syntax.
* **Search all notes** (Control+F in the main window), in titles and text, with a search history.
* **Trash** for deleted notes and notebooks, **backups** (`.nbl`, a normal zip) and restore.
* **Settings**: language, notes folder, date style, 12/24-hour time, sort order, save format,
  auto-save, text size, speech, sounds and volume.

Press **F1** in the program for help and **Shift+F1** for all keyboard shortcuts.

## Download and install

Get `NotebookLibrary-Setup-<version>.exe` from the **Releases** page and run it. It asks who it is
for: only for you (no administrator rights, `%LOCALAPPDATA%\Programs\Notebook Library`) or everyone
who uses the computer (`Program Files`, needs an administrator account). It makes a Start menu
folder with the program, the manual in English, Hindi and Kannada, and Uninstall, and can start the
program with Windows (so Control+Alt+N always works). An older copy is removed first.
Uninstalling never deletes your notes. 64-bit Windows 10 or 11 is needed.

Silent install: `NotebookLibrary-Setup-<version>.exe /S` with `/ALLUSERS` or `/CURRENTUSER`,
`/NODESKTOP`, `/AUTOSTART` and `/D=folder` (last). Silent uninstall: `uninstall.exe /S`.

## Build from source

Needs 64-bit Python 3.11 or newer from python.org ("Add python.exe to PATH" ticked).

| Step | Command | Result |
|---|---|---|
| Run while developing | `run_from_source.cmd` (or `python main.py`) | the program, from source, without tests or building |
| Tests | `python -m unittest discover -s tests` | pure Python, no wxPython needed |
| Program | `build.bat` | `dist\NotebookLibrary\NotebookLibrary.exe` |
| Installer | `build_installer.cmd` | `installer\output\NotebookLibrary-Setup-<version>.exe` |

* `build.bat` makes (or repairs) the virtual environment `.venv`, installs `requirements.txt`,
  runs the tests and builds with PyInstaller (`NotebookLibrary.spec`). Close Notebook Library
  first: a running copy locks the `dist` folder.
* `build.bat` also writes the manuals (`tools/make_manuals.py`) into `dist\NotebookLibrary\manuals`.
* `build_installer.cmd` runs `build.bat`, then NSIS 3 (https://nsis.sourceforge.io) with
  `installer\NotebookLibrary.nsi`. `build_installer.cmd nobuild` only makes the installer.
* Both take `nopause` as an argument for use in scripts.
* The version number lives in one place: `APP_VERSION` in `notebooklibrary/config.py`.
* GitHub Actions (`.github/workflows/build.yml`) runs the tests on every push and pull request and
  builds the program and the installer, then installs and uninstalls it both ways
  (`tools/test_installer.ps1`). Pushing a tag such as `v2.1.0` publishes a release with the
  installer attached.

## Project layout

```
main.py                     start-up
notebooklibrary/
  app.py                    wx.App, single instance, start-up options (--minimized)
  context.py                settings, speech, sounds and storage shared by all windows
  config.py                 APP_NAME, APP_VERSION, paths and settings (settings.json)
  storage.py                notebooks, notes (.txt / .rtf), trash, search, backups - no GUI
  rtf.py                    RTF to text and text to RTF - no GUI
  search_tools.py           find, whole word for Indian scripts, replace - no GUI
  patterns.py               ready-made search patterns and building blocks
  textutil.py               text positions for the Windows text box
  i18n.py                   every word the program says, in English, Hindi and Kannada
  ui_main.py                main window: tree, menus, import / export
  ui_editor.py              note editor (a tab, or a window of its own) and its note menu
  ui_dialogs.py             Find, Search, Trash and Settings windows
  ui_common.py              small shared dialogs
  speech.py, sounds.py      screen reader output and sound effects
  resources/sounds/         the .wav files
tests/                      unit tests
tools/make_sounds.py        makes every sound from scratch
tools/make_manuals.py       writes the Start menu manuals from the help text
tools/test_installer.ps1    installs and uninstalls the installer (GitHub build only)
installer/NotebookLibrary.nsi   NSIS installer script
build.bat, build_installer.cmd  build scripts
run_from_source.cmd         starts the program from source (makes .venv the first time)
```

## Translating

All text is in `notebooklibrary/i18n.py`, one entry per message: `key: (English, Hindi, Kannada)`.
To add a language, add one more item to every entry and a line in `LANGS` and `_INDEX`.

## Sounds

The `.wav` files in `notebooklibrary/resources/sounds` are made by `tools/make_sounds.py` with the
Python standard library alone. Edit that script and run `python tools/make_sounds.py`, or drop in
your own 16-bit mono `.wav` with the same file name.

## Changes

See [CHANGELOG.md](CHANGELOG.md).

## License

Notebook Library is free software, released under the
[GNU General Public License version 3](LICENSE) (GPL-3.0). You may use, study, share and change
it; copies and changed versions you share must stay under the same license, with their source code.
