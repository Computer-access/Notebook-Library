# -*- coding: utf-8 -*-
"""File storage for Notebook Library.

Layout on disk:
    <root>/<Notebook>/<Note title>.txt     (plain UTF-8 text, the default)
    <root>/<Notebook>/<Note title>.rtf     (RTF, for example copied in from WordPad or Word)
    <root>/.trash/<id>/meta.json + item

Both kinds of file are notes. The editor works with plain text, so an RTF note is read as
text and, when saved, written back as simple RTF (text, paragraphs and tabs). New notes are
made as .txt unless the setting "save new notes as RTF" is on.

If a notebook holds both "Plan.txt" and "Plan.rtf", the RTF one is listed with its
extension ("Plan.rtf") so both can be told apart and opened.

There is no GUI code in this file, so it can be tested on its own.
"""
import json
import os
import shutil
import threading
import zipfile
from collections import OrderedDict, namedtuple
from datetime import datetime

from . import search_tools
from .rtf import RTF_GENERATOR, RtfError, looks_like_rtf, rtf_to_text, text_to_rtf

NOTE_EXT = ".txt"
RTF_EXT = ".rtf"
NOTE_EXTS = (NOTE_EXT, RTF_EXT)
NOTE_FORMATS = ("txt", "rtf")
INVALID_CHARS = '\\/:*?"<>|'
MAX_NAME_LENGTH = 100
MAX_IMPORT_FILE = 50 * 1024 * 1024
LARGE_NOTE_BYTES = 300 * 1024      # above this the editor loads in pieces and details skip word counts
SEARCH_READ_LIMIT = 40 * 1024 * 1024
TEXT_CACHE_CHARS = 48 * 1000 * 1000    # note texts kept in memory for search and details
RESERVED_NAMES = (
    {"CON", "PRN", "AUX", "NUL"}
    | {"COM%d" % i for i in range(1, 10)}
    | {"LPT%d" % i for i in range(1, 10)}
)

NoteInfo = namedtuple("NoteInfo", "title created modified")
SearchResult = namedtuple("SearchResult", "notebook title line snippet in_text count",
                          defaults=(0,))
TrashItem = namedtuple("TrashItem", "id kind notebook title deleted")


class StorageError(Exception):
    """Raised with a short code. The GUI turns the code into a friendly message."""

    def __init__(self, code, name=""):
        super().__init__(code)
        self.code = code
        self.name = name


def clean_name(name):
    """Check a notebook or note name. Returns the cleaned name or raises."""
    value = (name or "").strip()
    if not value:
        raise StorageError("empty")
    if len(value) > MAX_NAME_LENGTH:
        raise StorageError("too_long", value)
    if value.startswith(".") or value.endswith("."):
        raise StorageError("invalid_chars", value)
    if any(c in INVALID_CHARS or ord(c) < 32 for c in value):
        raise StorageError("invalid_chars", value)
    if value.split(".")[0].strip().upper() in RESERVED_NAMES:
        raise StorageError("reserved", value)
    return value


def unique_name(base, exists):
    """Return base, or 'base (2)', 'base (3)' ... until exists() is False."""
    if not exists(base):
        return base
    n = 2
    while exists("%s (%d)" % (base, n)):
        n += 1
    return "%s (%d)" % (base, n)


def _decode(data):
    """Bytes of a text file -> str. UTF-8 (with or without BOM), UTF-16 with BOM,
    otherwise the Windows code page so an old ANSI file still opens."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    # a UTF-8 file with a few damaged bytes must not be turned into nonsense as a whole
    text = data.decode("utf-8-sig", errors="replace")
    if text.count("�") * 100 <= max(1, len(text)):
        return text
    return data.decode("cp1252", errors="replace")


def _read_text(path):
    with open(path, "rb") as f:
        return _decode(f.read()).replace("\r\n", "\n").replace("\r", "\n")


def _write_bytes(path, data):
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def _write_text(path, text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    _write_bytes(path, text.replace("\n", "\r\n").encode("utf-8"))


def is_rtf_path(path):
    return path.lower().endswith(RTF_EXT)


def read_note_file(path):
    """The text of a note file, .txt or .rtf. A file named .rtf that is really plain text
    is read as text."""
    if is_rtf_path(path):
        with open(path, "rb") as f:
            data = f.read()
        try:
            return rtf_to_text(data)
        except RtfError:
            return _decode(data).replace("\r\n", "\n").replace("\r", "\n")
    return _read_text(path)


def write_note_file(path, text):
    if is_rtf_path(path):
        _write_bytes(path, text_to_rtf(text))
    else:
        _write_text(path, text)


def _strip_ext(name):
    low = name.lower()
    for ext in NOTE_EXTS:
        if low.endswith(ext):
            return name[:-len(ext)], ext
    return name, None


def _created(st):
    return getattr(st, "st_birthtime", st.st_ctime)


class TextCache:
    """Texts of note files, kept while the file is unchanged (same size and time).

    Searching all notes a second time, or moving through the tree, then reads nothing from
    disk and does not parse RTF again. Thread safe: the search runs in a background thread.
    """

    def __init__(self, limit=TEXT_CACHE_CHARS):
        self.limit = limit
        self._items = OrderedDict()      # path -> (stamp, text, counts or None)
        self._chars = 0
        self._lock = threading.Lock()

    @staticmethod
    def _stamp(path):
        st = os.stat(path)
        return (st.st_size, st.st_mtime_ns)

    def get(self, path, stamp=None):
        """(text, counts) of a file; counts is None until put_counts. Reads the file if needed."""
        stamp = stamp or self._stamp(path)
        with self._lock:
            item = self._items.get(path)
            if item is not None and item[0] == stamp:
                self._items.move_to_end(path)
                return item[1], item[2]
        text = read_note_file(path)
        self._put(path, stamp, text, None)
        return text, None

    def _put(self, path, stamp, text, counts):
        with self._lock:
            old = self._items.pop(path, None)
            if old is not None:
                self._chars -= len(old[1])
            if len(text) > self.limit // 4:
                return                     # one huge note would push all others out
            self._items[path] = (stamp, text, counts)
            self._chars += len(text)
            while self._chars > self.limit and self._items:
                _p, item = self._items.popitem(last=False)
                self._chars -= len(item[1])

    def put_counts(self, path, stamp, text, counts):
        self._put(path, stamp, text, counts)

    def forget(self, path):
        with self._lock:
            old = self._items.pop(path, None)
            if old is not None:
                self._chars -= len(old[1])

    def clear(self):
        with self._lock:
            self._items.clear()
            self._chars = 0


class Storage:
    def __init__(self, root, note_format="txt"):
        self.root = root
        self.trash_root = os.path.join(root, ".trash")
        self.note_format = note_format if note_format in NOTE_FORMATS else "txt"
        self.cache = TextCache()

    @property
    def default_ext(self):
        """Extension of newly made notes."""
        return RTF_EXT if self.note_format == "rtf" else NOTE_EXT

    # ---------- paths ----------
    def ensure_root(self):
        os.makedirs(self.root, exist_ok=True)
        os.makedirs(self.trash_root, exist_ok=True)

    def _nb_path(self, nb):
        return os.path.join(self.root, clean_name(nb))

    def _find_note(self, nb, title):
        """Path of the existing file for a note title, or None."""
        folder = self._nb_path(nb)
        title = clean_name(title)
        for ext in NOTE_EXTS:
            path = os.path.join(folder, title + ext)
            if os.path.isfile(path):
                return path
        if _strip_ext(title)[1]:            # "Plan.rtf" when Plan.txt also exists
            path = os.path.join(folder, title)
            if os.path.isfile(path):
                return path
        return None

    def _note_path(self, nb, title, ext=None):
        """The note's file if it exists, otherwise where a new note would be written."""
        found = self._find_note(nb, title)
        if found is not None:
            return found
        return os.path.join(self._nb_path(nb), clean_name(title) + (ext or self.default_ext))

    def note_format_of(self, nb, title):
        """'rtf' or 'txt'."""
        return "rtf" if is_rtf_path(self._note_path(nb, title)) else "txt"

    def is_foreign_rtf(self, nb, title):
        """True for an RTF note that another program wrote (it may have formatting that a
        save from here would drop). Notes this program wrote carry its generator mark."""
        path = self._find_note(nb, title)
        if path is None or not is_rtf_path(path):
            return False
        try:
            with open(path, "rb") as f:
                head = f.read(4096)
        except OSError:
            return False
        return looks_like_rtf(head) and RTF_GENERATOR not in head

    def notebook_exists(self, nb):
        try:
            return os.path.isdir(self._nb_path(nb))
        except StorageError:
            return False

    def note_exists(self, nb, title):
        try:
            return os.path.isfile(self._note_path(nb, title))
        except StorageError:
            return False

    # ---------- listing ----------
    def list_notebooks(self):
        if not os.path.isdir(self.root):
            return []
        names = []
        for entry in os.scandir(self.root):
            if entry.is_dir() and not entry.name.startswith("."):
                names.append(entry.name)
        return sorted(names, key=lambda s: s.casefold())

    def list_notes(self, nb, sort="name"):
        folder = self._nb_path(nb)
        notes = []
        if not os.path.isdir(folder):
            return notes
        found = []
        for entry in os.scandir(folder):
            if not entry.is_file():
                continue
            stem, ext = _strip_ext(entry.name)
            if ext is None or not stem:
                continue
            try:
                clean_name(stem)
            except StorageError:
                continue                     # a name this program could not handle
            found.append((NOTE_EXTS.index(ext), stem, entry))
        found.sort(key=lambda f: f[0])       # .txt first, so it keeps the plain title
        used = set()
        for _order, stem, entry in found:
            title = stem if stem.casefold() not in used else entry.name
            used.add(title.casefold())
            st = entry.stat()
            notes.append(NoteInfo(title, _created(st), st.st_mtime))
        if sort == "newest":
            notes.sort(key=lambda n: n.modified, reverse=True)
        else:
            notes.sort(key=lambda n: n.title.casefold())
        return notes

    # ---------- create / read / write ----------
    def create_notebook(self, name):
        name = clean_name(name)
        path = self._nb_path(name)
        if os.path.exists(path):
            raise StorageError("exists", name)
        os.makedirs(path)
        return name

    def ensure_notebook(self, name):
        name = clean_name(name)
        os.makedirs(self._nb_path(name), exist_ok=True)
        return name

    def create_note(self, nb, title, text="", fmt=None):
        """Make a note. `fmt` is 'txt' or 'rtf'; by default the setting decides."""
        title = clean_name(title)
        if not self.notebook_exists(nb):
            raise StorageError("no_notebook", nb)
        if self._find_note(nb, title) is not None:
            raise StorageError("exists", title)
        ext = {"txt": NOTE_EXT, "rtf": RTF_EXT}.get(fmt, self.default_ext)
        path = os.path.join(self._nb_path(nb), title + ext)
        if os.path.exists(path):
            raise StorageError("exists", title)
        write_note_file(path, text)
        return title

    def add_rtf_file(self, nb, title, src):
        """Copy an RTF file into a notebook as it is (its formatting stays in the file until
        the note is saved from the editor). Raises RtfError if it is not RTF."""
        title = clean_name(title)
        if not self.notebook_exists(nb):
            raise StorageError("no_notebook", nb)
        if self._find_note(nb, title) is not None:
            raise StorageError("exists", title)
        with open(src, "rb") as f:
            data = f.read()
        rtf_to_text(data)                    # raises RtfError for anything that is not RTF
        _write_bytes(os.path.join(self._nb_path(nb), title + RTF_EXT), data)
        return title

    def read_note(self, nb, title):
        path = self._find_note(nb, title)
        if path is None:
            raise StorageError("missing", title)
        return read_note_file(path)

    def write_note(self, nb, title, text):
        if not self.notebook_exists(nb):
            raise StorageError("no_notebook", nb)
        path = self._note_path(nb, title)
        self.cache.forget(path)
        write_note_file(path, text)

    def append_to_note(self, nb, title, text):
        """Add text on a new line at the end of a note. Creates the note if needed."""
        if self.note_exists(nb, title):
            old = self.read_note(nb, title)
        else:
            old = ""
        if old and not old.endswith("\n"):
            old += "\n"
        self.write_note(nb, title, old + text + "\n")

    def neighbour_note(self, nb, title, step, sort="name"):
        """Title of the note before (step=-1) or after (step=+1) this one in the notebook,
        or None at the ends. With date-named daily notes this is yesterday / tomorrow."""
        titles = [n.title for n in self.list_notes(nb, sort)]
        try:
            i = titles.index(title) + step
        except ValueError:
            return None
        return titles[i] if 0 <= i < len(titles) else None

    # ---------- rename / move ----------
    def rename_notebook(self, old, new):
        new = clean_name(new)
        oldp, newp = self._nb_path(old), self._nb_path(new)
        if os.path.normcase(oldp) != os.path.normcase(newp) and os.path.exists(newp):
            raise StorageError("exists", new)
        os.rename(oldp, newp)
        self._rename_positions(old, new)
        return new

    def note_file(self, nb, title):
        """Full path of a note's file (for opening it in another program)."""
        return self._existing(nb, title)

    def notebook_folder(self, nb):
        path = self._nb_path(nb)
        if not os.path.isdir(path):
            raise StorageError("missing", nb)
        return path

    def _existing(self, nb, title):
        path = self._find_note(nb, title)
        if path is None:
            raise StorageError("missing", title)
        return path

    def rename_note(self, nb, old, new):
        """Rename a note. The file keeps its kind (.txt stays .txt, .rtf stays .rtf)."""
        new = clean_name(new)
        oldp = self._existing(nb, old)
        new_stem, typed_ext = _strip_ext(new)
        ext = os.path.splitext(oldp)[1]
        if typed_ext and typed_ext == ext.lower() and new_stem:
            new = clean_name(new_stem)       # "Plan.rtf" typed for an RTF note means "Plan"
        newp = os.path.join(self._nb_path(nb), new + ext)
        other = self._find_note(nb, new)
        if other is not None and os.path.normcase(other) != os.path.normcase(oldp):
            raise StorageError("exists", new)
        if os.path.normcase(oldp) != os.path.normcase(newp) and os.path.exists(newp):
            raise StorageError("exists", new)
        os.rename(oldp, newp)
        self._rename_positions(nb + "/" + old, nb + "/" + new, exact=True)
        return new

    def move_note(self, nb, title, new_nb):
        if not self.notebook_exists(new_nb):
            raise StorageError("no_notebook", new_nb)
        src = self._existing(nb, title)
        ext = os.path.splitext(src)[1]
        base = clean_name(_strip_ext(title)[0] if _strip_ext(title)[1] == ext.lower() else title)
        final = unique_name(base, lambda t: self._find_note(new_nb, t) is not None
                            or os.path.exists(os.path.join(self._nb_path(new_nb), t + ext)))
        shutil.move(src, os.path.join(self._nb_path(new_nb), final + ext))
        self._rename_positions(nb + "/" + title, new_nb + "/" + final, exact=True)
        return final

    # ---------- remembered cursor positions and bookmarks ----------
    def _pos_path(self):
        return os.path.join(self.root, ".positions.json")

    def _bm_path(self):
        return os.path.join(self.root, ".bookmarks.json")

    @staticmethod
    def _load_json(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    @staticmethod
    def _save_json(path, data):
        try:
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, path)
        except OSError:
            pass

    def _load_positions(self):
        return self._load_json(self._pos_path())

    def _save_positions(self, data):
        self._save_json(self._pos_path(), data)

    def get_bookmarks(self, nb, title):
        """Sorted list of bookmarked line numbers (1-based)."""
        value = self._load_json(self._bm_path()).get(nb + "/" + title, [])
        if not isinstance(value, list):
            return []
        return sorted({v for v in value if isinstance(v, int) and v >= 1})

    def toggle_bookmark(self, nb, title, line):
        """Add or remove a bookmark. Returns True if it was added."""
        data = self._load_json(self._bm_path())
        key = nb + "/" + title
        lines = set(self.get_bookmarks(nb, title))
        if line in lines:
            lines.discard(line)
            added = False
        else:
            lines.add(line)
            added = True
        if lines:
            data[key] = sorted(lines)
        else:
            data.pop(key, None)
        self._save_json(self._bm_path(), data)
        return added

    def get_position(self, nb, title):
        value = self._load_positions().get(nb + "/" + title)
        return value if isinstance(value, int) and value >= 0 else None

    def set_position(self, nb, title, index):
        data = self._load_positions()
        data[nb + "/" + title] = int(index)
        self._save_positions(data)

    def _rename_positions(self, old_prefix, new_prefix, exact=False):
        for path in (self._pos_path(), self._bm_path()):
            data = self._load_json(path)
            changed = False
            for key in list(data):
                if (key == old_prefix) if exact else key.startswith(old_prefix + "/"):
                    data[new_prefix + key[len(old_prefix):]] = data.pop(key)
                    changed = True
            if changed:
                self._save_json(path, data)

    # ---------- stats ----------
    def note_size(self, nb, title):
        """Size of the note file in bytes (cheap: the file is not read)."""
        path = self._find_note(nb, title)
        try:
            return os.path.getsize(path or "")
        except OSError:
            raise StorageError("missing", title)

    def note_stats(self, nb, title):
        """Dates and size. Words and lines are counted only for small notes, because
        reading a huge file every time the selection moves would freeze the window.
        For a large note 'words' and 'lines' are None."""
        path = self._find_note(nb, title)
        try:
            st = os.stat(path or "")
        except OSError:
            raise StorageError("missing", title)
        result = {"created": _created(st), "modified": st.st_mtime, "size": st.st_size,
                  "words": None, "chars": None, "lines": None, "large": st.st_size > LARGE_NOTE_BYTES,
                  "format": "rtf" if is_rtf_path(path) else "txt"}
        if not result["large"]:
            stamp = (st.st_size, st.st_mtime_ns)
            text, counts = self.cache.get(path, stamp)
            if counts is None:
                counts = (len(text.split()), len(text), text.count("\n") + 1 if text else 0)
                self.cache.put_counts(path, stamp, text, counts)
            result.update(words=counts[0], chars=counts[1], lines=counts[2])
        return result

    def notebook_stats(self, nb):
        path = self._nb_path(nb)
        st = os.stat(path)
        return {
            "created": _created(st),
            "modified": st.st_mtime,
            "notes": len(self.list_notes(nb)),
        }

    # ---------- trash ----------
    def _trash_put(self, kind, nb, title, src, ext=""):
        if not os.path.exists(src):
            raise StorageError("missing", title or nb)
        os.makedirs(self.trash_root, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        folder = os.path.join(self.trash_root, stamp)
        os.makedirs(folder)
        meta = {
            "kind": kind,
            "notebook": nb,
            "title": title,
            "ext": ext,
            "deleted": datetime.now().isoformat(timespec="seconds"),
        }
        # meta first: if the move fails, the empty folder is removed again
        with open(os.path.join(folder, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)
        try:
            shutil.move(src, os.path.join(folder, "item"))
        except OSError:
            shutil.rmtree(folder, ignore_errors=True)
            raise

    def delete_note(self, nb, title):
        path = self._existing(nb, title)
        self._trash_put("note", nb, title, path, os.path.splitext(path)[1].lower())

    def delete_notebook(self, nb):
        self._trash_put("notebook", nb, "", self._nb_path(nb))

    def list_trash(self):
        items = []
        if not os.path.isdir(self.trash_root):
            return items
        for entry in os.scandir(self.trash_root):
            if not entry.is_dir():
                continue
            try:
                with open(os.path.join(entry.path, "meta.json"), "r", encoding="utf-8") as f:
                    meta = json.load(f)
                items.append(TrashItem(entry.name, meta["kind"], meta["notebook"],
                                       meta.get("title", ""), meta.get("deleted", "")))
            except (OSError, ValueError, KeyError):
                continue
        items.sort(key=lambda i: i.id, reverse=True)
        return items

    def _trash_folder(self, tid):
        if not tid or os.path.basename(tid) != tid or tid in (".", ".."):
            raise StorageError("missing", tid)
        return os.path.join(self.trash_root, tid)

    def restore_trash(self, tid):
        """Put an item back. Returns (notebook, title). Title is '' for a notebook."""
        folder = self._trash_folder(tid)
        with open(os.path.join(folder, "meta.json"), "r", encoding="utf-8") as f:
            meta = json.load(f)
        item = os.path.join(folder, "item")
        if not os.path.exists(item):
            shutil.rmtree(folder, ignore_errors=True)
            raise StorageError("missing", meta.get("title") or meta.get("notebook", ""))
        if meta["kind"] == "note":
            nb = meta["notebook"]
            ext = meta.get("ext") if meta.get("ext") in NOTE_EXTS else NOTE_EXT
            stem, typed = _strip_ext(meta["title"])
            base = stem if typed == ext else meta["title"]
            os.makedirs(self._nb_path(nb), exist_ok=True)
            title = unique_name(base, lambda t: self._find_note(nb, t) is not None
                                or os.path.exists(os.path.join(self._nb_path(nb), t + ext)))
            shutil.move(item, os.path.join(self._nb_path(nb), title + ext))
            result = (nb, title)
        else:
            name = unique_name(meta["notebook"], lambda n: os.path.exists(self._nb_path(n)))
            shutil.move(item, self._nb_path(name))
            result = (name, "")
        shutil.rmtree(folder, ignore_errors=True)
        return result

    def purge_trash(self, tid):
        shutil.rmtree(self._trash_folder(tid), ignore_errors=True)

    def empty_trash(self):
        for item in self.list_trash():
            self.purge_trash(item.id)

    # ---------- search ----------
    def search(self, query, where="both", limit=500, cancelled=None, case=False, word=False,
               regex=False, notebook=None):
        """Search the titles and/or the text of all notes (or of one notebook).

        where: 'both', 'titles' or 'text'. case, word (whole words, right for Kannada and
        Hindi) and regex as in Find inside a note. Each result gives the first matching
        line and `count`, the number of matches in the note's text.
        `cancelled` may be a function that returns True to stop early (the search runs in
        a background thread and the person may close the window or start a new search).
        Raises search_tools.PatternError for an invalid regular expression."""
        query = (query or "").strip() if not regex else (query or "")
        if not query.strip():
            return []
        pattern = search_tools.build_pattern(query, case, word, regex)
        results = []
        notebooks = self.list_notebooks()
        if notebook:
            notebooks = [nb for nb in notebooks if nb.casefold() == notebook.casefold()]
        for nb in notebooks:
            try:
                notes = self.list_notes(nb)
            except (OSError, StorageError):
                continue
            for info in notes:
                if len(results) >= limit or (cancelled and cancelled()):
                    return results
                title_hit = where in ("both", "titles") and pattern.search(info.title)
                count = 0
                line_no = 0
                snippet = ""
                if where in ("both", "text"):
                    text = ""
                    try:
                        path = self._find_note(nb, info.title)
                        if path is not None and os.path.getsize(path) <= SEARCH_READ_LIMIT:
                            text = self.cache.get(path)[0]
                    except (OSError, StorageError):
                        text = ""
                    first = None
                    for m in pattern.finditer(text):
                        if m.end() > m.start():
                            if first is None:
                                first = m
                            count += 1
                    if first is not None:
                        line_no = text.count("\n", 0, first.start()) + 1
                        snippet = search_tools.snippet_at(text, first.start())
                if title_hit or count:
                    results.append(SearchResult(nb, info.title, line_no, snippet, bool(count), count))
        return results

    # ---------- export / import ----------
    def export_archive(self, dest, notebooks=None):
        """Write a backup file (.nbl is a normal zip). Returns (notebooks, notes)."""
        names = notebooks if notebooks is not None else self.list_notebooks()
        nb_count = note_count = 0
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
            for nb in names:
                z.writestr(nb + "/", "")
                nb_count += 1
                for info in self.list_notes(nb):
                    path = self._find_note(nb, info.title)
                    if path is None:
                        continue
                    z.write(path, "%s/%s" % (nb, os.path.basename(path)))
                    note_count += 1
        return nb_count, note_count

    def export_note_text(self, nb, title, dest):
        text = self.read_note(nb, title)
        _write_text(dest, text)

    def import_archive(self, path, on_conflict="skip"):
        """Read a backup file. on_conflict: 'skip', 'replace' (old one goes to trash) or 'both'.

        Also reads backups made by the old NVDA add-on.
        Returns a dict with counts.
        """
        result = {"notebooks": 0, "notes": 0, "skipped": 0, "ignored": 0}
        try:
            z = zipfile.ZipFile(path, "r")
        except (zipfile.BadZipFile, OSError):
            raise StorageError("bad_archive")
        with z:
            if z.testzip() is not None:
                raise StorageError("bad_archive")
            for info in z.infolist():
                raw = info.filename.replace("\\", "/")
                parts = [p for p in raw.split("/") if p]
                if not parts or any(p in (".", "..") for p in parts) or ":" in parts[0]:
                    result["ignored"] += 1
                    continue
                try:
                    nb = clean_name(parts[0])
                except StorageError:
                    result["ignored"] += 1
                    continue
                is_dir = info.is_dir() or raw.endswith("/")
                if is_dir:
                    if len(parts) == 1 and not self.notebook_exists(nb):
                        os.makedirs(self._nb_path(nb))
                        result["notebooks"] += 1
                    continue
                if len(parts) != 2 or info.file_size > MAX_IMPORT_FILE:
                    result["ignored"] += 1
                    continue
                title, ext = _strip_ext(parts[1])
                try:
                    title = clean_name(title)
                except StorageError:
                    result["ignored"] += 1
                    continue
                data = z.read(info)
                keep_rtf = ext == RTF_EXT and looks_like_rtf(data)
                if not self.notebook_exists(nb):
                    os.makedirs(self._nb_path(nb))
                    result["notebooks"] += 1
                if self.note_exists(nb, title):
                    if on_conflict == "skip":
                        result["skipped"] += 1
                        continue
                    if on_conflict == "replace":
                        self.delete_note(nb, title)
                    else:
                        title = unique_name(title, lambda t: self.note_exists(nb, t))
                if keep_rtf:
                    _write_bytes(os.path.join(self._nb_path(nb), title + RTF_EXT), data)
                else:
                    _write_text(os.path.join(self._nb_path(nb), title + NOTE_EXT), _decode(data))
                result["notes"] += 1
        return result
