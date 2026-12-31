# -*- coding: utf-8 -*-
"""All text shown or spoken by the program, in English, Hindi and Kannada.

Each entry is  key: (English, Hindi, Kannada).
{0}, {1} ... are filled in by the program.
An ampersand before a letter (for example &Save) makes that letter the Alt key shortcut.
In Hindi and Kannada the shortcut letter is the same English letter, written
at the end in brackets, for example  "सहेजें (&S)".

To fix a wrong word or add a language, change only this file.
"""

LANGS = [("en", "English"), ("hi", "हिन्दी"), ("kn", "ಕನ್ನಡ")]
_INDEX = {"en": 0, "hi": 1, "kn": 2}
_current = "en"


def set_language(code):
    global _current
    _current = code if code in _INDEX else "en"


def get_language():
    return _current


def has(key):
    return key in STRINGS


def T(key, *args):
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry[_INDEX[_current]] or entry[0]
    if args:
        try:
            return text.format(*args)
        except (IndexError, KeyError, ValueError):
            return text
    return text


STRINGS = {
    # ---------------- general words ----------------
    "ok": ("OK", "ठीक है", "ಸರಿ"),
    "cancel": ("Cancel", "रद्द करें", "ರದ್ದುಮಾಡಿ"),
    "yes": ("Yes", "हाँ", "ಹೌದು"),
    "no": ("No", "नहीं", "ಇಲ್ಲ"),
    "close": ("Close", "बंद करें", "ಮುಚ್ಚಿ"),
    "error": ("Error", "त्रुटि", "ದೋಷ"),
    "save": ("Save", "सहेजें", "ಉಳಿಸಿ"),
    "dont_save": ("Don't save", "सहेजें नहीं", "ಉಳಿಸಬೇಡಿ"),
    "rename": ("Rename", "नाम बदलें", "ಮರುಹೆಸರಿಸಿ"),

    # ---------------- menus ----------------
    "menu_file": ("&File", "फ़ाइल (&F)", "ಫೈಲ್ (&F)"),
    "menu_note": ("&Note", "नोट (&N)", "ಟಿಪ್ಪಣಿ (&N)"),
    "menu_tools": ("&Tools", "उपकरण (&T)", "ಉಪಕರಣಗಳು (&T)"),
    "menu_help_menu": ("&Help", "सहायता (&H)", "ಸಹಾಯ (&H)"),

    "menu_today": ("Open &Today's Note", "आज का नोट खोलें (&T)", "ಇಂದಿನ ಟಿಪ್ಪಣಿ ತೆರೆಯಿರಿ (&T)"),
    "menu_quick": ("&Quick Note", "त्वरित नोट (&Q)", "ತ್ವರಿತ ಟಿಪ್ಪಣಿ (&Q)"),
    "menu_reopen": ("&Reopen Closed Note", "बंद किया नोट फिर खोलें (&R)", "ಮುಚ್ಚಿದ ಟಿಪ್ಪಣಿ ಮತ್ತೆ ತೆರೆಯಿರಿ (&R)"),
    "menu_export_all": ("&Export All Notebooks...", "सभी नोटबुक निर्यात करें (&E)...", "ಎಲ್ಲಾ ನೋಟ್‌ಬುಕ್‌ಗಳನ್ನು ರಫ್ತು ಮಾಡಿ (&E)..."),
    "menu_export_notebook": ("Export Selected Note&book...", "चुनी हुई नोटबुक निर्यात करें (&B)...", "ಆಯ್ದ ನೋಟ್‌ಬುಕ್ ರಫ್ತು ಮಾಡಿ (&B)..."),
    "menu_export_note": ("Export Selected Note &as Text File...", "चुने हुए नोट को टेक्स्ट फ़ाइल में निर्यात करें (&A)...", "ಆಯ್ದ ಟಿಪ್ಪಣಿಯನ್ನು ಪಠ್ಯ ಫೈಲ್ ಆಗಿ ರಫ್ತು ಮಾಡಿ (&A)..."),
    "menu_import": ("&Import Notebooks...", "नोटबुक आयात करें (&I)...", "ನೋಟ್‌ಬುಕ್‌ಗಳನ್ನು ಆಮದು ಮಾಡಿ (&I)..."),
    "menu_open_rtf": ("&Open RTF File as a Note...", "RTF फ़ाइल को नोट के रूप में खोलें (&O)...", "RTF ಕಡತವನ್ನು ಟಿಪ್ಪಣಿಯಾಗಿ ತೆರೆಯಿರಿ (&O)..."),
    "menu_open_folder": ("Open Notes &Folder", "नोट्स फ़ोल्डर खोलें (&F)", "ಟಿಪ್ಪಣಿಗಳ ಫೋಲ್ಡರ್ ತೆರೆಯಿರಿ (&F)"),
    "menu_exit": ("E&xit", "बाहर निकलें (&X)", "ನಿರ್ಗಮಿಸಿ (&X)"),

    "menu_open": ("&Open", "खोलें (&O)", "ತೆರೆಯಿರಿ (&O)"),
    "menu_new_note": ("&New Note", "नया नोट (&N)", "ಹೊಸ ಟಿಪ್ಪಣಿ (&N)"),
    "menu_new_notebook": ("New Note&book", "नई नोटबुक (&B)", "ಹೊಸ ನೋಟ್‌ಬುಕ್ (&B)"),
    "menu_rename": ("&Rename", "नाम बदलें (&R)", "ಮರುಹೆಸರಿಸಿ (&R)"),
    "menu_move": ("&Move to Another Notebook...", "दूसरी नोटबुक में ले जाएँ (&M)...", "ಬೇರೆ ನೋಟ್‌ಬುಕ್‌ಗೆ ಸರಿಸಿ (&M)..."),
    "menu_delete": ("&Delete", "हटाएँ (&D)", "ಅಳಿಸಿ (&D)"),
    "menu_trash": ("Deleted Notes (&Trash)...", "हटाए गए नोट (कचरा) (&T)...", "ಅಳಿಸಿದ ಟಿಪ್ಪಣಿಗಳು (ಕಸದ ಬುಟ್ಟಿ) (&T)..."),
    "menu_move_title": ("Move note", "नोट ले जाएँ", "ಟಿಪ್ಪಣಿ ಸರಿಸಿ"),

    "menu_search": ("&Find Notes...", "नोट खोजें (&F)...", "ಟಿಪ್ಪಣಿಗಳನ್ನು ಹುಡುಕಿ (&F)..."),
    "menu_refresh": ("&Refresh", "ताज़ा करें (&R)", "ಮರುಲೋಡ್ ಮಾಡಿ (&R)"),
    "menu_settings": ("&Settings...", "सेटिंग्स (&S)...", "ಸೆಟ್ಟಿಂಗ್ಸ್ (&S)..."),

    "menu_help": ("&How to Use", "उपयोग कैसे करें (&H)", "ಬಳಸುವುದು ಹೇಗೆ (&H)"),
    "menu_shortcuts": ("&Keyboard Shortcuts", "कीबोर्ड शॉर्टकट (&K)", "ಕೀಬೋರ್ಡ್ ಶಾರ್ಟ್‌ಕಟ್‌ಗಳು (&K)"),
    "menu_about": ("&About", "परिचय (&A)", "ಬಗ್ಗೆ (&A)"),
    "menu_about_title": ("About", "परिचय", "ಬಗ್ಗೆ"),

    # ---------------- main window ----------------
    "tree_label": ("Notebooks and notes:", "नोटबुक और नोट:", "ನೋಟ್‌ಬುಕ್‌ಗಳು ಮತ್ತು ಟಿಪ್ಪಣಿಗಳು:"),
    "details_label": ("Details:", "विवरण:", "ವಿವರಗಳು:"),
    "btn_today": ("Today's Note", "आज का नोट", "ಇಂದಿನ ಟಿಪ್ಪಣಿ"),
    "btn_quick": ("Quick Note", "त्वरित नोट", "ತ್ವರಿತ ಟಿಪ್ಪಣಿ"),
    "btn_exit": ("Exit", "बाहर निकलें", "ನಿರ್ಗಮಿಸಿ"),
    "tree_nb_empty": ("{0}, empty", "{0}, खाली", "{0}, ಖಾಲಿ"),
    "tree_nb_one": ("{0}, 1 note", "{0}, 1 नोट", "{0}, 1 ಟಿಪ್ಪಣಿ"),
    "tree_nb_many": ("{0}, {1} notes", "{0}, {1} नोट", "{0}, {1} ಟಿಪ್ಪಣಿಗಳು"),
    "details_none": (
        "There is nothing selected. Press Control+Shift+N to make a notebook, or Control+T to open today's note.",
        "कुछ भी चुना नहीं गया है। नई नोटबुक के लिए Control+Shift+N दबाएँ, या आज का नोट खोलने के लिए Control+T दबाएँ।",
        "ಯಾವುದೂ ಆಯ್ಕೆಯಾಗಿಲ್ಲ. ನೋಟ್‌ಬುಕ್ ಮಾಡಲು Control+Shift+N ಒತ್ತಿ, ಅಥವಾ ಇಂದಿನ ಟಿಪ್ಪಣಿ ತೆರೆಯಲು Control+T ಒತ್ತಿ."),
    "details_notebook": (
        "Notebook: {0}\nNotes inside: {1}\nCreated: {2}\nLast changed: {3}",
        "नोटबुक: {0}\nअंदर के नोट: {1}\nबनाई गई: {2}\nआखिरी बदलाव: {3}",
        "ನೋಟ್‌ಬುಕ್: {0}\nಒಳಗಿನ ಟಿಪ್ಪಣಿಗಳು: {1}\nರಚಿಸಿದ್ದು: {2}\nಕೊನೆಯ ಬದಲಾವಣೆ: {3}"),
    "details_note": (
        "Note: {0}\nNotebook: {1}\nCreated: {2}\nLast changed: {3}\nWords: {4}\nLines: {5}",
        "नोट: {0}\nनोटबुक: {1}\nबनाया गया: {2}\nआखिरी बदलाव: {3}\nशब्द: {4}\nपंक्तियाँ: {5}",
        "ಟಿಪ್ಪಣಿ: {0}\nನೋಟ್‌ಬುಕ್: {1}\nರಚಿಸಿದ್ದು: {2}\nಕೊನೆಯ ಬದಲಾವಣೆ: {3}\nಪದಗಳು: {4}\nಸಾಲುಗಳು: {5}"),

    # ---------------- create / rename / delete ----------------
    "new_notebook": ("New notebook", "नई नोटबुक", "ಹೊಸ ನೋಟ್‌ಬುಕ್"),
    "new_note": ("New note", "नया नोट", "ಹೊಸ ಟಿಪ್ಪಣಿ"),
    "ask_notebook_name": ("Type a name for the notebook:", "नोटबुक का नाम लिखें:", "ನೋಟ್‌ಬುಕ್‌ಗೆ ಹೆಸರು ಟೈಪ್ ಮಾಡಿ:"),
    "ask_note_title": ("Type a title for the note:", "नोट का शीर्षक लिखें:", "ಟಿಪ್ಪಣಿಗೆ ಶೀರ್ಷಿಕೆ ಟೈಪ್ ಮಾಡಿ:"),
    "ask_new_name": ("Type the new name:", "नया नाम लिखें:", "ಹೊಸ ಹೆಸರು ಟೈಪ್ ಮಾಡಿ:"),
    "ask_no_notebooks": (
        "There are no notebooks yet. Make a notebook now?",
        "अभी कोई नोटबुक नहीं है। क्या अभी एक नोटबुक बनाएँ?",
        "ಇನ್ನೂ ಯಾವುದೇ ನೋಟ್‌ಬುಕ್ ಇಲ್ಲ. ಈಗ ಒಂದು ನೋಟ್‌ಬುಕ್ ಮಾಡಬೇಕೇ?"),
    "msg_notebook_created": ("Notebook {0} made.", "नोटबुक {0} बन गई।", "ನೋಟ್‌ಬುಕ್ {0} ಮಾಡಲಾಗಿದೆ."),
    "msg_renamed": ("Renamed to {0}.", "नाम बदलकर {0} किया गया।", "{0} ಎಂದು ಮರುಹೆಸರಿಸಲಾಗಿದೆ."),
    "delete_notebook_title": ("Delete notebook", "नोटबुक हटाएँ", "ನೋಟ್‌ಬುಕ್ ಅಳಿಸಿ"),
    "delete_note_title": ("Delete note", "नोट हटाएँ", "ಟಿಪ್ಪಣಿ ಅಳಿಸಿ"),
    "ask_delete_notebook": (
        "Delete the notebook {0} and all notes inside it? You can get it back from the Trash.",
        "नोटबुक {0} और उसके सभी नोट हटाएँ? आप इसे कचरे से वापस ला सकते हैं।",
        "ನೋಟ್‌ಬುಕ್ {0} ಮತ್ತು ಅದರೊಳಗಿನ ಎಲ್ಲಾ ಟಿಪ್ಪಣಿಗಳನ್ನು ಅಳಿಸಬೇಕೇ? ಕಸದ ಬುಟ್ಟಿಯಿಂದ ಮರಳಿ ಪಡೆಯಬಹುದು."),
    "ask_delete_note": (
        "Delete the note {0}? You can get it back from the Trash.",
        "नोट {0} हटाएँ? आप इसे कचरे से वापस ला सकते हैं।",
        "ಟಿಪ್ಪಣಿ {0} ಅಳಿಸಬೇಕೇ? ಕಸದ ಬುಟ್ಟಿಯಿಂದ ಮರಳಿ ಪಡೆಯಬಹುದು."),
    "msg_deleted": ("{0} moved to the Trash.", "{0} कचरे में भेजा गया।", "{0} ಅನ್ನು ಕಸದ ಬುಟ್ಟಿಗೆ ಸರಿಸಲಾಗಿದೆ."),
    "ask_move_to": ("Move the note {0} to which notebook?", "नोट {0} को किस नोटबुक में ले जाएँ?", "ಟಿಪ್ಪಣಿ {0} ಅನ್ನು ಯಾವ ನೋಟ್‌ಬುಕ್‌ಗೆ ಸರಿಸಬೇಕು?"),
    "msg_moved": ("{0} moved to {1}.", "{0} को {1} में ले जाया गया।", "{0} ಅನ್ನು {1} ಗೆ ಸರಿಸಲಾಗಿದೆ."),
    "msg_no_other_notebook": (
        "There is no other notebook. Make one first.",
        "कोई दूसरी नोटबुक नहीं है। पहले एक बनाएँ।",
        "ಬೇರೆ ನೋಟ್‌ಬುಕ್ ಇಲ್ಲ. ಮೊದಲು ಒಂದನ್ನು ಮಾಡಿ."),
    "msg_select_note": ("Please select a note first.", "कृपया पहले एक नोट चुनें।", "ದಯವಿಟ್ಟು ಮೊದಲು ಒಂದು ಟಿಪ್ಪಣಿ ಆಯ್ಕೆ ಮಾಡಿ."),
    "msg_select_notebook": ("Please select a notebook first.", "कृपया पहले एक नोटबुक चुनें।", "ದಯವಿಟ್ಟು ಮೊದಲು ಒಂದು ನೋಟ್‌ಬುಕ್ ಆಯ್ಕೆ ಮಾಡಿ."),
    "msg_nothing_selected": ("Nothing is selected.", "कुछ भी चुना नहीं गया है।", "ಏನೂ ಆಯ್ಕೆಯಾಗಿಲ್ಲ."),
    "msg_refreshed": ("List refreshed.", "सूची ताज़ा की गई।", "ಪಟ್ಟಿಯನ್ನು ಮರುಲೋಡ್ ಮಾಡಲಾಗಿದೆ."),
    "msg_welcome": (
        "Welcome to Notebook Library. There are no notebooks yet. Press Control+T to open today's note, or Control+Shift+N to make a notebook. Press F1 for help.",
        "नोटबुक लाइब्रेरी में आपका स्वागत है। अभी कोई नोटबुक नहीं है। आज का नोट खोलने के लिए Control+T दबाएँ, या नई नोटबुक के लिए Control+Shift+N दबाएँ। मदद के लिए F1 दबाएँ।",
        "ನೋಟ್‌ಬುಕ್ ಲೈಬ್ರರಿಗೆ ಸ್ವಾಗತ. ಇನ್ನೂ ಯಾವುದೇ ನೋಟ್‌ಬುಕ್ ಇಲ್ಲ. ಇಂದಿನ ಟಿಪ್ಪಣಿ ತೆರೆಯಲು Control+T ಒತ್ತಿ, ಅಥವಾ ನೋಟ್‌ಬುಕ್ ಮಾಡಲು Control+Shift+N ಒತ್ತಿ. ಸಹಾಯಕ್ಕೆ F1 ಒತ್ತಿ."),
    "msg_already_running": (
        "Notebook Library is already open.",
        "नोटबुक लाइब्रेरी पहले से खुली है।",
        "ನೋಟ್‌ಬುಕ್ ಲೈಬ್ರರಿ ಈಗಾಗಲೇ ತೆರೆದಿದೆ."),
    "msg_unexpected_error": (
        "Something went wrong. Your notes are safe. The details were saved in the error log file.",
        "कुछ गड़बड़ हो गई। आपके नोट सुरक्षित हैं। विवरण त्रुटि लॉग फ़ाइल में सहेजा गया है।",
        "ಏನೋ ತಪ್ಪಾಗಿದೆ. ನಿಮ್ಮ ಟಿಪ್ಪಣಿಗಳು ಸುರಕ್ಷಿತವಾಗಿವೆ. ವಿವರಗಳನ್ನು ದೋಷ ಲಾಗ್ ಫೈಲ್‌ನಲ್ಲಿ ಉಳಿಸಲಾಗಿದೆ."),
    "msg_finish_first": (
        "Please close the open window first.",
        "कृपया पहले खुली हुई विंडो बंद करें।",
        "ದಯವಿಟ್ಟು ಮೊದಲು ತೆರೆದಿರುವ ವಿಂಡೋವನ್ನು ಮುಚ್ಚಿ."),
    "msg_hotkey_failed": (
        "The shortcut Control+Alt+N is used by another program, so it will not work from other programs.",
        "शॉर्टकट Control+Alt+N किसी दूसरे प्रोग्राम में उपयोग हो रहा है, इसलिए वह दूसरे प्रोग्रामों से काम नहीं करेगा।",
        "Control+Alt+N ಶಾರ್ಟ್‌ಕಟ್ ಬೇರೆ ಪ್ರೋಗ್ರಾಂನಲ್ಲಿ ಬಳಕೆಯಾಗುತ್ತಿದೆ, ಆದ್ದರಿಂದ ಬೇರೆ ಪ್ರೋಗ್ರಾಂಗಳಿಂದ ಅದು ಕೆಲಸ ಮಾಡುವುದಿಲ್ಲ."),

    # ---------------- quick note ----------------
    "quick_title": ("Quick note", "त्वरित नोट", "ತ್ವರಿತ ಟಿಪ್ಪಣಿ"),
    "ask_quick": (
        "Type one line and press Enter. It is added to today's note:",
        "एक पंक्ति लिखें और Enter दबाएँ। यह आज के नोट में जुड़ जाएगी:",
        "ಒಂದು ಸಾಲು ಟೈಪ್ ಮಾಡಿ Enter ಒತ್ತಿ. ಅದು ಇಂದಿನ ಟಿಪ್ಪಣಿಗೆ ಸೇರುತ್ತದೆ:"),
    "msg_quick_added": ("Added to today's note.", "आज के नोट में जोड़ दिया गया।", "ಇಂದಿನ ಟಿಪ್ಪಣಿಗೆ ಸೇರಿಸಲಾಗಿದೆ."),

    # ---------------- editor ----------------
    "editor_title": ("Note: {0}", "नोट: {0}", "ಟಿಪ್ಪಣಿ: {0}"),
    "editor_title_modified": ("Note: {0} (not saved)", "नोट: {0} (सहेजा नहीं गया)", "ಟಿಪ್ಪಣಿ: {0} (ಉಳಿಸಿಲ್ಲ)"),
    "editor_label": ("Note &text:", "नोट का पाठ (&T):", "ಟಿಪ್ಪಣಿಯ ಪಠ್ಯ (&T):"),
    "btn_save": ("&Save", "सहेजें (&S)", "ಉಳಿಸಿ (&S)"),
    "btn_done": ("&Done (save and close)", "हो गया (सहेजें और बंद करें) (&D)", "ಮುಗಿಯಿತು (ಉಳಿಸಿ ಮುಚ್ಚಿ) (&D)"),
    "btn_close": ("&Close", "बंद करें (&C)", "ಮುಚ್ಚಿ (&C)"),
    "save_changes_title": ("Save changes", "बदलाव सहेजें", "ಬದಲಾವಣೆಗಳನ್ನು ಉಳಿಸಿ"),
    "ask_save_changes": (
        "This note has changes that are not saved. Save them?",
        "इस नोट में ऐसे बदलाव हैं जो सहेजे नहीं गए हैं। क्या उन्हें सहेजें?",
        "ಈ ಟಿಪ್ಪಣಿಯಲ್ಲಿ ಉಳಿಸದ ಬದಲಾವಣೆಗಳಿವೆ. ಅವುಗಳನ್ನು ಉಳಿಸಬೇಕೇ?"),
    "msg_saved": ("Saved.", "सहेजा गया।", "ಉಳಿಸಲಾಗಿದೆ."),
    "msg_inserted": ("Added {0}", "{0} जोड़ा गया", "{0} ಸೇರಿಸಲಾಗಿದೆ"),
    "msg_position": (
        "Line {0} of {1}. Column {2}. {3} percent through the note. {4} words, {5} characters.",
        "पंक्ति {0}, कुल {1} में से। कॉलम {2}। नोट का {3} प्रतिशत पूरा। {4} शब्द, {5} अक्षर।",
        "ಸಾಲು {0}, ಒಟ್ಟು {1} ರಲ್ಲಿ. ಕಾಲಮ್ {2}. ಟಿಪ್ಪಣಿಯ {3} ಶೇಕಡಾ ಮುಗಿದಿದೆ. {4} ಪದಗಳು, {5} ಅಕ್ಷರಗಳು."),
    "goto_title": ("Go to line", "पंक्ति पर जाएँ", "ಸಾಲಿಗೆ ಹೋಗಿ"),
    "goto_prompt": (
        "Type a line number from 1 to {0}:",
        "1 से {0} के बीच पंक्ति संख्या लिखें:",
        "1 ರಿಂದ {0} ರ ನಡುವೆ ಸಾಲು ಸಂಖ್ಯೆ ಟೈಪ್ ಮಾಡಿ:"),
    "msg_bad_number": ("That is not a number.", "यह संख्या नहीं है।", "ಇದು ಸಂಖ್ಯೆ ಅಲ್ಲ."),
    "msg_at_line": ("Line {0}: {1}", "पंक्ति {0}: {1}", "ಸಾಲು {0}: {1}"),
    "msg_blank_line": ("blank line", "खाली पंक्ति", "ಖಾಲಿ ಸಾಲು"),
    "msg_line_copied": ("Copied: {0}", "कॉपी किया: {0}", "ನಕಲಿಸಲಾಗಿದೆ: {0}"),
    "msg_all_copied": ("Whole note copied.", "पूरा नोट कॉपी किया गया।", "ಇಡೀ ಟಿಪ್ಪಣಿಯನ್ನು ನಕಲಿಸಲಾಗಿದೆ."),
    "find_title": ("Find in note", "नोट में खोजें", "ಟಿಪ್ಪಣಿಯಲ್ಲಿ ಹುಡುಕಿ"),
    "find_prompt": ("Type the word to find:", "खोजने के लिए शब्द लिखें:", "ಹುಡುಕಲು ಪದ ಟೈಪ್ ಮಾಡಿ:"),
    "msg_not_found": ("{0} was not found.", "{0} नहीं मिला।", "{0} ಸಿಗಲಿಲ್ಲ."),
    "msg_found": ("Line {0}: {1}", "पंक्ति {0}: {1}", "ಸಾಲು {0}: {1}"),
    "msg_wrapped": ("Search went back to the start.", "खोज फिर से शुरू से हुई।", "ಹುಡುಕಾಟ ಮತ್ತೆ ಆರಂಭದಿಂದ ಶುರುವಾಯಿತು."),

    # ---------------- search window ----------------
    "search_title": ("Find notes", "नोट खोजें", "ಟಿಪ್ಪಣಿಗಳನ್ನು ಹುಡುಕಿ"),
    "search_for": ("&Search for:", "इसे खोजें (&S):", "ಇದನ್ನು ಹುಡುಕಿ (&S):"),
    "search_in": ("Search &in:", "यहाँ खोजें (&I):", "ಇಲ್ಲಿ ಹುಡುಕಿ (&I):"),
    "search_both": ("Titles and text", "शीर्षक और पाठ", "ಶೀರ್ಷಿಕೆ ಮತ್ತು ಪಠ್ಯ"),
    "search_titles": ("Titles only", "केवल शीर्षक", "ಶೀರ್ಷಿಕೆ ಮಾತ್ರ"),
    "search_text": ("Text only", "केवल पाठ", "ಪಠ್ಯ ಮಾತ್ರ"),
    "btn_search": ("S&tart search", "खोज शुरू करें (&T)", "ಹುಡುಕಾಟ ಶುರುಮಾಡಿ (&T)"),
    "search_results": ("&Results:", "परिणाम (&R):", "ಫಲಿತಾಂಶಗಳು (&R):"),
    "btn_open": ("&Open", "खोलें (&O)", "ತೆರೆಯಿರಿ (&O)"),
    "msg_type_search": ("Type a word to search for.", "खोजने के लिए कोई शब्द लिखें।", "ಹುಡುಕಲು ಒಂದು ಪದ ಟೈಪ್ ಮಾಡಿ."),
    "msg_results_one": ("1 result found.", "1 परिणाम मिला।", "1 ಫಲಿತಾಂಶ ಸಿಕ್ಕಿದೆ."),
    "msg_results_many": ("{0} results found.", "{0} परिणाम मिले।", "{0} ಫಲಿತಾಂಶಗಳು ಸಿಕ್ಕಿವೆ."),
    "msg_results_none": ("No results found.", "कोई परिणाम नहीं मिला।", "ಯಾವುದೇ ಫಲಿತಾಂಶ ಸಿಗಲಿಲ್ಲ."),
    "search_scope": ("&Notebooks:", "नोटबुक (&N):", "ನೋಟ್‌ಬುಕ್‌ಗಳು (&N):"),
    "search_all_notebooks": ("All notebooks", "सभी नोटबुक", "ಎಲ್ಲಾ ನೋಟ್‌ಬುಕ್‌ಗಳು"),
    "search_one_notebook": ("Only {0}", "केवल {0}", "{0} ಮಾತ್ರ"),
    "search_case": ("Match c&ase", "अक्षर का रूप मिलाएँ (&A)", "ಅಕ್ಷರ ರೂಪ ಹೊಂದಿಸಿ (&A)"),
    "search_word": ("&Whole word only", "केवल पूरा शब्द (&W)", "ಪೂರ್ಣ ಪದ ಮಾತ್ರ (&W)"),
    "search_regex": ("Regular &expression", "रेगुलर एक्सप्रेशन (&E)", "ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್ (&E)"),
    "search_one_match": ("1 match", "1 बार", "1 ಬಾರಿ"),
    "search_matches": ("{0} matches", "{0} बार", "{0} ಬಾರಿ"),
    "msg_results_total": ("{0} matches in all.", "कुल {0} बार मिला।", "ಒಟ್ಟು {0} ಬಾರಿ ಸಿಕ್ಕಿದೆ."),
    "msg_close_note_first": (
        "This note, or a note in this notebook, is open in a window. Close it first.",
        "यह नोट, या इस नोटबुक का कोई नोट, एक विंडो में खुला है। पहले उसे बंद करें।",
        "ಈ ಟಿಪ್ಪಣಿ ಅಥವಾ ಈ ನೋಟ್‌ಬುಕ್‌ನ ಒಂದು ಟಿಪ್ಪಣಿ ವಿಂಡೋದಲ್ಲಿ ತೆರೆದಿದೆ. ಮೊದಲು ಅದನ್ನು ಮುಚ್ಚಿ."),
    "msg_close_notes_first": (
        "Close all open notes first.",
        "पहले सभी खुले नोट बंद करें।",
        "ಮೊದಲು ತೆರೆದಿರುವ ಎಲ್ಲಾ ಟಿಪ್ಪಣಿಗಳನ್ನು ಮುಚ್ಚಿ."),
    "msg_note_busy": (
        "Today's note is still loading. Try again in a moment.",
        "आज का नोट अभी खुल रहा है। थोड़ी देर बाद फिर से कोशिश करें।",
        "ಇಂದಿನ ಟಿಪ್ಪಣಿ ಇನ್ನೂ ತೆರೆಯುತ್ತಿದೆ. ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ."),
    "msg_quick_added_open": (
        "Added to today's note, which is open.",
        "आज के नोट में जोड़ दिया गया, जो खुला है।",
        "ತೆರೆದಿರುವ ಇಂದಿನ ಟಿಪ್ಪಣಿಗೆ ಸೇರಿಸಲಾಗಿದೆ."),

    # ---------------- trash ----------------
    "trash_title": ("Deleted notes (Trash)", "हटाए गए नोट (कचरा)", "ಅಳಿಸಿದ ಟಿಪ್ಪಣಿಗಳು (ಕಸದ ಬುಟ್ಟಿ)"),
    "trash_label": ("Deleted &items:", "हटाई गई चीज़ें (&I):", "ಅಳಿಸಿದ ಐಟಂಗಳು (&I):"),
    "trash_note": (
        "Note {0}, from notebook {1}, deleted {2}",
        "नोट {0}, नोटबुक {1} से, हटाया गया {2}",
        "ಟಿಪ್ಪಣಿ {0}, ನೋಟ್‌ಬುಕ್ {1} ನಿಂದ, ಅಳಿಸಿದ್ದು {2}"),
    "trash_notebook": (
        "Notebook {0}, deleted {1}",
        "नोटबुक {0}, हटाई गई {1}",
        "ನೋಟ್‌ಬುಕ್ {0}, ಅಳಿಸಿದ್ದು {1}"),
    "btn_restore": ("&Restore", "वापस लाएँ (&R)", "ಮರುಸ್ಥಾಪಿಸಿ (&R)"),
    "btn_delete_forever": ("&Delete Forever", "हमेशा के लिए हटाएँ (&D)", "ಶಾಶ್ವತವಾಗಿ ಅಳಿಸಿ (&D)"),
    "btn_empty_trash": ("&Empty Trash", "कचरा खाली करें (&E)", "ಕಸದ ಬುಟ್ಟಿ ಖಾಲಿ ಮಾಡಿ (&E)"),
    "ask_delete_forever": (
        "Delete this item for ever? You cannot get it back.",
        "क्या इसे हमेशा के लिए हटाएँ? इसे वापस नहीं लाया जा सकेगा।",
        "ಇದನ್ನು ಶಾಶ್ವತವಾಗಿ ಅಳಿಸಬೇಕೇ? ಇದನ್ನು ಮರಳಿ ಪಡೆಯಲು ಸಾಧ್ಯವಿಲ್ಲ."),
    "ask_empty_trash": (
        "Delete everything in the Trash for ever? You cannot get it back.",
        "क्या कचरे की सारी चीज़ें हमेशा के लिए हटाएँ? उन्हें वापस नहीं लाया जा सकेगा।",
        "ಕಸದ ಬುಟ್ಟಿಯಲ್ಲಿರುವ ಎಲ್ಲವನ್ನೂ ಶಾಶ್ವತವಾಗಿ ಅಳಿಸಬೇಕೇ? ಅವುಗಳನ್ನು ಮರಳಿ ಪಡೆಯಲು ಸಾಧ್ಯವಿಲ್ಲ."),
    "msg_trash_empty": ("The Trash is empty.", "कचरा खाली है।", "ಕಸದ ಬುಟ್ಟಿ ಖಾಲಿಯಾಗಿದೆ."),
    "msg_restored": ("{0} restored.", "{0} वापस लाया गया।", "{0} ಮರುಸ್ಥಾಪಿಸಲಾಗಿದೆ."),

    # ---------------- import and export ----------------
    "export_title": ("Export notebooks", "नोटबुक निर्यात करें", "ನೋಟ್‌ಬುಕ್‌ಗಳನ್ನು ರಫ್ತು ಮಾಡಿ"),
    "export_note_title": ("Export note as text file", "नोट को टेक्स्ट फ़ाइल में निर्यात करें", "ಟಿಪ್ಪಣಿಯನ್ನು ಪಠ್ಯ ಫೈಲ್ ಆಗಿ ರಫ್ತು ಮಾಡಿ"),
    "import_title": ("Import notebooks", "नोटबुक आयात करें", "ನೋಟ್‌ಬುಕ್‌ಗಳನ್ನು ಆಮದು ಮಾಡಿ"),
    "backup_wildcard": (
        "Notebook Library backup (*.nbl)|*.nbl",
        "नोटबुक लाइब्रेरी बैकअप (*.nbl)|*.nbl",
        "ನೋಟ್‌ಬುಕ್ ಲೈಬ್ರರಿ ಬ್ಯಾಕಪ್ (*.nbl)|*.nbl"),
    "backup_wildcard_open": (
        "Notebook Library backup (*.nbl;*.nkb;*.ndn;*.zip)|*.nbl;*.nkb;*.ndn;*.zip",
        "नोटबुक लाइब्रेरी बैकअप (*.nbl;*.nkb;*.ndn;*.zip)|*.nbl;*.nkb;*.ndn;*.zip",
        "ನೋಟ್‌ಬುಕ್ ಲೈಬ್ರರಿ ಬ್ಯಾಕಪ್ (*.nbl;*.nkb;*.ndn;*.zip)|*.nbl;*.nkb;*.ndn;*.zip"),
    "text_wildcard": (
        "Text file (*.txt)|*.txt",
        "टेक्स्ट फ़ाइल (*.txt)|*.txt",
        "ಪಠ್ಯ ಫೈಲ್ (*.txt)|*.txt"),
    "open_rtf_title": ("Open RTF file", "RTF फ़ाइल खोलें", "RTF ಕಡತ ತೆರೆಯಿರಿ"),
    "rtf_wildcard": (
        "RTF document (*.rtf)|*.rtf|All files (*.*)|*.*",
        "RTF दस्तावेज़ (*.rtf)|*.rtf|सभी फ़ाइलें (*.*)|*.*",
        "RTF ದಾಖಲೆ (*.rtf)|*.rtf|ಎಲ್ಲಾ ಕಡತಗಳು (*.*)|*.*"),
    "err_not_rtf": (
        "This file is not an RTF document.",
        "यह फ़ाइल RTF दस्तावेज़ नहीं है।",
        "ಈ ಕಡತ RTF ದಾಖಲೆ ಅಲ್ಲ."),
    "msg_rtf_opened": (
        "RTF file added as the note {0} in {1}.",
        "RTF फ़ाइल {1} में नोट {0} के रूप में जोड़ी गई।",
        "RTF ಕಡತವನ್ನು {1} ನೋಟ್‌ಬುಕ್‌ನಲ್ಲಿ {0} ಟಿಪ್ಪಣಿಯಾಗಿ ಸೇರಿಸಲಾಗಿದೆ."),
    "ask_rtf_plain": (
        "This RTF note was made by another program. This editor keeps only the text, so "
        "saving removes formatting such as bold, colours and pictures from the file. Save anyway?",
        "यह RTF नोट किसी दूसरे प्रोग्राम से बना है। यह संपादक केवल पाठ रखता है, इसलिए सहेजने पर "
        "फ़ाइल से बोल्ड, रंग और चित्र जैसी फ़ॉर्मैटिंग हट जाएगी। फिर भी सहेजें?",
        "ಈ RTF ಟಿಪ್ಪಣಿಯನ್ನು ಬೇರೆ ಪ್ರೋಗ್ರಾಂ ಮಾಡಿದೆ. ಈ ಸಂಪಾದಕ ಪಠ್ಯವನ್ನು ಮಾತ್ರ ಇಟ್ಟುಕೊಳ್ಳುತ್ತದೆ, ಆದ್ದರಿಂದ "
        "ಉಳಿಸಿದರೆ ಕಡತದಿಂದ ದಪ್ಪ ಅಕ್ಷರ, ಬಣ್ಣ, ಚಿತ್ರಗಳಂತಹ ಫಾರ್ಮ್ಯಾಟಿಂಗ್ ಹೋಗುತ್ತದೆ. ಆದರೂ ಉಳಿಸಬೇಕೆ?"),
    "details_rtf": ("RTF file.", "RTF फ़ाइल।", "RTF ಕಡತ."),
    "set_note_format": (
        "Save &new notes as:",
        "नए नोट इस रूप में सहेजें (&N):",
        "ಹೊಸ ಟಿಪ್ಪಣಿಗಳನ್ನು ಹೀಗೆ ಉಳಿಸಿ (&N):"),
    "format_txt": (
        "Text file (.txt)",
        "टेक्स्ट फ़ाइल (.txt)",
        "ಪಠ್ಯ ಕಡತ (.txt)"),
    "format_rtf": (
        "RTF file (.rtf), opens in WordPad and Word",
        "RTF फ़ाइल (.rtf), WordPad और Word में खुलती है",
        "RTF ಕಡತ (.rtf), WordPad ಮತ್ತು Word ನಲ್ಲಿ ತೆರೆಯುತ್ತದೆ"),
    "msg_exported": (
        "Saved {0} notebooks and {1} notes.",
        "{0} नोटबुक और {1} नोट सहेजे गए।",
        "{0} ನೋಟ್‌ಬುಕ್‌ಗಳು ಮತ್ತು {1} ಟಿಪ್ಪಣಿಗಳನ್ನು ಉಳಿಸಲಾಗಿದೆ."),
    "msg_note_exported": ("Note saved as a text file.", "नोट टेक्स्ट फ़ाइल के रूप में सहेजा गया।", "ಟಿಪ್ಪಣಿಯನ್ನು ಪಠ್ಯ ಫೈಲ್ ಆಗಿ ಉಳಿಸಲಾಗಿದೆ."),
    "ask_import_conflict": (
        "If a note with the same name already exists, what should happen?",
        "अगर उसी नाम का नोट पहले से मौजूद हो, तो क्या करें?",
        "ಅದೇ ಹೆಸರಿನ ಟಿಪ್ಪಣಿ ಈಗಾಗಲೇ ಇದ್ದರೆ ಏನು ಮಾಡಬೇಕು?"),
    "import_skip": ("Skip it and keep my current note", "छोड़ दें और मेरा मौजूदा नोट रखें", "ಬಿಟ್ಟುಬಿಡಿ ಮತ್ತು ನನ್ನ ಈಗಿನ ಟಿಪ್ಪಣಿ ಇಟ್ಟುಕೊಳ್ಳಿ"),
    "import_replace": (
        "Replace it (my current note goes to the Trash)",
        "बदल दें (मेरा मौजूदा नोट कचरे में जाएगा)",
        "ಬದಲಿಸಿ (ನನ್ನ ಈಗಿನ ಟಿಪ್ಪಣಿ ಕಸದ ಬುಟ್ಟಿಗೆ ಹೋಗುತ್ತದೆ)"),
    "import_both": ("Keep both notes", "दोनों नोट रखें", "ಎರಡೂ ಟಿಪ್ಪಣಿಗಳನ್ನು ಇಟ್ಟುಕೊಳ್ಳಿ"),
    "msg_imported": (
        "Import finished. {0} new notebooks, {1} notes added, {2} notes skipped.",
        "आयात पूरा हुआ। {0} नई नोटबुक, {1} नोट जोड़े गए, {2} नोट छोड़े गए।",
        "ಆಮದು ಪೂರ್ಣವಾಯಿತು. {0} ಹೊಸ ನೋಟ್‌ಬುಕ್‌ಗಳು, {1} ಟಿಪ್ಪಣಿಗಳು ಸೇರಿಸಲಾಗಿದೆ, {2} ಟಿಪ್ಪಣಿಗಳನ್ನು ಬಿಡಲಾಗಿದೆ."),

    # ---------------- settings ----------------
    "settings_title": ("Settings", "सेटिंग्स", "ಸೆಟ್ಟಿಂಗ್ಸ್"),
    "tab_general": ("General", "सामान्य", "ಸಾಮಾನ್ಯ"),
    "tab_notes": ("Notes", "नोट", "ಟಿಪ್ಪಣಿಗಳು"),
    "tab_sound": ("Speech and sounds", "आवाज़ और ध्वनियाँ", "ಧ್ವನಿ ಮತ್ತು ಶಬ್ದಗಳು"),
    "set_language": ("&Language:", "भाषा (&L):", "ಭಾಷೆ (&L):"),
    "set_folder": ("Notes &folder:", "नोट्स फ़ोल्डर (&F):", "ಟಿಪ್ಪಣಿಗಳ ಫೋಲ್ಡರ್ (&F):"),
    "btn_browse": ("&Browse...", "ब्राउज़ करें (&B)...", "ಹುಡುಕಿ ಆಯ್ಕೆಮಾಡಿ (&B)..."),
    "choose_folder": ("Choose the folder for your notes", "अपने नोट्स के लिए फ़ोल्डर चुनें", "ನಿಮ್ಮ ಟಿಪ್ಪಣಿಗಳಿಗೆ ಫೋಲ್ಡರ್ ಆಯ್ಕೆಮಾಡಿ"),
    "set_daily_notebook": ("Notebook for &daily notes:", "रोज़ के नोट की नोटबुक (&D):", "ದಿನನಿತ್ಯದ ಟಿಪ್ಪಣಿಗಳ ನೋಟ್‌ಬುಕ್ (&D):"),
    "set_date_format": ("Da&te style:", "तारीख़ का रूप (&T):", "ದಿನಾಂಕದ ಶೈಲಿ (&T):"),
    "set_time24": ("Use &24-hour time", "24 घंटे का समय उपयोग करें (&2)", "24 ಗಂಟೆಯ ಸಮಯ ಬಳಸಿ (&2)"),
    "set_open_today": (
        "&Open today's note when the program starts",
        "प्रोग्राम शुरू होते ही आज का नोट खोलें (&O)",
        "ಪ್ರೋಗ್ರಾಂ ಶುರುವಾದಾಗ ಇಂದಿನ ಟಿಪ್ಪಣಿ ತೆರೆಯಿರಿ (&O)"),
    "set_hotkey": (
        "Use &Ctrl+Alt+N in any program to add a quick note",
        "किसी भी प्रोग्राम में त्वरित नोट जोड़ने के लिए Ctrl+Alt+N उपयोग करें (&C)",
        "ಯಾವುದೇ ಪ್ರೋಗ್ರಾಂನಲ್ಲಿ ತ್ವರಿತ ಟಿಪ್ಪಣಿ ಸೇರಿಸಲು Ctrl+Alt+N ಬಳಸಿ (&C)"),
    "set_sort": ("&Sort notes by:", "नोट इस क्रम में दिखाएँ (&S):", "ಟಿಪ್ಪಣಿಗಳನ್ನು ಈ ಕ್ರಮದಲ್ಲಿ ತೋರಿಸಿ (&S):"),
    "sort_name": ("Name (A to Z)", "नाम (A से Z)", "ಹೆಸರು (A ಯಿಂದ Z)"),
    "sort_newest": ("Newest first", "सबसे नया पहले", "ಹೊಸದು ಮೊದಲು"),
    "set_confirm_delete": ("&Ask before deleting", "हटाने से पहले पूछें (&A)", "ಅಳಿಸುವ ಮುನ್ನ ಕೇಳಿ (&A)"),
    "set_cursor_end": (
        "If no place is remembered, put the cursor at the &end of the note",
        "अगर कोई जगह याद नहीं है, तो कर्सर नोट के अंत में रखें (&E)",
        "ನೆನಪಿನಲ್ಲಿ ಸ್ಥಳ ಇಲ್ಲದಿದ್ದರೆ, ಕರ್ಸರ್ ಅನ್ನು ಟಿಪ್ಪಣಿಯ ಕೊನೆಯಲ್ಲಿ ಇರಿಸಿ (&E)"),
    "set_remember": (
        "&Remember where I stopped in each note",
        "हर नोट में जहाँ रुका था वह जगह याद रखें (&R)",
        "ಪ್ರತಿ ಟಿಪ್ಪಣಿಯಲ್ಲಿ ನಿಲ್ಲಿಸಿದ ಸ್ಥಳವನ್ನು ನೆನಪಿಡಿ (&R)"),
    "set_quick_stamp": (
        "Add the &time before each quick note",
        "हर त्वरित नोट से पहले समय जोड़ें (&T)",
        "ಪ್ರತಿ ತ್ವರಿತ ಟಿಪ್ಪಣಿಯ ಮುಂದೆ ಸಮಯ ಸೇರಿಸಿ (&T)"),
    "set_autosave": ("A&uto-save:", "अपने आप सहेजना (&U):", "ತಾನಾಗಿ ಉಳಿಸುವುದು (&U):"),
    "autosave_off": ("Off", "बंद", "ಆಫ್"),
    "autosave_1": ("Every minute", "हर मिनट", "ಪ್ರತಿ ನಿಮಿಷಕ್ಕೆ"),
    "autosave_n": ("Every {0} minutes", "हर {0} मिनट", "ಪ್ರತಿ {0} ನಿಮಿಷಗಳಿಗೆ"),
    "set_font_size": ("Text si&ze:", "अक्षरों का आकार (&Z):", "ಅಕ್ಷರದ ಗಾತ್ರ (&Z):"),
    "set_speak": (
        "&Speak messages with my screen reader",
        "मेरे स्क्रीन रीडर से संदेश बोलें (&S)",
        "ನನ್ನ ಸ್ಕ್ರೀನ್ ರೀಡರ್ ಮೂಲಕ ಸಂದೇಶಗಳನ್ನು ಹೇಳಿ (&S)"),
    "set_sounds": ("&Play sounds", "ध्वनियाँ बजाएँ (&P)", "ಶಬ್ದಗಳನ್ನು ಪ್ಲೇ ಮಾಡಿ (&P)"),
    "set_sound_list": ("S&ounds to play:", "बजने वाली ध्वनियाँ (&O):", "ಪ್ಲೇ ಆಗುವ ಶಬ್ದಗಳು (&O):"),
    "btn_test_sound": ("&Test selected sound", "चुनी हुई ध्वनि सुनें (&T)", "ಆಯ್ದ ಶಬ್ದ ಕೇಳಿ (&T)"),
    "snd_create": ("Making a notebook or note", "नोटबुक या नोट बनाना", "ನೋಟ್‌ಬುಕ್ ಅಥವಾ ಟಿಪ್ಪಣಿ ಮಾಡುವುದು"),
    "snd_delete": ("Deleting", "हटाना", "ಅಳಿಸುವುದು"),
    "snd_open_note": ("Opening a note", "नोट खोलना", "ಟಿಪ್ಪಣಿ ತೆರೆಯುವುದು"),
    "snd_save": ("Saving a note", "नोट सहेजना", "ಟಿಪ್ಪಣಿ ಉಳಿಸುವುದು"),
    "snd_browse_note": ("Moving over a note", "किसी नोट पर जाना", "ಟಿಪ್ಪಣಿಯ ಮೇಲೆ ಚಲಿಸುವುದು"),
    "snd_browse_notebook": ("Moving over a notebook", "किसी नोटबुक पर जाना", "ನೋಟ್‌ಬುಕ್ ಮೇಲೆ ಚಲಿಸುವುದು"),
    "snd_search_found": ("Search found something", "खोज में कुछ मिला", "ಹುಡುಕಾಟದಲ್ಲಿ ಏನೋ ಸಿಕ್ಕಿತು"),
    "snd_search_none": ("Search found nothing", "खोज में कुछ नहीं मिला", "ಹುಡುಕಾಟದಲ್ಲಿ ಏನೂ ಸಿಗಲಿಲ್ಲ"),

    # ---------------- error messages ----------------
    "err_empty": ("The name cannot be empty.", "नाम खाली नहीं हो सकता।", "ಹೆಸರು ಖಾಲಿ ಇರಬಾರದು."),
    "err_too_long": ("The name is too long.", "नाम बहुत लंबा है।", "ಹೆಸರು ತುಂಬಾ ಉದ್ದವಾಗಿದೆ."),
    "err_invalid_chars": (
        "The name cannot have these characters: {1}. It also cannot start or end with a dot.",
        "नाम में ये चिह्न नहीं हो सकते: {1}। नाम बिंदु से शुरू या खत्म भी नहीं हो सकता।",
        "ಹೆಸರಿನಲ್ಲಿ ಈ ಚಿಹ್ನೆಗಳು ಇರಬಾರದು: {1}. ಹೆಸರು ಚುಕ್ಕೆಯಿಂದ ಶುರುವಾಗಬಾರದು ಅಥವಾ ಮುಗಿಯಬಾರದು."),
    "err_reserved": (
        "Windows does not allow the name {0}. Please use another name.",
        "Windows में नाम {0} की अनुमति नहीं है। कृपया दूसरा नाम रखें।",
        "Windows ನಲ್ಲಿ {0} ಹೆಸರಿಗೆ ಅವಕಾಶವಿಲ್ಲ. ದಯವಿಟ್ಟು ಬೇರೆ ಹೆಸರು ಬಳಸಿ."),
    "err_exists": (
        "{0} already exists. Please use another name.",
        "{0} पहले से मौजूद है। कृपया दूसरा नाम रखें।",
        "{0} ಈಗಾಗಲೇ ಇದೆ. ದಯವಿಟ್ಟು ಬೇರೆ ಹೆಸರು ಬಳಸಿ."),
    "err_missing": (
        "{0} was not found. It may have been moved or deleted. Press F5 to refresh.",
        "{0} नहीं मिला। हो सकता है उसे हटा या ले जाया गया हो। ताज़ा करने के लिए F5 दबाएँ।",
        "{0} ಸಿಗಲಿಲ್ಲ. ಅದನ್ನು ಸರಿಸಿರಬಹುದು ಅಥವಾ ಅಳಿಸಿರಬಹುದು. ಮರುಲೋಡ್ ಮಾಡಲು F5 ಒತ್ತಿ."),
    "err_no_notebook": (
        "The notebook {0} was not found.",
        "नोटबुक {0} नहीं मिली।",
        "ನೋಟ್‌ಬುಕ್ {0} ಸಿಗಲಿಲ್ಲ."),
    "err_bad_archive": (
        "This backup file cannot be read. It may be damaged.",
        "यह बैकअप फ़ाइल पढ़ी नहीं जा सकती। हो सकता है यह खराब हो।",
        "ಈ ಬ್ಯಾಕಪ್ ಫೈಲ್ ಓದಲು ಸಾಧ್ಯವಿಲ್ಲ. ಅದು ಹಾನಿಗೊಂಡಿರಬಹುದು."),
    "err_io": (
        "The computer could not do that. Details: {0}",
        "कंप्यूटर यह नहीं कर सका। विवरण: {0}",
        "ಕಂಪ್ಯೂಟರ್‌ಗೆ ಇದನ್ನು ಮಾಡಲಾಗಲಿಲ್ಲ. ವಿವರ: {0}"),
    "err_folder": (
        "This folder cannot be used. Details: {0}",
        "यह फ़ोल्डर उपयोग नहीं किया जा सकता। विवरण: {0}",
        "ಈ ಫೋಲ್ಡರ್ ಬಳಸಲು ಸಾಧ್ಯವಿಲ್ಲ. ವಿವರ: {0}"),
    "err_generic": ("Something went wrong ({0}).", "कुछ गड़बड़ हो गई ({0})।", "ಏನೋ ತಪ್ಪಾಗಿದೆ ({0})."),

    # ---------------- help ----------------
    "help_title": ("How to use Notebook Library", "नोटबुक लाइब्रेरी का उपयोग कैसे करें", "ನೋಟ್‌ಬುಕ್ ಲೈಬ್ರರಿ ಬಳಸುವುದು ಹೇಗೆ"),
    "shortcuts_title": ("Keyboard shortcuts", "कीबोर्ड शॉर्टकट", "ಕೀಬೋರ್ಡ್ ಶಾರ್ಟ್‌ಕಟ್‌ಗಳು"),
    "about_text": (
        "{0}, version {1}.\n\nA simple notes program made to be used with a screen reader. It works in English, Hindi and Kannada.\n\nYour notes are plain text files, so you can also open them in any other program.",
        "{0}, संस्करण {1}।\n\nस्क्रीन रीडर के साथ उपयोग के लिए बनाया गया एक सरल नोट प्रोग्राम। यह अंग्रेज़ी, हिन्दी और कन्नड़ में काम करता है।\n\nआपके नोट साधारण टेक्स्ट फ़ाइलें हैं, इसलिए आप उन्हें किसी भी दूसरे प्रोग्राम में भी खोल सकते हैं।",
        "{0}, ಆವೃತ್ತಿ {1}.\n\nಸ್ಕ್ರೀನ್ ರೀಡರ್ ಜೊತೆ ಬಳಸಲೆಂದು ಮಾಡಿದ ಸರಳ ಟಿಪ್ಪಣಿ ಪ್ರೋಗ್ರಾಂ. ಇದು ಇಂಗ್ಲಿಷ್, ಹಿಂದಿ ಮತ್ತು ಕನ್ನಡದಲ್ಲಿ ಕೆಲಸ ಮಾಡುತ್ತದೆ.\n\nನಿಮ್ಮ ಟಿಪ್ಪಣಿಗಳು ಸಾಮಾನ್ಯ ಪಠ್ಯ ಫೈಲ್‌ಗಳು, ಆದ್ದರಿಂದ ಅವನ್ನು ಬೇರೆ ಯಾವುದೇ ಪ್ರೋಗ್ರಾಂನಲ್ಲಿಯೂ ತೆರೆಯಬಹುದು."),
    "help_text": (
        "Notebook Library keeps your notes in notebooks. A notebook is like a folder. A note is a page inside a notebook.\n\n"
        "GETTING STARTED\n"
        "1. Press Control+Shift+N to make a notebook.\n"
        "2. Press Control+N to make a note in it. The note opens and you can type.\n"
        "3. Press Control+S to save. Press Control+Enter to save and close.\n\n"
        "EVERY DAY\n"
        "Press Control+T. Today's note opens. If it does not exist yet, it is made for you. It is named with today's date and it is kept in the notebook called Daily Notes.\n"
        "Press Control+Q to add one line to today's note without opening it.\n"
        "Press Control+Alt+N from any other program to add a quick note. The program must be running, and this can be turned off in Settings.\n\n"
        "Notes are text files (.txt). RTF files (.rtf) in a notebook folder are notes too: they open as text, "
        "and saving writes simple RTF with only the text. In Settings, Notes, you can choose to save new notes as RTF. "
        "Control+O copies an RTF file from anywhere into a notebook.\n\n"
        "In the tree, the Applications key, Shift+F10 or a right click opens a menu for the selected note: open it with Notepad, "
        "WordPad (if Windows has it), the default program or another program, show it in its folder, copy its path, rename, move, export or delete it. "
        "Notebooks have a menu too. Control+F searches all notes; the search box remembers earlier searches (Up and Down arrow).\n\n"
        "THE MAIN WINDOW\n"
        "The first thing you reach is the list of notebooks and notes. Use Up and Down to move. Use Right to open a notebook and Left to close it. Press Enter on a note to open it. After the list there is a details box and three buttons. Use the Alt key to reach the menus.\n\n"
        "ONE WINDOW\n"
        "A note opens as a tab beside the list, in the same window, so Alt+Tab shows Notebook Library only once. Press F6 to move between the list and the open note. Press Control+Tab or Control+Shift+Tab to go to the next or previous open note. Press Control+W to close the note (Escape no longer closes it, so it cannot close a note by accident). Control+Shift+T opens the note you closed last. If you prefer every note in a window of its own, choose it in Settings, Notes.\n\n"
        "WRITING A NOTE\n"
        "Press F5 to add the date and time. Press Control+D to add only the date. Press Control+I to hear where you are. Press Control+F to find a word in the note, then F3 for the next one. Press Control+G to go to a line number. If you close a note with unsaved changes, the program asks you first.\n\n"
        "THE NOTE MENU\n"
        "Inside a note there are no buttons to tab through. Press F10, the Applications key or Shift+F10 to open the note menu. It has Save, Save and done and Close, and the groups Edit, Search, Bookmarks, Go to and View. Press Escape to close the menu, and Control+W to close the note. Control+S and Control+Enter still work.\n\n"
        "READING AND SEARCHING A LONG NOTE\n"
        "Large notes open without freezing. The program tells you it is loading, says the progress, and plays a soft sound when the note is ready. You can press Escape to cancel.\n"
        "Control+F opens Find. Type the word and press Enter. The program says, for example, match 3 of 17, and reads the line. Search mode has two choices: Normal text, and Regular expression. Match case and Whole word only work correctly for Kannada and Hindi words too. In the Find what box, press the Applications key or Shift+F10 (or right click): the menu Insert regular expression has building blocks (any digit, start of line, or ...) and ready-made searches (numbers, dates, emails, Kannada words, a repeated word ...). The chosen pattern is put in at the cursor, next to the words you typed, and Search mode becomes Regular expression by itself. The Insert pattern button opens the same menu. F3 finds the next and Shift+F3 the previous; Control+Shift+L lists all matches.\n"
        "Control+H opens Replace. Replace all asks first, and Control+Z undoes it.\n"
        "Control+B puts a bookmark on the current line, F2 and Shift+F2 move between bookmarks, and Control+Shift+B lists them.\n"
        "Control+R switches reading mode. In reading mode nothing can be typed by accident.\n"
        "Control+Page Down opens the next note in the notebook and Control+Page Up the previous one. For daily notes named by date, this is tomorrow and yesterday.\n\n"
        "FINDING NOTES\n"
        "Press Control+F in the main window. Type a word and press Enter. Use Down to listen to the results and Enter to open one. Each result says how many times the word is in that note. You can search all notebooks or only the selected one, and use Match case, Whole word and Regular expression. The note opens with the same search ready, so F3 goes to the next match.\n"
        "Each note opens in its own window, with its own place on the taskbar and in Alt+Tab. The main window stays free, so you can open more notes, and going to another program and back never hides or locks the note.\n\n"
        "DELETED NOTES\n"
        "Deleted notes go to the Trash and are not lost. Press Control+Shift+D to see them and bring them back.\n\n"
        "BACKUP\n"
        "Press Control+E to save all your notebooks in one backup file. Press Control+I to bring them back, also on another computer. Your notes are plain text files in the notes folder, which you can open from the File menu.\n\n"
        "SETTINGS\n"
        "Press Control+comma. You can change the language, the date style, sounds, automatic saving and more.\n\n"
        "Press Shift+F1 for the full list of keyboard shortcuts.",

        "नोटबुक लाइब्रेरी आपके नोट नोटबुक में रखती है। नोटबुक एक फ़ोल्डर जैसी होती है। नोट नोटबुक के अंदर एक पन्ने जैसा होता है।\n\n"
        "शुरुआत कैसे करें\n"
        "1. नई नोटबुक बनाने के लिए Control+Shift+N दबाएँ।\n"
        "2. उसमें नोट बनाने के लिए Control+N दबाएँ। नोट खुल जाएगा और आप लिख सकते हैं।\n"
        "3. सहेजने के लिए Control+S दबाएँ। सहेजकर बंद करने के लिए Control+Enter दबाएँ।\n\n"
        "रोज़ के लिए\n"
        "Control+T दबाएँ। आज का नोट खुल जाएगा। अगर वह अभी नहीं है तो अपने आप बन जाएगा। उसका नाम आज की तारीख़ होता है और वह Daily Notes नाम की नोटबुक में रहता है।\n"
        "आज के नोट को खोले बिना उसमें एक पंक्ति जोड़ने के लिए Control+Q दबाएँ।\n"
        "किसी भी दूसरे प्रोग्राम से त्वरित नोट जोड़ने के लिए Control+Alt+N दबाएँ। इसके लिए यह प्रोग्राम चालू होना चाहिए, और इसे सेटिंग्स में बंद किया जा सकता है।\n\n"
        "नोट टेक्स्ट फ़ाइलें (.txt) होते हैं। नोटबुक फ़ोल्डर में रखी RTF फ़ाइलें (.rtf) भी नोट हैं: वे पाठ के रूप में खुलती हैं, "
        "और सहेजने पर केवल पाठ वाली सादी RTF लिखी जाती है। सेटिंग्स, नोट में नए नोट RTF में सहेजना चुन सकते हैं। "
        "Control+O किसी भी जगह की RTF फ़ाइल को नोटबुक में कॉपी करता है।\n\n"
        "पेड़ में Applications की, Shift+F10 या राइट क्लिक से चुने हुए नोट का मेनू खुलता है: उसे नोटपैड, "
        "वर्डपैड (अगर Windows में हो), डिफ़ॉल्ट प्रोग्राम या किसी दूसरे प्रोग्राम में खोलें, फ़ोल्डर में दिखाएँ, पथ कॉपी करें, नाम बदलें, ले जाएँ, निर्यात करें या हटाएँ। "
        "नोटबुक का भी मेनू है। Control+F सभी नोट में खोजता है; खोज बॉक्स पिछली खोजें याद रखता है (ऊपर और नीचे तीर)।\n\n"
        "मुख्य विंडो\n"
        "सबसे पहले नोटबुक और नोट की सूची मिलती है। ऊपर-नीचे तीर से चलें। नोटबुक खोलने के लिए दायाँ तीर और बंद करने के लिए बायाँ तीर दबाएँ। नोट खोलने के लिए उस पर Enter दबाएँ। सूची के बाद विवरण का डिब्बा और तीन बटन हैं। मेन्यू तक पहुँचने के लिए Alt कुंजी दबाएँ।\n\n"
        "एक ही विंडो\n"
        "नोट उसी विंडो में, सूची के बगल में एक टैब के रूप में खुलता है, इसलिए Alt+Tab में नोटबुक लाइब्रेरी एक ही बार दिखती है। सूची और खुले नोट के बीच जाने के लिए F6 दबाएँ। अगले या पिछले खुले नोट पर जाने के लिए Control+Tab या Control+Shift+Tab दबाएँ। नोट बंद करने के लिए Control+W दबाएँ (Escape अब नोट बंद नहीं करता, ताकि गलती से नोट बंद न हो)। Control+Shift+T आख़िरी बंद किया नोट फिर खोलता है। अगर आप हर नोट अलग विंडो में चाहते हैं, तो सेटिंग्स, नोट में इसे चुनें।\n\n"
        "नोट लिखना\n"
        "तारीख़ और समय जोड़ने के लिए F5 दबाएँ। केवल तारीख़ के लिए Control+D दबाएँ। आप कहाँ हैं यह सुनने के लिए Control+I दबाएँ। नोट में कोई शब्द खोजने के लिए Control+F दबाएँ, फिर अगला पाने के लिए F3। किसी पंक्ति संख्या पर जाने के लिए Control+G दबाएँ। अगर बिना सहेजे बदलाव के साथ नोट बंद करें, तो प्रोग्राम पहले पूछेगा।\n\n"
        "नोट का मेनू\n"
        "नोट के अंदर टैब से जाने वाले बटन नहीं हैं। नोट का मेनू खोलने के लिए F10, Applications की या Shift+F10 दबाएँ। उसमें सहेजें, सहेजें और पूरा करें, बंद करें, और समूह संपादन, खोज, बुकमार्क, जाएँ और दृश्य हैं। मेनू बंद करने के लिए Escape और नोट बंद करने के लिए Control+W दबाएँ। Control+S और Control+Enter अब भी काम करते हैं।\n\n"
        "लंबे नोट को पढ़ना और खोजना\n"
        "बड़े नोट बिना अटके खुलते हैं। प्रोग्राम बताता है कि लोड हो रहा है, प्रगति बोलता है, और नोट तैयार होने पर हल्की ध्वनि बजाता है। रद्द करने के लिए Escape दबा सकते हैं।\n"
        "Control+F से खोज खुलती है। शब्द लिखें और Enter दबाएँ। प्रोग्राम बोलता है, जैसे मिलान 3, कुल 17 में से, और वह पंक्ति पढ़ता है। खोज का तरीका में दो विकल्प हैं: सामान्य पाठ, और रेगुलर एक्सप्रेशन। अक्षर का रूप मिलाएँ और केवल पूरा शब्द हिन्दी और कन्नड़ शब्दों के लिए भी सही काम करते हैं। क्या खोजें बॉक्स में Applications कुंजी या Shift+F10 दबाएँ (या राइट क्लिक करें): रेगुलर एक्सप्रेशन डालें मेनू में मूल हिस्से (कोई भी अंक, पंक्ति की शुरुआत, या ...) और तैयार खोजें (संख्याएँ, तारीख़ें, ईमेल, कन्नड़ शब्द, दोहराया हुआ शब्द ...) हैं। चुना हुआ पैटर्न कर्सर की जगह, आपके लिखे शब्दों के साथ जुड़ता है, और खोज का तरीका अपने-आप रेगुलर एक्सप्रेशन हो जाता है। पैटर्न डालें बटन वही मेनू खोलता है। F3 अगला और Shift+F3 पिछला खोजता है; Control+Shift+L सभी मिलान की सूची दिखाता है।\n"
        "Control+H से बदलने की विंडो खुलती है। सभी बदलने से पहले प्रोग्राम पूछता है, और Control+Z से उसे वापस किया जा सकता है।\n"
        "Control+B मौजूदा पंक्ति पर बुकमार्क लगाता है, F2 और Shift+F2 बुकमार्क के बीच चलते हैं, और Control+Shift+B उनकी सूची दिखाता है।\n"
        "Control+R पढ़ने की स्थिति चालू-बंद करता है। इस स्थिति में गलती से कुछ टाइप नहीं हो सकता।\n"
        "Control+Page Down नोटबुक का अगला नोट खोलता है और Control+Page Up पिछला। तारीख़ के नाम वाले रोज़ के नोट में यह कल और बीता हुआ कल है।\n\n"
        "नोट खोजना\n"
        "मुख्य विंडो में Control+F दबाएँ। कोई शब्द लिखें और Enter दबाएँ। परिणाम सुनने के लिए नीचे तीर और खोलने के लिए Enter दबाएँ। हर परिणाम बताता है कि वह शब्द उस नोट में कितनी बार है। आप सभी नोटबुक में या केवल चुनी हुई नोटबुक में खोज सकते हैं, और अक्षर का रूप मिलाएँ, केवल पूरा शब्द और रेगुलर एक्सप्रेशन चुन सकते हैं। नोट उसी खोज के साथ खुलता है, इसलिए F3 अगले मिलान पर जाता है।\n"
        "हर नोट अपनी अलग विंडो में खुलता है, टास्कबार और Alt+Tab में अपनी जगह के साथ। मुख्य विंडो खुली रहती है, इसलिए आप और नोट खोल सकते हैं, और किसी दूसरे प्रोग्राम में जाकर लौटने पर नोट न छिपता है न अटकता है।\n\n"
        "हटाए गए नोट\n"
        "हटाए गए नोट कचरे में जाते हैं, खोते नहीं। उन्हें देखने और वापस लाने के लिए Control+Shift+D दबाएँ।\n\n"
        "बैकअप\n"
        "अपनी सभी नोटबुक एक बैकअप फ़ाइल में सहेजने के लिए Control+E दबाएँ। उन्हें वापस लाने के लिए, दूसरे कंप्यूटर पर भी, Control+I दबाएँ। आपके नोट नोट्स फ़ोल्डर में साधारण टेक्स्ट फ़ाइलें हैं, जिसे आप फ़ाइल मेन्यू से खोल सकते हैं।\n\n"
        "सेटिंग्स\n"
        "Control+कॉमा दबाएँ। आप भाषा, तारीख़ का रूप, ध्वनियाँ, अपने आप सहेजना और बहुत कुछ बदल सकते हैं।\n\n"
        "कीबोर्ड शॉर्टकट की पूरी सूची के लिए Shift+F1 दबाएँ।",

        "ನೋಟ್‌ಬುಕ್ ಲೈಬ್ರರಿ ನಿಮ್ಮ ಟಿಪ್ಪಣಿಗಳನ್ನು ನೋಟ್‌ಬುಕ್‌ಗಳಲ್ಲಿ ಇಡುತ್ತದೆ. ನೋಟ್‌ಬುಕ್ ಒಂದು ಫೋಲ್ಡರ್‌ನಂತೆ. ಟಿಪ್ಪಣಿ ನೋಟ್‌ಬುಕ್ ಒಳಗಿನ ಒಂದು ಪುಟದಂತೆ.\n\n"
        "ಶುರುಮಾಡುವುದು ಹೇಗೆ\n"
        "1. ನೋಟ್‌ಬುಕ್ ಮಾಡಲು Control+Shift+N ಒತ್ತಿ.\n"
        "2. ಅದರಲ್ಲಿ ಟಿಪ್ಪಣಿ ಮಾಡಲು Control+N ಒತ್ತಿ. ಟಿಪ್ಪಣಿ ತೆರೆಯುತ್ತದೆ, ನೀವು ಟೈಪ್ ಮಾಡಬಹುದು.\n"
        "3. ಉಳಿಸಲು Control+S ಒತ್ತಿ. ಉಳಿಸಿ ಮುಚ್ಚಲು Control+Enter ಒತ್ತಿ.\n\n"
        "ಪ್ರತಿದಿನಕ್ಕಾಗಿ\n"
        "Control+T ಒತ್ತಿ. ಇಂದಿನ ಟಿಪ್ಪಣಿ ತೆರೆಯುತ್ತದೆ. ಅದು ಇನ್ನೂ ಇಲ್ಲದಿದ್ದರೆ ತಾನಾಗಿ ಮಾಡಲ್ಪಡುತ್ತದೆ. ಅದರ ಹೆಸರು ಇಂದಿನ ದಿನಾಂಕ ಮತ್ತು ಅದು Daily Notes ಎಂಬ ನೋಟ್‌ಬುಕ್‌ನಲ್ಲಿ ಇರುತ್ತದೆ.\n"
        "ಇಂದಿನ ಟಿಪ್ಪಣಿಯನ್ನು ತೆರೆಯದೆ ಅದಕ್ಕೆ ಒಂದು ಸಾಲು ಸೇರಿಸಲು Control+Q ಒತ್ತಿ.\n"
        "ಬೇರೆ ಯಾವುದೇ ಪ್ರೋಗ್ರಾಂನಿಂದ ತ್ವರಿತ ಟಿಪ್ಪಣಿ ಸೇರಿಸಲು Control+Alt+N ಒತ್ತಿ. ಇದಕ್ಕೆ ಈ ಪ್ರೋಗ್ರಾಂ ಚಾಲನೆಯಲ್ಲಿರಬೇಕು, ಮತ್ತು ಇದನ್ನು ಸೆಟ್ಟಿಂಗ್ಸ್‌ನಲ್ಲಿ ಆಫ್ ಮಾಡಬಹುದು.\n\n"
        "ಟಿಪ್ಪಣಿಗಳು ಪಠ್ಯ ಕಡತಗಳು (.txt). ನೋಟ್‌ಬುಕ್ ಫೋಲ್ಡರ್‌ನಲ್ಲಿರುವ RTF ಕಡತಗಳೂ (.rtf) ಟಿಪ್ಪಣಿಗಳೇ: ಅವು ಪಠ್ಯವಾಗಿ ತೆರೆಯುತ್ತವೆ, "
        "ಉಳಿಸಿದಾಗ ಪಠ್ಯ ಮಾತ್ರ ಇರುವ ಸರಳ RTF ಬರೆಯಲಾಗುತ್ತದೆ. ಸೆಟ್ಟಿಂಗ್ಸ್, ಟಿಪ್ಪಣಿಗಳು ವಿಭಾಗದಲ್ಲಿ ಹೊಸ ಟಿಪ್ಪಣಿಗಳನ್ನು RTF ಆಗಿ ಉಳಿಸುವ ಆಯ್ಕೆ ಇದೆ. "
        "Control+O ಯಾವುದೇ ಜಾಗದ RTF ಕಡತವನ್ನು ನೋಟ್‌ಬುಕ್‌ಗೆ ನಕಲು ಮಾಡುತ್ತದೆ.\n\n"
        "ಮರದ ಪಟ್ಟಿಯಲ್ಲಿ ಅಪ್ಲಿಕೇಶನ್ ಕೀ, Shift+F10 ಅಥವಾ ರೈಟ್ ಕ್ಲಿಕ್ ಆರಿಸಿದ ಟಿಪ್ಪಣಿಯ ಮೆನು ತೆರೆಯುತ್ತದೆ: ಅದನ್ನು ನೋಟ್‌ಪ್ಯಾಡ್, "
        "ವರ್ಡ್‌ಪ್ಯಾಡ್ (Windows ನಲ್ಲಿ ಇದ್ದರೆ), ಡಿಫಾಲ್ಟ್ ಪ್ರೋಗ್ರಾಂ ಅಥವಾ ಬೇರೆ ಪ್ರೋಗ್ರಾಂನಲ್ಲಿ ತೆರೆಯಿರಿ, ಫೋಲ್ಡರ್‌ನಲ್ಲಿ ತೋರಿಸಿ, ದಾರಿ ನಕಲಿಸಿ, ಹೆಸರು ಬದಲಿಸಿ, ಸರಿಸಿ, ರಫ್ತು ಮಾಡಿ ಅಥವಾ ಅಳಿಸಿ. "
        "ನೋಟ್‌ಬುಕ್‌ಗಳಿಗೂ ಮೆನು ಇದೆ. Control+F ಎಲ್ಲಾ ಟಿಪ್ಪಣಿಗಳಲ್ಲಿ ಹುಡುಕುತ್ತದೆ; ಹುಡುಕುವ ಪೆಟ್ಟಿಗೆ ಹಿಂದಿನ ಹುಡುಕಾಟಗಳನ್ನು ನೆನಪಿಡುತ್ತದೆ (ಮೇಲಿನ ಮತ್ತು ಕೆಳಗಿನ ಬಾಣ).\n\n"
        "ಮುಖ್ಯ ವಿಂಡೋ\n"
        "ಮೊದಲು ನೋಟ್‌ಬುಕ್‌ಗಳು ಮತ್ತು ಟಿಪ್ಪಣಿಗಳ ಪಟ್ಟಿ ಸಿಗುತ್ತದೆ. ಮೇಲೆ-ಕೆಳಗೆ ಬಾಣಗಳಿಂದ ಚಲಿಸಿ. ನೋಟ್‌ಬುಕ್ ತೆರೆಯಲು ಬಲ ಬಾಣ, ಮುಚ್ಚಲು ಎಡ ಬಾಣ ಒತ್ತಿ. ಟಿಪ್ಪಣಿ ತೆರೆಯಲು ಅದರ ಮೇಲೆ Enter ಒತ್ತಿ. ಪಟ್ಟಿಯ ನಂತರ ವಿವರಗಳ ಪೆಟ್ಟಿಗೆ ಮತ್ತು ಮೂರು ಬಟನ್‌ಗಳಿವೆ. ಮೆನುಗಳನ್ನು ತಲುಪಲು Alt ಕೀ ಒತ್ತಿ.\n\n"
        "ಒಂದೇ ವಿಂಡೋ\n"
        "ಟಿಪ್ಪಣಿ ಅದೇ ವಿಂಡೋದಲ್ಲಿ, ಪಟ್ಟಿಯ ಪಕ್ಕದಲ್ಲಿ ಒಂದು ಟ್ಯಾಬ್ ಆಗಿ ತೆರೆಯುತ್ತದೆ. ಹಾಗಾಗಿ Alt+Tab ನಲ್ಲಿ ನೋಟ್‌ಬುಕ್ ಲೈಬ್ರರಿ ಒಂದೇ ಬಾರಿ ಕಾಣುತ್ತದೆ. ಪಟ್ಟಿ ಮತ್ತು ತೆರೆದಿರುವ ಟಿಪ್ಪಣಿಯ ನಡುವೆ ಹೋಗಲು F6 ಒತ್ತಿ. ಮುಂದಿನ ಅಥವಾ ಹಿಂದಿನ ತೆರೆದ ಟಿಪ್ಪಣಿಗೆ ಹೋಗಲು Control+Tab ಅಥವಾ Control+Shift+Tab ಒತ್ತಿ. ಟಿಪ್ಪಣಿ ಮುಚ್ಚಲು Control+W ಒತ್ತಿ (Escape ಈಗ ಟಿಪ್ಪಣಿ ಮುಚ್ಚುವುದಿಲ್ಲ, ಹಾಗಾಗಿ ತಪ್ಪಿ ಮುಚ್ಚುವುದಿಲ್ಲ). Control+Shift+T ಕೊನೆಯದಾಗಿ ಮುಚ್ಚಿದ ಟಿಪ್ಪಣಿಯನ್ನು ಮತ್ತೆ ತೆರೆಯುತ್ತದೆ. ಪ್ರತಿ ಟಿಪ್ಪಣಿ ಬೇರೆ ವಿಂಡೋದಲ್ಲಿ ಬೇಕಿದ್ದರೆ, ಸೆಟ್ಟಿಂಗ್ಸ್, ಟಿಪ್ಪಣಿಗಳು ಎಂಬಲ್ಲಿ ಅದನ್ನು ಆರಿಸಿ.\n\n"
        "ಟಿಪ್ಪಣಿ ಬರೆಯುವುದು\n"
        "ದಿನಾಂಕ ಮತ್ತು ಸಮಯ ಸೇರಿಸಲು F5 ಒತ್ತಿ. ಕೇವಲ ದಿನಾಂಕಕ್ಕೆ Control+D ಒತ್ತಿ. ನೀವು ಎಲ್ಲಿದ್ದೀರಿ ಎಂದು ಕೇಳಲು Control+I ಒತ್ತಿ. ಟಿಪ್ಪಣಿಯಲ್ಲಿ ಪದ ಹುಡುಕಲು Control+F ಒತ್ತಿ, ಮುಂದಿನದಕ್ಕೆ F3. ಸಾಲು ಸಂಖ್ಯೆಗೆ ಹೋಗಲು Control+G ಒತ್ತಿ. ಉಳಿಸದ ಬದಲಾವಣೆಗಳೊಂದಿಗೆ ಟಿಪ್ಪಣಿ ಮುಚ್ಚಿದರೆ, ಪ್ರೋಗ್ರಾಂ ಮೊದಲು ಕೇಳುತ್ತದೆ.\n\n"
        "ಟಿಪ್ಪಣಿಯ ಮೆನು\n"
        "ಟಿಪ್ಪಣಿಯ ಒಳಗೆ ಟ್ಯಾಬ್ ಮೂಲಕ ಹೋಗುವ ಬಟನ್‌ಗಳಿಲ್ಲ. ಟಿಪ್ಪಣಿಯ ಮೆನು ತೆರೆಯಲು F10, Applications ಕೀ ಅಥವಾ Shift+F10 ಒತ್ತಿ. ಅದರಲ್ಲಿ ಉಳಿಸಿ, ಉಳಿಸಿ ಮತ್ತು ಮುಗಿಸಿ, ಮುಚ್ಚಿ, ಹಾಗೂ ತಿದ್ದುಪಡಿ, ಹುಡುಕಾಟ, ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳು, ಹೋಗಿ ಮತ್ತು ನೋಟ ಎಂಬ ವರ್ಗಗಳಿವೆ. ಮೆನು ಮುಚ್ಚಲು Escape, ಟಿಪ್ಪಣಿ ಮುಚ್ಚಲು Control+W ಒತ್ತಿ. Control+S ಮತ್ತು Control+Enter ಈಗಲೂ ಕೆಲಸ ಮಾಡುತ್ತವೆ.\n\n"
        "ಉದ್ದದ ಟಿಪ್ಪಣಿ ಓದುವುದು ಮತ್ತು ಹುಡುಕುವುದು\n"
        "ದೊಡ್ಡ ಟಿಪ್ಪಣಿಗಳು ಸ್ಥಗಿತವಾಗದೆ ತೆರೆಯುತ್ತವೆ. ಪ್ರೋಗ್ರಾಂ ಲೋಡ್ ಆಗುತ್ತಿದೆ ಎಂದು ಹೇಳುತ್ತದೆ, ಪ್ರಗತಿಯನ್ನು ಹೇಳುತ್ತದೆ, ಮತ್ತು ಟಿಪ್ಪಣಿ ಸಿದ್ಧವಾದಾಗ ಮೃದುವಾದ ಶಬ್ದ ಮಾಡುತ್ತದೆ. ರದ್ದುಮಾಡಲು Escape ಒತ್ತಬಹುದು.\n"
        "Control+F ಹುಡುಕಾಟ ತೆರೆಯುತ್ತದೆ. ಪದ ಟೈಪ್ ಮಾಡಿ Enter ಒತ್ತಿ. ಪ್ರೋಗ್ರಾಂ, ಉದಾಹರಣೆಗೆ, ಹೊಂದಾಣಿಕೆ 3, ಒಟ್ಟು 17 ರಲ್ಲಿ ಎಂದು ಹೇಳಿ ಆ ಸಾಲನ್ನು ಓದುತ್ತದೆ. ಹುಡುಕುವ ವಿಧಾನದಲ್ಲಿ ಎರಡು ಆಯ್ಕೆಗಳಿವೆ: ಸಾಮಾನ್ಯ ಪಠ್ಯ, ಮತ್ತು ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್. ಅಕ್ಷರ ರೂಪ ಹೊಂದಿಸಿ ಮತ್ತು ಪೂರ್ಣ ಪದ ಮಾತ್ರ ಕನ್ನಡ ಮತ್ತು ಹಿಂದಿ ಪದಗಳಿಗೂ ಸರಿಯಾಗಿ ಕೆಲಸ ಮಾಡುತ್ತವೆ. ಏನನ್ನು ಹುಡುಕಬೇಕು ಪೆಟ್ಟಿಗೆಯಲ್ಲಿ ಅಪ್ಲಿಕೇಶನ್ ಕೀ ಅಥವಾ Shift+F10 ಒತ್ತಿ (ಅಥವಾ ರೈಟ್ ಕ್ಲಿಕ್): ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್ ಸೇರಿಸಿ ಮೆನುವಿನಲ್ಲಿ ಮೂಲ ತುಣುಕುಗಳು (ಯಾವುದಾದರೂ ಅಂಕಿ, ಸಾಲಿನ ಆರಂಭ, ಅಥವಾ ...) ಮತ್ತು ಸಿದ್ಧ ಹುಡುಕಾಟಗಳು (ಸಂಖ್ಯೆಗಳು, ದಿನಾಂಕಗಳು, ಇಮೇಲ್, ಕನ್ನಡ ಪದಗಳು, ಪುನರಾವರ್ತಿತ ಪದ ...) ಇವೆ. ಆರಿಸಿದ ಪ್ಯಾಟರ್ನ್ ಕರ್ಸರ್ ಇರುವ ಜಾಗದಲ್ಲಿ, ನೀವು ಟೈಪ್ ಮಾಡಿದ ಪದಗಳ ಜೊತೆಗೆ ಸೇರುತ್ತದೆ, ಮತ್ತು ಹುಡುಕುವ ವಿಧಾನ ತಾನಾಗಿಯೇ ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್ ಆಗುತ್ತದೆ. ಪ್ಯಾಟರ್ನ್ ಸೇರಿಸಿ ಬಟನ್ ಅದೇ ಮೆನು ತೆರೆಯುತ್ತದೆ. F3 ಮುಂದಿನದನ್ನು, Shift+F3 ಹಿಂದಿನದನ್ನು ಹುಡುಕುತ್ತದೆ; Control+Shift+L ಎಲ್ಲಾ ಹೊಂದಾಣಿಕೆಗಳ ಪಟ್ಟಿ ತೋರಿಸುತ್ತದೆ.\n"
        "Control+H ಬದಲಿಸುವ ವಿಂಡೋ ತೆರೆಯುತ್ತದೆ. ಎಲ್ಲವನ್ನೂ ಬದಲಿಸುವ ಮೊದಲು ಪ್ರೋಗ್ರಾಂ ಕೇಳುತ್ತದೆ, ಮತ್ತು Control+Z ಅದನ್ನು ಹಿಂದೆ ತರುತ್ತದೆ.\n"
        "Control+B ಈಗಿನ ಸಾಲಿಗೆ ಬುಕ್‌ಮಾರ್ಕ್ ಇಡುತ್ತದೆ, F2 ಮತ್ತು Shift+F2 ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳ ನಡುವೆ ಚಲಿಸುತ್ತವೆ, Control+Shift+B ಅವುಗಳ ಪಟ್ಟಿ ತೋರಿಸುತ್ತದೆ.\n"
        "Control+R ಓದುವ ಮೋಡ್ ಆನ್-ಆಫ್ ಮಾಡುತ್ತದೆ. ಈ ಮೋಡ್‌ನಲ್ಲಿ ತಪ್ಪಿ ಏನೂ ಟೈಪ್ ಆಗುವುದಿಲ್ಲ.\n"
        "Control+Page Down ನೋಟ್‌ಬುಕ್‌ನ ಮುಂದಿನ ಟಿಪ್ಪಣಿಯನ್ನು ತೆರೆಯುತ್ತದೆ, Control+Page Up ಹಿಂದಿನದನ್ನು. ದಿನಾಂಕದ ಹೆಸರಿನ ದಿನನಿತ್ಯದ ಟಿಪ್ಪಣಿಗಳಲ್ಲಿ ಇದು ನಾಳೆ ಮತ್ತು ನಿನ್ನೆ.\n\n"
        "ಟಿಪ್ಪಣಿಗಳನ್ನು ಹುಡುಕುವುದು\n"
        "ಮುಖ್ಯ ವಿಂಡೋದಲ್ಲಿ Control+F ಒತ್ತಿ. ಒಂದು ಪದ ಟೈಪ್ ಮಾಡಿ Enter ಒತ್ತಿ. ಫಲಿತಾಂಶಗಳನ್ನು ಕೇಳಲು ಕೆಳಗಿನ ಬಾಣ, ತೆರೆಯಲು Enter ಒತ್ತಿ. ಪ್ರತಿ ಫಲಿತಾಂಶವೂ ಆ ಪದ ಆ ಟಿಪ್ಪಣಿಯಲ್ಲಿ ಎಷ್ಟು ಬಾರಿ ಇದೆ ಎಂದು ಹೇಳುತ್ತದೆ. ಎಲ್ಲ ನೋಟ್‌ಬುಕ್‌ಗಳಲ್ಲಿ ಅಥವಾ ಆಯ್ದ ನೋಟ್‌ಬುಕ್‌ನಲ್ಲಿ ಮಾತ್ರ ಹುಡುಕಬಹುದು, ಮತ್ತು ಅಕ್ಷರ ರೂಪ ಹೊಂದಿಸಿ, ಪೂರ್ಣ ಪದ ಮಾತ್ರ, ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್ ಆಯ್ಕೆಗಳನ್ನು ಬಳಸಬಹುದು. ಟಿಪ್ಪಣಿ ಅದೇ ಹುಡುಕಾಟದೊಂದಿಗೆ ತೆರೆಯುತ್ತದೆ, ಆದ್ದರಿಂದ F3 ಮುಂದಿನ ಹೊಂದಾಣಿಕೆಗೆ ಹೋಗುತ್ತದೆ.\n"
        "ಪ್ರತಿ ಟಿಪ್ಪಣಿ ತನ್ನದೇ ವಿಂಡೋದಲ್ಲಿ ತೆರೆಯುತ್ತದೆ, ಟಾಸ್ಕ್‌ಬಾರ್ ಮತ್ತು Alt+Tab ನಲ್ಲಿ ತನ್ನದೇ ಸ್ಥಾನದೊಂದಿಗೆ. ಮುಖ್ಯ ವಿಂಡೋ ಮುಕ್ತವಾಗಿರುತ್ತದೆ, ಆದ್ದರಿಂದ ಇನ್ನಷ್ಟು ಟಿಪ್ಪಣಿಗಳನ್ನು ತೆರೆಯಬಹುದು, ಮತ್ತು ಬೇರೆ ಪ್ರೋಗ್ರಾಂಗೆ ಹೋಗಿ ಬಂದಾಗ ಟಿಪ್ಪಣಿ ಮರೆಯಾಗುವುದೂ ಇಲ್ಲ, ಸಿಲುಕುವುದೂ ಇಲ್ಲ.\n\n"
        "ಅಳಿಸಿದ ಟಿಪ್ಪಣಿಗಳು\n"
        "ಅಳಿಸಿದ ಟಿಪ್ಪಣಿಗಳು ಕಸದ ಬುಟ್ಟಿಗೆ ಹೋಗುತ್ತವೆ, ಕಳೆದುಹೋಗುವುದಿಲ್ಲ. ಅವನ್ನು ನೋಡಲು ಮತ್ತು ಮರಳಿ ತರಲು Control+Shift+D ಒತ್ತಿ.\n\n"
        "ಬ್ಯಾಕಪ್\n"
        "ನಿಮ್ಮ ಎಲ್ಲಾ ನೋಟ್‌ಬುಕ್‌ಗಳನ್ನು ಒಂದು ಬ್ಯಾಕಪ್ ಫೈಲ್‌ನಲ್ಲಿ ಉಳಿಸಲು Control+E ಒತ್ತಿ. ಅವನ್ನು ಮರಳಿ ತರಲು, ಬೇರೆ ಕಂಪ್ಯೂಟರ್‌ನಲ್ಲಿಯೂ, Control+I ಒತ್ತಿ. ನಿಮ್ಮ ಟಿಪ್ಪಣಿಗಳು ಟಿಪ್ಪಣಿಗಳ ಫೋಲ್ಡರ್‌ನಲ್ಲಿ ಸಾಮಾನ್ಯ ಪಠ್ಯ ಫೈಲ್‌ಗಳು, ಅದನ್ನು ಫೈಲ್ ಮೆನುವಿನಿಂದ ತೆರೆಯಬಹುದು.\n\n"
        "ಸೆಟ್ಟಿಂಗ್ಸ್\n"
        "Control+ಕಾಮಾ ಒತ್ತಿ. ಭಾಷೆ, ದಿನಾಂಕದ ಶೈಲಿ, ಶಬ್ದಗಳು, ತಾನಾಗಿ ಉಳಿಸುವುದು ಮತ್ತು ಇನ್ನೂ ಹಲವನ್ನು ಬದಲಾಯಿಸಬಹುದು.\n\n"
        "ಕೀಬೋರ್ಡ್ ಶಾರ್ಟ್‌ಕಟ್‌ಗಳ ಪೂರ್ಣ ಪಟ್ಟಿಗೆ Shift+F1 ಒತ್ತಿ."),
    "shortcuts_text": (
        "MAIN WINDOW\n"
        "Enter: open the note, or open or close the notebook\n"
        "Control+N: new note\n"
        "Control+Shift+N: new notebook\n"
        "Control+T: open today's note\n"
        "Control+Q: quick note, added to today's note\n"
        "Control+O: open an RTF file as a new note\n"
        "Applications key or Shift+F10 in the tree: menu of the note or notebook (Notepad, show in folder ...); the details, the search results, the Trash and other lists have such a menu too\n"
        "F2: rename\n"
        "Delete: delete (goes to the Trash)\n"
        "Control+M: move the note to another notebook\n"
        "Control+F: find notes\n"
        "F5: refresh the list\n"
        "Control+Shift+D: deleted notes (Trash)\n"
        "Control+E: save all notebooks in a backup file\n"
        "Control+I: import a backup file\n"
        "Control+comma: settings\n"
        "F1: how to use\n"
        "Shift+F1: this list\n"
        "Alt+F4: exit\n"
        "Control+Alt+N: quick note from any program\n\n"
        "NOTE WINDOW\n"
        "Control+S: save\n"
        "Control+Enter: save and close\n"
        "Control+W: close. It asks if there are unsaved changes.\n"
        "Control+Shift+T: open again the note closed last\n"
        "F6: between the list of notes and the open note\n"
        "Control+Tab and Control+Shift+Tab: next and previous open note\n"
        "F5: add date and time\n"
        "Control+D: add the date\n"
        "Control+I: say the line, column, word count and character count\n"
        "Control+G: go to a line number\n"
        "Control+F: find a word in the note\n"
        "F3: find the next one\n"
        "Shift+F3: find the previous one\n"
        "Control+Shift+C: copy the current line\n"
        "Control+Shift+K: delete the current line (Control+Z brings it back)\n"
        "Alt+Up and Alt+Down: move the current line up or down\n"
        "Control+Y: redo what Control+Z undid\n"
        "Control+Shift+A: copy the whole note\n"
        "F10, Applications key or Shift+F10: note menu (save, save and done, close and more)\n"
        "Escape: stop loading a large note (it no longer closes a note)\n"
        "Control+H: replace\n"
        "Control+Shift+L: list all matches of the last search\n"
        "Control+B: add or remove a bookmark on this line\n"
        "F2 and Shift+F2: next and previous bookmark\n"
        "Control+Shift+B: list of bookmarks\n"
        "Control+R: reading mode on or off\n"
        "Control+Page Down and Control+Page Up: next and previous note in the notebook",

        "मुख्य विंडो\n"
        "Enter: नोट खोलें, या नोटबुक खोलें या बंद करें\n"
        "Control+N: नया नोट\n"
        "Control+Shift+N: नई नोटबुक\n"
        "Control+T: आज का नोट खोलें\n"
        "Control+Q: त्वरित नोट, आज के नोट में जुड़ता है\n"
        "Control+O: RTF फ़ाइल को नए नोट के रूप में खोलें\n"
        "पेड़ में Applications की या Shift+F10: नोट या नोटबुक का मेनू (नोटपैड, फ़ोल्डर में दिखाएँ …); विवरण, खोज के परिणाम, कचरा और अन्य सूचियों में भी ऐसा मेनू है\n"
        "F2: नाम बदलें\n"
        "Delete: हटाएँ (कचरे में जाता है)\n"
        "Control+M: नोट को दूसरी नोटबुक में ले जाएँ\n"
        "Control+F: नोट खोजें\n"
        "F5: सूची ताज़ा करें\n"
        "Control+Shift+D: हटाए गए नोट (कचरा)\n"
        "Control+E: सभी नोटबुक बैकअप फ़ाइल में सहेजें\n"
        "Control+I: बैकअप फ़ाइल आयात करें\n"
        "Control+कॉमा: सेटिंग्स\n"
        "F1: उपयोग कैसे करें\n"
        "Shift+F1: यह सूची\n"
        "Alt+F4: बाहर निकलें\n"
        "Control+Alt+N: किसी भी प्रोग्राम से त्वरित नोट\n\n"
        "नोट विंडो\n"
        "Control+S: सहेजें\n"
        "Control+Enter: सहेजें और बंद करें\n"
        "Control+W: बंद करें। बिना सहेजे बदलाव हों तो पूछता है।\n"
        "Control+Shift+T: आख़िरी बंद किया नोट फिर खोलें\n"
        "F6: नोट की सूची और खुले नोट के बीच\n"
        "Control+Tab और Control+Shift+Tab: अगला और पिछला खुला नोट\n"
        "F5: तारीख़ और समय जोड़ें\n"
        "Control+D: तारीख़ जोड़ें\n"
        "Control+I: पंक्ति, कॉलम, शब्द संख्या और अक्षर संख्या बोलें\n"
        "Control+G: पंक्ति संख्या पर जाएँ\n"
        "Control+F: नोट में शब्द खोजें\n"
        "F3: अगला खोजें\n"
        "Shift+F3: पिछला खोजें\n"
        "Control+Shift+C: मौजूदा पंक्ति कॉपी करें\n"
        "Control+Shift+K: मौजूदा पंक्ति हटाएँ (Control+Z से वापस आती है)\n"
        "Alt+Up और Alt+Down: मौजूदा पंक्ति ऊपर या नीचे ले जाएँ\n"
        "Control+Y: Control+Z से वापस किया हुआ फिर से करें\n"
        "Control+Shift+A: पूरा नोट कॉपी करें\n"
        "F10, Applications की या Shift+F10: नोट का मेनू (सहेजें, सहेजें और पूरा करें, बंद करें और अन्य)\n"
        "Escape: बड़े नोट का लोड होना रोकें (अब यह नोट बंद नहीं करता)\n"
        "Control+H: बदलें\n"
        "Control+Shift+L: पिछली खोज के सभी मिलान की सूची\n"
        "Control+B: इस पंक्ति पर बुकमार्क जोड़ें या हटाएँ\n"
        "F2 और Shift+F2: अगला और पिछला बुकमार्क\n"
        "Control+Shift+B: बुकमार्क की सूची\n"
        "Control+R: पढ़ने की स्थिति चालू या बंद\n"
        "Control+Page Down और Control+Page Up: नोटबुक का अगला और पिछला नोट",

        "ಮುಖ್ಯ ವಿಂಡೋ\n"
        "Enter: ಟಿಪ್ಪಣಿ ತೆರೆಯಿರಿ, ಅಥವಾ ನೋಟ್‌ಬುಕ್ ತೆರೆಯಿರಿ ಇಲ್ಲವೇ ಮುಚ್ಚಿ\n"
        "Control+N: ಹೊಸ ಟಿಪ್ಪಣಿ\n"
        "Control+Shift+N: ಹೊಸ ನೋಟ್‌ಬುಕ್\n"
        "Control+T: ಇಂದಿನ ಟಿಪ್ಪಣಿ ತೆರೆಯಿರಿ\n"
        "Control+Q: ತ್ವರಿತ ಟಿಪ್ಪಣಿ, ಇಂದಿನ ಟಿಪ್ಪಣಿಗೆ ಸೇರುತ್ತದೆ\n"
        "Control+O: RTF ಕಡತವನ್ನು ಹೊಸ ಟಿಪ್ಪಣಿಯಾಗಿ ತೆರೆಯಿರಿ\n"
        "ಮರದ ಪಟ್ಟಿಯಲ್ಲಿ ಅಪ್ಲಿಕೇಶನ್ ಕೀ ಅಥವಾ Shift+F10: ಟಿಪ್ಪಣಿ ಅಥವಾ ನೋಟ್‌ಬುಕ್‌ನ ಮೆನು (ನೋಟ್‌ಪ್ಯಾಡ್, ಫೋಲ್ಡರ್‌ನಲ್ಲಿ ತೋರಿಸಿ …); ವಿವರ, ಹುಡುಕಾಟದ ಫಲಿತಾಂಶ, ಕಸದ ಬುಟ್ಟಿ ಮತ್ತು ಇತರ ಪಟ್ಟಿಗಳಲ್ಲೂ ಇಂಥ ಮೆನು ಇದೆ\n"
        "F2: ಮರುಹೆಸರಿಸಿ\n"
        "Delete: ಅಳಿಸಿ (ಕಸದ ಬುಟ್ಟಿಗೆ ಹೋಗುತ್ತದೆ)\n"
        "Control+M: ಟಿಪ್ಪಣಿಯನ್ನು ಬೇರೆ ನೋಟ್‌ಬುಕ್‌ಗೆ ಸರಿಸಿ\n"
        "Control+F: ಟಿಪ್ಪಣಿಗಳನ್ನು ಹುಡುಕಿ\n"
        "F5: ಪಟ್ಟಿಯನ್ನು ಮರುಲೋಡ್ ಮಾಡಿ\n"
        "Control+Shift+D: ಅಳಿಸಿದ ಟಿಪ್ಪಣಿಗಳು (ಕಸದ ಬುಟ್ಟಿ)\n"
        "Control+E: ಎಲ್ಲಾ ನೋಟ್‌ಬುಕ್‌ಗಳನ್ನು ಬ್ಯಾಕಪ್ ಫೈಲ್‌ನಲ್ಲಿ ಉಳಿಸಿ\n"
        "Control+I: ಬ್ಯಾಕಪ್ ಫೈಲ್ ಆಮದು ಮಾಡಿ\n"
        "Control+ಕಾಮಾ: ಸೆಟ್ಟಿಂಗ್ಸ್\n"
        "F1: ಬಳಸುವುದು ಹೇಗೆ\n"
        "Shift+F1: ಈ ಪಟ್ಟಿ\n"
        "Alt+F4: ನಿರ್ಗಮಿಸಿ\n"
        "Control+Alt+N: ಯಾವುದೇ ಪ್ರೋಗ್ರಾಂನಿಂದ ತ್ವರಿತ ಟಿಪ್ಪಣಿ\n\n"
        "ಟಿಪ್ಪಣಿ ವಿಂಡೋ\n"
        "Control+S: ಉಳಿಸಿ\n"
        "Control+Enter: ಉಳಿಸಿ ಮುಚ್ಚಿ\n"
        "Control+W: ಮುಚ್ಚಿ. ಉಳಿಸದ ಬದಲಾವಣೆಗಳಿದ್ದರೆ ಕೇಳುತ್ತದೆ.\n"
        "Control+Shift+T: ಕೊನೆಯದಾಗಿ ಮುಚ್ಚಿದ ಟಿಪ್ಪಣಿ ಮತ್ತೆ ತೆರೆಯಿರಿ\n"
        "F6: ಟಿಪ್ಪಣಿಗಳ ಪಟ್ಟಿ ಮತ್ತು ತೆರೆದ ಟಿಪ್ಪಣಿಯ ನಡುವೆ\n"
        "Control+Tab ಮತ್ತು Control+Shift+Tab: ಮುಂದಿನ ಮತ್ತು ಹಿಂದಿನ ತೆರೆದ ಟಿಪ್ಪಣಿ\n"
        "F5: ದಿನಾಂಕ ಮತ್ತು ಸಮಯ ಸೇರಿಸಿ\n"
        "Control+D: ದಿನಾಂಕ ಸೇರಿಸಿ\n"
        "Control+I: ಸಾಲು, ಕಾಲಮ್, ಪದಗಳ ಸಂಖ್ಯೆ ಮತ್ತು ಅಕ್ಷರಗಳ ಸಂಖ್ಯೆ ಹೇಳಿ\n"
        "Control+G: ಸಾಲು ಸಂಖ್ಯೆಗೆ ಹೋಗಿ\n"
        "Control+F: ಟಿಪ್ಪಣಿಯಲ್ಲಿ ಪದ ಹುಡುಕಿ\n"
        "F3: ಮುಂದಿನದನ್ನು ಹುಡುಕಿ\n"
        "Shift+F3: ಹಿಂದಿನದನ್ನು ಹುಡುಕಿ\n"
        "Control+Shift+C: ಈಗಿನ ಸಾಲು ನಕಲಿಸಿ\n"
        "Control+Shift+K: ಈಗಿನ ಸಾಲು ಅಳಿಸಿ (Control+Z ಮತ್ತೆ ತರುತ್ತದೆ)\n"
        "Alt+Up ಮತ್ತು Alt+Down: ಈಗಿನ ಸಾಲನ್ನು ಮೇಲೆ ಅಥವಾ ಕೆಳಗೆ ಸರಿಸಿ\n"
        "Control+Y: Control+Z ಹಿಂದೆ ತಂದದ್ದನ್ನು ಮತ್ತೆ ಮಾಡಿ\n"
        "Control+Shift+A: ಇಡೀ ಟಿಪ್ಪಣಿ ನಕಲಿಸಿ\n"
        "F10, Applications ಕೀ ಅಥವಾ Shift+F10: ಟಿಪ್ಪಣಿಯ ಮೆನು (ಉಳಿಸಿ, ಉಳಿಸಿ ಮತ್ತು ಮುಗಿಸಿ, ಮುಚ್ಚಿ ಮತ್ತು ಇನ್ನಷ್ಟು)\n"
        "Escape: ದೊಡ್ಡ ಟಿಪ್ಪಣಿ ಲೋಡ್ ಆಗುವುದನ್ನು ನಿಲ್ಲಿಸಿ (ಈಗ ಇದು ಟಿಪ್ಪಣಿ ಮುಚ್ಚುವುದಿಲ್ಲ)\n"
        "Control+H: ಬದಲಿಸಿ\n"
        "Control+Shift+L: ಕೊನೆಯ ಹುಡುಕಾಟದ ಎಲ್ಲಾ ಹೊಂದಾಣಿಕೆಗಳ ಪಟ್ಟಿ\n"
        "Control+B: ಈ ಸಾಲಿಗೆ ಬುಕ್‌ಮಾರ್ಕ್ ಸೇರಿಸಿ ಅಥವಾ ತೆಗೆಯಿರಿ\n"
        "F2 ಮತ್ತು Shift+F2: ಮುಂದಿನ ಮತ್ತು ಹಿಂದಿನ ಬುಕ್‌ಮಾರ್ಕ್\n"
        "Control+Shift+B: ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳ ಪಟ್ಟಿ\n"
        "Control+R: ಓದುವ ಮೋಡ್ ಆನ್ ಅಥವಾ ಆಫ್\n"
        "Control+Page Down ಮತ್ತು Control+Page Up: ನೋಟ್‌ಬುಕ್‌ನ ಮುಂದಿನ ಮತ್ತು ಹಿಂದಿನ ಟಿಪ್ಪಣಿ"),

    # ---------------- new in 1.1: reading, loading, find options, bookmarks ----------------
    "editor_title_reading": ("Note: {0} (reading mode)", "नोट: {0} (पढ़ने की स्थिति)", "ಟಿಪ್ಪಣಿ: {0} (ಓದುವ ಮೋಡ್)"),
    "editor_title_loading": ("Note: {0} (loading)", "नोट: {0} (लोड हो रहा है)", "ಟಿಪ್ಪಣಿ: {0} (ಲೋಡ್ ಆಗುತ್ತಿದೆ)"),
    "msg_loading": (
        "Opening a large note, {0} kilobytes. Please wait.",
        "बड़ा नोट खुल रहा है, {0} किलोबाइट। कृपया प्रतीक्षा करें।",
        "ದೊಡ್ಡ ಟಿಪ್ಪಣಿ ತೆರೆಯುತ್ತಿದೆ, {0} ಕಿಲೋಬೈಟ್. ದಯವಿಟ್ಟು ಕಾಯಿರಿ."),
    "msg_loading_progress": ("{0} percent loaded.", "{0} प्रतिशत लोड हुआ।", "{0} ಶೇಕಡಾ ಲೋಡ್ ಆಗಿದೆ."),
    "msg_loaded": ("Note is ready. {0} lines.", "नोट तैयार है। {0} पंक्तियाँ।", "ಟಿಪ್ಪಣಿ ಸಿದ್ಧವಾಗಿದೆ. {0} ಸಾಲುಗಳು."),
    "msg_saving_large": (
        "Saving a large note. Please wait.",
        "बड़ा नोट सहेजा जा रहा है। कृपया प्रतीक्षा करें।",
        "ದೊಡ್ಡ ಟಿಪ್ಪಣಿ ಉಳಿಸುತ್ತಿದೆ. ದಯವಿಟ್ಟು ಕಾಯಿರಿ."),
    "details_note_large": (
        "Note: {0}\nNotebook: {1}\nCreated: {2}\nLast changed: {3}\nSize: {4} kilobytes. This is a large note, so words and lines are not counted here.",
        "नोट: {0}\nनोटबुक: {1}\nबनाया गया: {2}\nआखिरी बदलाव: {3}\nआकार: {4} किलोबाइट। यह बड़ा नोट है, इसलिए यहाँ शब्द और पंक्तियाँ नहीं गिनी गईं।",
        "ಟಿಪ್ಪಣಿ: {0}\nನೋಟ್‌ಬುಕ್: {1}\nರಚಿಸಿದ್ದು: {2}\nಕೊನೆಯ ಬದಲಾವಣೆ: {3}\nಗಾತ್ರ: {4} ಕಿಲೋಬೈಟ್. ಇದು ದೊಡ್ಡ ಟಿಪ್ಪಣಿ, ಆದ್ದರಿಂದ ಇಲ್ಲಿ ಪದಗಳು ಮತ್ತು ಸಾಲುಗಳನ್ನು ಎಣಿಸಿಲ್ಲ."),
    "msg_searching": ("Searching.", "खोज हो रही है।", "ಹುಡುಕುತ್ತಿದೆ."),

    "msg_reading_on": (
        "Reading mode on. The note cannot be changed. Press Control+R to edit.",
        "पढ़ने की स्थिति चालू। नोट बदला नहीं जा सकता। बदलने के लिए Control+R दबाएँ।",
        "ಓದುವ ಮೋಡ್ ಆನ್. ಟಿಪ್ಪಣಿಯನ್ನು ಬದಲಾಯಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. ಬದಲಾಯಿಸಲು Control+R ಒತ್ತಿ."),
    "msg_reading_off": (
        "Reading mode off. You can edit the note.",
        "पढ़ने की स्थिति बंद। अब आप नोट बदल सकते हैं।",
        "ಓದುವ ಮೋಡ್ ಆಫ್. ಈಗ ಟಿಪ್ಪಣಿಯನ್ನು ಬದಲಾಯಿಸಬಹುದು."),
    "msg_reading_blocked": (
        "Reading mode is on. Press Control+R to edit.",
        "पढ़ने की स्थिति चालू है। बदलने के लिए Control+R दबाएँ।",
        "ಓದುವ ಮೋಡ್ ಆನ್ ಇದೆ. ಬದಲಾಯಿಸಲು Control+R ಒತ್ತಿ."),
    "msg_selection": ("Selected: {0} words, {1} characters.", "चुना हुआ: {0} शब्द, {1} अक्षर।", "ಆಯ್ದದ್ದು: {0} ಪದಗಳು, {1} ಅಕ್ಷರಗಳು."),

    "replace_title": ("Replace in note", "नोट में बदलें", "ಟಿಪ್ಪಣಿಯಲ್ಲಿ ಬದಲಿಸಿ"),
    "find_what": ("&Find what:", "क्या खोजें (&F):", "ಏನನ್ನು ಹುಡುಕಬೇಕು (&F):"),
    "replace_with": ("Replace wit&h:", "इससे बदलें (&H):", "ಇದರಿಂದ ಬದಲಿಸಿ (&H):"),
    "opt_case": ("Match &case", "अक्षर का रूप मिलाएँ (&C)", "ಅಕ್ಷರ ರೂಪ ಹೊಂದಿಸಿ (&C)"),
    "opt_word": ("&Whole word only", "केवल पूरा शब्द (&W)", "ಪೂರ್ಣ ಪದ ಮಾತ್ರ (&W)"),
    "opt_regex": ("Regular &expression", "रेगुलर एक्सप्रेशन (&E)", "ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್ (&E)"),
    "btn_find_next": ("Find &next", "अगला खोजें (&N)", "ಮುಂದಿನದನ್ನು ಹುಡುಕಿ (&N)"),
    "btn_find_prev": ("Find &previous", "पिछला खोजें (&P)", "ಹಿಂದಿನದನ್ನು ಹುಡುಕಿ (&P)"),
    "btn_find_all": ("&List all matches", "सभी मिलान सूची में देखें (&L)", "ಎಲ್ಲಾ ಹೊಂದಾಣಿಕೆಗಳ ಪಟ್ಟಿ (&L)"),
    "btn_count": ("Co&unt matches", "मिलान गिनें (&U)", "ಹೊಂದಾಣಿಕೆಗಳನ್ನು ಎಣಿಸಿ (&U)"),
    "btn_replace": ("&Replace", "बदलें (&R)", "ಬದಲಿಸಿ (&R)"),
    "btn_replace_all": ("Replace &all", "सभी बदलें (&A)", "ಎಲ್ಲವನ್ನೂ ಬದಲಿಸಿ (&A)"),
    "msg_wrapped_back": (
        "Search went back to the end.",
        "खोज फिर से अंत से शुरू हुई।",
        "ಹುಡುಕಾಟ ಮತ್ತೆ ಕೊನೆಯಿಂದ ಶುರುವಾಯಿತು."),
    "msg_match": (
        "Match {0} of {1}. Line {2}: {3}",
        "मिलान {0}, कुल {1} में से। पंक्ति {2}: {3}",
        "ಹೊಂದಾಣಿಕೆ {0}, ಒಟ್ಟು {1} ರಲ್ಲಿ. ಸಾಲು {2}: {3}"),
    "msg_count": (
        "{0} matches for {1}.",
        "{1} के लिए {0} मिलान।",
        "{1} ಗೆ {0} ಹೊಂದಾಣಿಕೆಗಳು."),
    "msg_bad_pattern": (
        "This search pattern is not valid. Turn off regular expression, or correct the pattern.",
        "यह खोज पैटर्न सही नहीं है। रेगुलर एक्सप्रेशन बंद करें, या पैटर्न ठीक करें।",
        "ಈ ಹುಡುಕಾಟ ಮಾದರಿ ಸರಿಯಿಲ್ಲ. ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್ ಆಫ್ ಮಾಡಿ, ಅಥವಾ ಮಾದರಿಯನ್ನು ಸರಿಪಡಿಸಿ."),
    "find_all_title": ("All matches", "सभी मिलान", "ಎಲ್ಲಾ ಹೊಂದಾಣಿಕೆಗಳು"),
    "find_all_prompt": (
        "{0} matches for {1}. Choose one to go to it:",
        "{1} के लिए {0} मिलान। वहाँ जाने के लिए एक चुनें:",
        "{1} ಗೆ {0} ಹೊಂದಾಣಿಕೆಗಳು. ಅಲ್ಲಿಗೆ ಹೋಗಲು ಒಂದನ್ನು ಆರಿಸಿ:"),
    "find_all_item": ("Line {0}: {1}", "पंक्ति {0}: {1}", "ಸಾಲು {0}: {1}"),
    "msg_replaced": (
        "Replaced {0}. Press Control+Z to undo.",
        "{0} बदले गए। वापस करने के लिए Control+Z दबाएँ।",
        "{0} ಬದಲಿಸಲಾಗಿದೆ. ಹಿಂದೆ ತರಲು Control+Z ಒತ್ತಿ."),
    "ask_replace_all": (
        "Replace {0} matches of {1} with {2}?",
        "{1} के {0} मिलान {2} से बदलें?",
        "{1} ನ {0} ಹೊಂದಾಣಿಕೆಗಳನ್ನು {2} ಇಂದ ಬದಲಿಸಬೇಕೇ?"),
    "msg_working": ("Working. Please wait.", "काम हो रहा है। कृपया प्रतीक्षा करें।", "ಕೆಲಸ ನಡೆಯುತ್ತಿದೆ. ದಯವಿಟ್ಟು ಕಾಯಿರಿ."),

    "bm_title": ("Bookmarks", "बुकमार्क", "ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳು"),
    "bm_prompt": (
        "{0} bookmarks in this note. Choose one to go to it:",
        "इस नोट में {0} बुकमार्क हैं। वहाँ जाने के लिए एक चुनें:",
        "ಈ ಟಿಪ್ಪಣಿಯಲ್ಲಿ {0} ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳಿವೆ. ಅಲ್ಲಿಗೆ ಹೋಗಲು ಒಂದನ್ನು ಆರಿಸಿ:"),
    "msg_bm_added": (
        "Bookmark added at line {0}: {1}",
        "पंक्ति {0} पर बुकमार्क जोड़ा गया: {1}",
        "ಸಾಲು {0} ರಲ್ಲಿ ಬುಕ್‌ಮಾರ್ಕ್ ಸೇರಿಸಲಾಗಿದೆ: {1}"),
    "msg_bm_removed": (
        "Bookmark removed from line {0}.",
        "पंक्ति {0} से बुकमार्क हटाया गया।",
        "ಸಾಲು {0} ರಿಂದ ಬುಕ್‌ಮಾರ್ಕ್ ತೆಗೆಯಲಾಗಿದೆ."),
    "msg_bm_none": (
        "There are no bookmarks in this note. Press Control+B to add one.",
        "इस नोट में कोई बुकमार्क नहीं है। जोड़ने के लिए Control+B दबाएँ।",
        "ಈ ಟಿಪ್ಪಣಿಯಲ್ಲಿ ಯಾವುದೇ ಬುಕ್‌ಮಾರ್ಕ್ ಇಲ್ಲ. ಸೇರಿಸಲು Control+B ಒತ್ತಿ."),
    "msg_bm_at": (
        "Bookmark, line {0}: {1}",
        "बुकमार्क, पंक्ति {0}: {1}",
        "ಬುಕ್‌ಮಾರ್ಕ್, ಸಾಲು {0}: {1}"),
    "msg_no_prev_note": (
        "This is the first note in the notebook.",
        "यह नोटबुक का पहला नोट है।",
        "ಇದು ನೋಟ್‌ಬುಕ್‌ನ ಮೊದಲ ಟಿಪ್ಪಣಿ."),
    "msg_no_next_note": (
        "This is the last note in the notebook.",
        "यह नोटबुक का आखिरी नोट है।",
        "ಇದು ನೋಟ್‌ಬುಕ್‌ನ ಕೊನೆಯ ಟಿಪ್ಪಣಿ."),

    "set_reading_default": (
        "Open notes in reading mode (read-only, &O)",
        "नोट पढ़ने की स्थिति में खोलें (केवल पढ़ना) (&O)",
        "ಟಿಪ್ಪಣಿಗಳನ್ನು ಓದುವ ಮೋಡ್‌ನಲ್ಲಿ ತೆರೆಯಿರಿ (ಓದಲು ಮಾತ್ರ) (&O)"),
    "set_note_windows": (
        "Open each note in a &window of its own (instead of a tab in the main window)",
        "हर नोट अलग विंडो में खोलें (मुख्य विंडो के टैब की जगह) (&W)",
        "ಪ್ರತಿ ಟಿಪ್ಪಣಿಯನ್ನು ಬೇರೆ ವಿಂಡೋದಲ್ಲಿ ತೆರೆಯಿರಿ (ಮುಖ್ಯ ವಿಂಡೋದ ಟ್ಯಾಬ್ ಬದಲು) (&W)"),
    "msg_only_open_note": (
        "This is the only open note.",
        "यही एकमात्र खुला नोट है।",
        "ಇದೊಂದೇ ತೆರೆದಿರುವ ಟಿಪ್ಪಣಿ."),
    "msg_no_open_note": (
        "No note is open.",
        "कोई नोट खुला नहीं है।",
        "ಯಾವ ಟಿಪ್ಪಣಿಯೂ ತೆರೆದಿಲ್ಲ."),
    "msg_settings_next_start": (
        "Settings saved. The notes stay open; the new settings apply when the program starts next time.",
        "सेटिंग्स सहेजी गईं। नोट खुले रहेंगे; नई सेटिंग्स प्रोग्राम अगली बार शुरू होने पर लागू होंगी।",
        "ಸೆಟ್ಟಿಂಗ್ಸ್ ಉಳಿಸಲಾಗಿದೆ. ಟಿಪ್ಪಣಿಗಳು ತೆರೆದೇ ಇರುತ್ತವೆ; ಹೊಸ ಸೆಟ್ಟಿಂಗ್ಸ್ ಮುಂದಿನ ಬಾರಿ ಪ್ರೋಗ್ರಾಂ ಶುರುವಾದಾಗ ಅನ್ವಯಿಸುತ್ತವೆ."),
    "set_volume": ("Sound &volume (10 to 100):", "ध्वनि की तीव्रता (10 से 100) (&V):", "ಶಬ್ದದ ಗಟ್ಟಿತನ (10 ರಿಂದ 100) (&V):"),
    "snd_autosave": ("Automatic saving (very soft)", "अपने आप सहेजना (बहुत धीमी)", "ತಾನಾಗಿ ಉಳಿಸುವುದು (ಬಹಳ ಮೃದು)"),
    "snd_wrap": ("Search or bookmark wrapped around", "खोज या बुकमार्क फिर शुरू से हुआ", "ಹುಡುಕಾಟ ಅಥವಾ ಬುಕ್‌ಮಾರ್ಕ್ ಮತ್ತೆ ಆರಂಭದಿಂದ ಶುರುವಾಯಿತು"),
    "snd_bookmark": ("Bookmark added or removed, reading mode", "बुकमार्क जुड़ा या हटा, पढ़ने की स्थिति", "ಬುಕ್‌ಮಾರ್ಕ್ ಸೇರಿಸಿದ್ದು ಅಥವಾ ತೆಗೆದದ್ದು, ಓದುವ ಮೋಡ್"),
    "snd_loaded": ("Large note finished loading", "बड़ा नोट लोड हो गया", "ದೊಡ್ಡ ಟಿಪ್ಪಣಿ ಲೋಡ್ ಆಯಿತು"),
    "snd_error": ("Something did not work", "कुछ काम नहीं किया", "ಏನೋ ಕೆಲಸ ಮಾಡಲಿಲ್ಲ"),

    # ---------------- new in 2.0: note menu and ready-made searches ----------------
    "mn_save": (
        "&Save",
        "सहेजें (&S)",
        "ಉಳಿಸಿ (&S)"),
    "mn_done": (
        "Save and &done",
        "सहेजें और पूरा करें (&D)",
        "ಉಳಿಸಿ ಮತ್ತು ಮುಗಿಸಿ (&D)"),
    "mn_close": (
        "&Close",
        "बंद करें (&C)",
        "ಮುಚ್ಚಿ (&C)"),
    "mn_edit": (
        "&Edit",
        "संपादन (&E)",
        "ತಿದ್ದುಪಡಿ (&E)"),
    "mn_search": (
        "Se&arch",
        "खोज (&A)",
        "ಹುಡುಕಾಟ (&A)"),
    "mn_bookmarks": (
        "&Bookmarks",
        "बुकमार्क (&B)",
        "ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳು (&B)"),
    "mn_go": (
        "&Go to",
        "जाएँ (&G)",
        "ಹೋಗಿ (&G)"),
    "mn_view": (
        "&View",
        "दृश्य (&V)",
        "ನೋಟ (&V)"),
    "mn_undo": (
        "&Undo",
        "वापस करें (&U)",
        "ಹಿಂದೆ ತನ್ನಿ (&U)"),
    "mn_redo": (
        "&Redo",
        "फिर से करें (&R)",
        "ಮತ್ತೆ ಮಾಡಿ (&R)"),
    "mn_delete_line": (
        "D&elete current line",
        "मौजूदा पंक्ति हटाएँ (&E)",
        "ಈಗಿನ ಸಾಲು ಅಳಿಸಿ (&E)"),
    "mn_line_up": (
        "Move l&ine up",
        "पंक्ति ऊपर ले जाएँ (&I)",
        "ಸಾಲನ್ನು ಮೇಲೆ ಸರಿಸಿ (&I)"),
    "mn_line_down": (
        "Move line do&wn",
        "पंक्ति नीचे ले जाएँ (&W)",
        "ಸಾಲನ್ನು ಕೆಳಗೆ ಸರಿಸಿ (&W)"),
    "msg_line_deleted": (
        "Line deleted. Now on: {0}",
        "पंक्ति हटाई गई। अब: {0}",
        "ಸಾಲು ಅಳಿಸಲಾಗಿದೆ. ಈಗ: {0}"),
    "msg_line_moved_up": (
        "Moved up: {0}",
        "ऊपर ले जाया गया: {0}",
        "ಮೇಲೆ ಸರಿಸಲಾಗಿದೆ: {0}"),
    "msg_line_moved_down": (
        "Moved down: {0}",
        "नीचे ले जाया गया: {0}",
        "ಕೆಳಗೆ ಸರಿಸಲಾಗಿದೆ: {0}"),
    "msg_first_line": (
        "This is the first line.",
        "यह पहली पंक्ति है।",
        "ಇದು ಮೊದಲ ಸಾಲು."),
    "msg_last_line": (
        "This is the last line.",
        "यह आख़िरी पंक्ति है।",
        "ಇದು ಕೊನೆಯ ಸಾಲು."),
    "msg_nothing_to_reopen": (
        "No closed note to open again.",
        "फिर खोलने के लिए कोई बंद नोट नहीं है।",
        "ಮತ್ತೆ ತೆರೆಯಲು ಯಾವ ಮುಚ್ಚಿದ ಟಿಪ್ಪಣಿಯೂ ಇಲ್ಲ."),
    # menus of the Applications key, Shift+F10 and the right click
    "cx_choose": ("C&hoose This One", "इसे चुनें (&H)", "ಇದನ್ನು ಆರಿಸಿ (&H)"),
    "cx_copy_line": ("Copy This &Line", "यह पंक्ति कॉपी करें (&L)", "ಈ ಸಾಲನ್ನು ನಕಲಿಸಿ (&L)"),
    "cx_copy_lines": ("Copy &All the Lines", "सभी पंक्तियाँ कॉपी करें (&A)", "ಎಲ್ಲ ಸಾಲುಗಳನ್ನು ನಕಲಿಸಿ (&A)"),
    "cx_copy_text": ("Copy All the &Text", "पूरा पाठ कॉपी करें (&T)", "ಎಲ್ಲ ಪಠ್ಯವನ್ನು ನಕಲಿಸಿ (&T)"),
    "cx_notebook": ("Note&book", "नोटबुक (&B)", "ನೋಟ್‌ಬುಕ್ (&B)"),
    "cx_tick": ("T&ick", "चिह्न लगाएँ (&I)", "ಗುರುತು ಹಾಕಿ (&I)"),
    "cx_untick": ("Unt&ick", "चिह्न हटाएँ (&I)", "ಗುರುತು ತೆಗೆಯಿರಿ (&I)"),
    "mn_cut": (
        "Cu&t",
        "काटें (&T)",
        "ಕತ್ತರಿಸಿ (&T)"),
    "mn_copy": (
        "&Copy",
        "कॉपी करें (&C)",
        "ನಕಲಿಸಿ (&C)"),
    "mn_paste": (
        "&Paste",
        "चिपकाएँ (&P)",
        "ಅಂಟಿಸಿ (&P)"),
    "mn_select_all": (
        "Select &all",
        "सब चुनें (&A)",
        "ಎಲ್ಲವನ್ನೂ ಆರಿಸಿ (&A)"),
    "mn_copy_line": (
        "Copy current &line",
        "मौजूदा पंक्ति कॉपी करें (&L)",
        "ಈಗಿನ ಸಾಲು ನಕಲಿಸಿ (&L)"),
    "mn_copy_note": (
        "Copy whole &note",
        "पूरा नोट कॉपी करें (&N)",
        "ಇಡೀ ಟಿಪ್ಪಣಿ ನಕಲಿಸಿ (&N)"),
    "mn_ins_date": (
        "Insert &date",
        "तारीख़ डालें (&D)",
        "ದಿನಾಂಕ ಸೇರಿಸಿ (&D)"),
    "mn_ins_datetime": (
        "Insert date and ti&me",
        "तारीख़ और समय डालें (&M)",
        "ದಿನಾಂಕ ಮತ್ತು ಸಮಯ ಸೇರಿಸಿ (&M)"),
    "mn_find": (
        "&Find...",
        "खोजें… (&F)",
        "ಹುಡುಕಿ… (&F)"),
    "mn_find_next": (
        "Find &next",
        "अगला खोजें (&N)",
        "ಮುಂದಿನದನ್ನು ಹುಡುಕಿ (&N)"),
    "mn_find_prev": (
        "Find &previous",
        "पिछला खोजें (&P)",
        "ಹಿಂದಿನದನ್ನು ಹುಡುಕಿ (&P)"),
    "mn_find_all": (
        "&List all matches",
        "सभी मिलान की सूची (&L)",
        "ಎಲ್ಲಾ ಹೊಂದಾಣಿಕೆಗಳ ಪಟ್ಟಿ (&L)"),
    "mn_replace": (
        "&Replace...",
        "बदलें… (&R)",
        "ಬದಲಿಸಿ… (&R)"),
    "mn_goto": (
        "&Go to line...",
        "पंक्ति पर जाएँ… (&G)",
        "ಸಾಲಿಗೆ ಹೋಗಿ… (&G)"),
    "mn_bm_toggle": (
        "&Add or remove bookmark",
        "बुकमार्क जोड़ें या हटाएँ (&A)",
        "ಬುಕ್‌ಮಾರ್ಕ್ ಸೇರಿಸಿ ಅಥವಾ ತೆಗೆಯಿರಿ (&A)"),
    "mn_bm_next": (
        "&Next bookmark",
        "अगला बुकमार्क (&N)",
        "ಮುಂದಿನ ಬುಕ್‌ಮಾರ್ಕ್ (&N)"),
    "mn_bm_prev": (
        "&Previous bookmark",
        "पिछला बुकमार्क (&P)",
        "ಹಿಂದಿನ ಬುಕ್‌ಮಾರ್ಕ್ (&P)"),
    "mn_bm_list": (
        "&List bookmarks",
        "बुकमार्क की सूची (&L)",
        "ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳ ಪಟ್ಟಿ (&L)"),
    "mn_prev_note": (
        "&Previous note",
        "पिछला नोट (&P)",
        "ಹಿಂದಿನ ಟಿಪ್ಪಣಿ (&P)"),
    "mn_next_note": (
        "&Next note",
        "अगला नोट (&N)",
        "ಮುಂದಿನ ಟಿಪ್ಪಣಿ (&N)"),
    "mn_reading": (
        "&Reading mode",
        "पढ़ने की स्थिति (&R)",
        "ಓದುವ ಮೋಡ್ (&R)"),
    "mn_where": (
        "&Where am I",
        "मैं कहाँ हूँ (&W)",
        "ನಾನು ಎಲ್ಲಿದ್ದೇನೆ (&W)"),
    "btn_patterns": (
        "Special &types of search...",
        "विशेष प्रकार की खोज… (&T)",
        "ವಿಶೇಷ ರೀತಿಯ ಹುಡುಕಾಟ… (&T)"),
    "find_kind": (
        "Search type: {0}",
        "खोज का प्रकार: {0}",
        "ಹುಡುಕಾಟದ ಬಗೆ: {0}"),
    "msg_pattern_chosen": (
        "Search type: {0}",
        "खोज का प्रकार: {0}",
        "ಹುಡುಕಾಟದ ಬಗೆ: {0}"),
    "btn_clear_history": (
        "C&lear search history",
        "खोज का इतिहास मिटाएँ (&L)",
        "ಹುಡುಕಾಟದ ಇತಿಹಾಸ ಅಳಿಸಿ (&L)"),
    "ask_clear_history": (
        "Remove all earlier searches from the list?",
        "सूची से सभी पिछली खोजें हटाएँ?",
        "ಪಟ್ಟಿಯಿಂದ ಹಿಂದಿನ ಎಲ್ಲಾ ಹುಡುಕಾಟಗಳನ್ನು ತೆಗೆಯಬೇಕೆ?"),
    "msg_history_cleared": (
        "Search history cleared.",
        "खोज का इतिहास मिटा दिया गया।",
        "ಹುಡುಕಾಟದ ಇತಿಹಾಸ ಅಳಿಸಲಾಗಿದೆ."),
    "cm_notepad": (
        "Open with &Notepad",
        "नोटपैड में खोलें (&N)",
        "ನೋಟ್‌ಪ್ಯಾಡ್‌ನಲ್ಲಿ ತೆರೆಯಿರಿ (&N)"),
    "cm_wordpad": (
        "Open with &WordPad",
        "वर्डपैड में खोलें (&W)",
        "ವರ್ಡ್‌ಪ್ಯಾಡ್‌ನಲ್ಲಿ ತೆರೆಯಿರಿ (&W)"),
    "cm_default": (
        "Open with the &default program",
        "डिफ़ॉल्ट प्रोग्राम में खोलें (&D)",
        "ಡಿಫಾಲ್ಟ್ ಪ್ರೋಗ್ರಾಂನಲ್ಲಿ ತೆರೆಯಿರಿ (&D)"),
    "cm_open_with": (
        "Open &with... (choose a program)",
        "इसमें खोलें… (प्रोग्राम चुनें) (&H)",
        "ಇದರಲ್ಲಿ ತೆರೆಯಿರಿ… (ಪ್ರೋಗ್ರಾಂ ಆರಿಸಿ) (&H)"),
    "cm_show_folder": (
        "Show in &folder",
        "फ़ोल्डर में दिखाएँ (&F)",
        "ಫೋಲ್ಡರ್‌ನಲ್ಲಿ ತೋರಿಸಿ (&F)"),
    "cm_open_nb_folder": (
        "Open notebook &folder",
        "नोटबुक फ़ोल्डर खोलें (&F)",
        "ನೋಟ್‌ಬುಕ್ ಫೋಲ್ಡರ್ ತೆರೆಯಿರಿ (&F)"),
    "cm_copy_path": (
        "Copy &path",
        "पथ कॉपी करें (&P)",
        "ದಾರಿಯನ್ನು ನಕಲಿಸಿ (&P)"),
    "prog_notepad": ("Notepad", "नोटपैड", "ನೋಟ್‌ಪ್ಯಾಡ್"),
    "prog_wordpad": ("WordPad", "वर्डपैड", "ವರ್ಡ್‌ಪ್ಯಾಡ್"),
    "prog_default": ("the default program", "डिफ़ॉल्ट प्रोग्राम", "ಡಿಫಾಲ್ಟ್ ಪ್ರೋಗ್ರಾಂ"),
    "msg_opened_in": (
        "{0} opened in {1}.",
        "{0} {1} में खुला।",
        "{0} ಅನ್ನು {1} ನಲ್ಲಿ ತೆರೆಯಲಾಗಿದೆ."),
    "msg_choose_program": (
        "Choose the program to open the note with.",
        "नोट खोलने के लिए प्रोग्राम चुनें।",
        "ಟಿಪ್ಪಣಿಯನ್ನು ತೆರೆಯಲು ಪ್ರೋಗ್ರಾಂ ಆರಿಸಿ."),
    "msg_path_copied": (
        "Path copied: {0}",
        "पथ कॉपी हुआ: {0}",
        "ದಾರಿ ನಕಲಾಗಿದೆ: {0}"),
    "find_mode": (
        "Search &mode:",
        "खोज का तरीका (&M):",
        "ಹುಡುಕುವ ವಿಧಾನ (&M):"),
    "mode_normal": (
        "Normal text",
        "सामान्य पाठ",
        "ಸಾಮಾನ್ಯ ಪಠ್ಯ"),
    "mode_regex": (
        "Regular expression",
        "रेगुलर एक्सप्रेशन",
        "ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್"),
    "msg_mode": (
        "Search mode: {0}",
        "खोज का तरीका: {0}",
        "ಹುಡುಕುವ ವಿಧಾನ: {0}"),
    "btn_insert_pattern": (
        "&Insert pattern...",
        "पैटर्न डालें… (&I)",
        "ಪ್ಯಾಟರ್ನ್ ಸೇರಿಸಿ… (&I)"),
    "mn_insert_regex": (
        "Insert &regular expression",
        "रेगुलर एक्सप्रेशन डालें (&R)",
        "ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್ ಸೇರಿಸಿ (&R)"),
    "pc_basic": (
        "Building blocks",
        "मूल हिस्से",
        "ಮೂಲ ತುಣುಕುಗಳು"),
    "pt_any_char": (
        "Any one character",
        "कोई भी एक अक्षर",
        "ಯಾವುದಾದರೂ ಒಂದು ಅಕ್ಷರ"),
    "pt_digit": (
        "Any digit",
        "कोई भी अंक",
        "ಯಾವುದಾದರೂ ಅಂಕಿ"),
    "pt_word_letter": (
        "Any letter of a word (any language)",
        "शब्द का कोई भी अक्षर (किसी भी भाषा का)",
        "ಪದದ ಯಾವುದಾದರೂ ಅಕ್ಷರ (ಯಾವುದೇ ಭಾಷೆ)"),
    "pt_space": (
        "A space or tab",
        "खाली जगह या टैब",
        "ಖಾಲಿ ಜಾಗ ಅಥವಾ ಟ್ಯಾಬ್"),
    "pt_one_or_more": (
        "One or more of the previous",
        "पिछला एक या अधिक बार",
        "ಹಿಂದಿನದು ಒಂದು ಅಥವಾ ಹೆಚ್ಚು ಬಾರಿ"),
    "pt_zero_or_more": (
        "None or more of the previous",
        "पिछला शून्य या अधिक बार",
        "ಹಿಂದಿನದು ಇಲ್ಲದೆಯೂ ಅಥವಾ ಹಲವು ಬಾರಿ"),
    "pt_optional": (
        "The previous may be missing",
        "पिछला हो या न हो",
        "ಹಿಂದಿನದು ಇರಬಹುದು ಅಥವಾ ಇಲ್ಲದಿರಬಹುದು"),
    "pt_any_text": (
        "Any text in between (on one line)",
        "बीच में कोई भी पाठ (एक पंक्ति में)",
        "ನಡುವೆ ಯಾವುದೇ ಪಠ್ಯ (ಒಂದೇ ಸಾಲಿನಲ್ಲಿ)"),
    "pt_line_start": (
        "Start of a line",
        "पंक्ति की शुरुआत",
        "ಸಾಲಿನ ಆರಂಭ"),
    "pt_line_end": (
        "End of a line",
        "पंक्ति का अंत",
        "ಸಾಲಿನ ಕೊನೆ"),
    "pt_or": (
        "Or",
        "या",
        "ಅಥವಾ"),
    "pt_group": (
        "Brackets around the selected text (group)",
        "चुने हुए पाठ के चारों ओर कोष्ठक (समूह)",
        "ಆರಿಸಿದ ಪಠ್ಯದ ಸುತ್ತ ಆವರಣ (ಗುಂಪು)"),
    "msg_pattern_inserted": (
        "Added to your expression: {0}",
        "आपके एक्सप्रेशन में जोड़ा गया: {0}",
        "ನಿಮ್ಮ ಎಕ್ಸ್‌ಪ್ರೆಶನ್‌ಗೆ ಸೇರಿಸಲಾಗಿದೆ: {0}"),
    "pt_normal": (
        "Normal text",
        "सामान्य पाठ",
        "ಸಾಮಾನ್ಯ ಪಠ್ಯ"),
    "pt_custom": (
        "My own regular expression (advanced)",
        "मेरा अपना रेगुलर एक्सप्रेशन (उन्नत)",
        "ನನ್ನದೇ ರೆಗ್ಯುಲರ್ ಎಕ್ಸ್‌ಪ್ರೆಶನ್ (ಮುಂದುವರಿದ)"),
    "pc_numbers": (
        "Numbers",
        "संख्याएँ",
        "ಸಂಖ್ಯೆಗಳು"),
    "pc_dates": (
        "Dates and times",
        "तारीख़ें और समय",
        "ದಿನಾಂಕಗಳು ಮತ್ತು ಸಮಯ"),
    "pc_contacts": (
        "Emails, links and phone numbers",
        "ईमेल, लिंक और फ़ोन नंबर",
        "ಇಮೇಲ್, ಲಿಂಕ್ ಮತ್ತು ಫೋನ್ ಸಂಖ್ಯೆಗಳು"),
    "pc_lines": (
        "Lines and spaces",
        "पंक्तियाँ और खाली स्थान",
        "ಸಾಲುಗಳು ಮತ್ತು ಖಾಲಿ ಜಾಗ"),
    "pc_words": (
        "Words and scripts",
        "शब्द और लिपियाँ",
        "ಪದಗಳು ಮತ್ತು ಲಿಪಿಗಳು"),
    "pc_typed": (
        "Lines and words by what I type",
        "मेरे लिखे अनुसार पंक्तियाँ और शब्द",
        "ನಾನು ಟೈಪ್ ಮಾಡಿದ ಪ್ರಕಾರ ಸಾಲು ಮತ್ತು ಪದಗಳು"),
    "pt_number": (
        "Any whole number",
        "कोई भी पूर्ण संख्या",
        "ಯಾವುದೇ ಪೂರ್ಣ ಸಂಖ್ಯೆ"),
    "pt_decimal": (
        "Decimal number, like 12.5",
        "दशमलव संख्या, जैसे 12.5",
        "ದಶಮಾಂಶ ಸಂಖ್ಯೆ, ಉದಾಹರಣೆಗೆ 12.5"),
    "pt_year": (
        "Year, like 2026",
        "वर्ष, जैसे 2026",
        "ವರ್ಷ, ಉದಾಹರಣೆಗೆ 2026"),
    "pt_amount": (
        "Money amount, like Rs. 500",
        "रकम, जैसे Rs. 500",
        "ಹಣದ ಮೊತ್ತ, ಉದಾಹರಣೆಗೆ Rs. 500"),
    "pt_percent": (
        "Percentage, like 45%",
        "प्रतिशत, जैसे 45%",
        "ಶೇಕಡಾ, ಉದಾಹರಣೆಗೆ 45%"),
    "pt_date_slash": (
        "Date, like 14/11/2026 or 14-11-26",
        "तारीख़, जैसे 14/11/2026 या 14-11-26",
        "ದಿನಾಂಕ, ಉದಾಹರಣೆಗೆ 14/11/2026 ಅಥವಾ 14-11-26"),
    "pt_date_iso": (
        "Date, like 2026-11-14",
        "तारीख़, जैसे 2026-11-14",
        "ದಿನಾಂಕ, ಉದಾಹರಣೆಗೆ 2026-11-14"),
    "pt_time": (
        "Time, like 9:30 or 6:45 PM",
        "समय, जैसे 9:30 या 6:45 PM",
        "ಸಮಯ, ಉದಾಹರಣೆಗೆ 9:30 ಅಥವಾ 6:45 PM"),
    "pt_month": (
        "Month name in English, like March",
        "अंग्रेज़ी में महीने का नाम, जैसे March",
        "ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ತಿಂಗಳ ಹೆಸರು, ಉದಾಹರಣೆಗೆ March"),
    "pt_email": (
        "Email address",
        "ईमेल पता",
        "ಇಮೇಲ್ ವಿಳಾಸ"),
    "pt_web": (
        "Web link",
        "वेब लिंक",
        "ವೆಬ್ ಲಿಂಕ್"),
    "pt_phone": (
        "Phone number",
        "फ़ोन नंबर",
        "ಫೋನ್ ಸಂಖ್ಯೆ"),
    "pt_blank_line": (
        "Blank lines",
        "खाली पंक्तियाँ",
        "ಖಾಲಿ ಸಾಲುಗಳು"),
    "pt_long_line": (
        "Very long lines (200 characters or more)",
        "बहुत लंबी पंक्तियाँ (200 अक्षर या अधिक)",
        "ಬಹಳ ಉದ್ದದ ಸಾಲುಗಳು (200 ಅಕ್ಷರ ಅಥವಾ ಹೆಚ್ಚು)"),
    "pt_numbered_line": (
        "Numbered lines, like 1. or 2)",
        "क्रमांकित पंक्तियाँ, जैसे 1. या 2)",
        "ಸಂಖ್ಯೆ ಇರುವ ಸಾಲುಗಳು, ಉದಾಹರಣೆಗೆ 1. ಅಥವಾ 2)"),
    "pt_extra_spaces": (
        "Two or more spaces in a row",
        "लगातार दो या अधिक खाली स्थान",
        "ಸತತ ಎರಡು ಅಥವಾ ಹೆಚ್ಚು ಖಾಲಿ ಜಾಗಗಳು"),
    "pt_trailing": (
        "Spaces at the end of a line",
        "पंक्ति के अंत में खाली स्थान",
        "ಸಾಲಿನ ಕೊನೆಯಲ್ಲಿ ಖಾಲಿ ಜಾಗ"),
    "pt_tab": (
        "Tab characters",
        "टैब अक्षर",
        "ಟ್ಯಾಬ್ ಅಕ್ಷರಗಳು"),
    "pt_kannada": (
        "Kannada words",
        "कन्नड़ शब्द",
        "ಕನ್ನಡ ಪದಗಳು"),
    "pt_hindi": (
        "Hindi (Devanagari) words",
        "हिन्दी (देवनागरी) शब्द",
        "ಹಿಂದಿ (ದೇವನಾಗರಿ) ಪದಗಳು"),
    "pt_english": (
        "English words",
        "अंग्रेज़ी शब्द",
        "ಇಂಗ್ಲಿಷ್ ಪದಗಳು"),
    "pt_caps": (
        "English words in capital letters",
        "बड़े अक्षरों में अंग्रेज़ी शब्द",
        "ದೊಡ್ಡ ಅಕ್ಷರಗಳಲ್ಲಿರುವ ಇಂಗ್ಲಿಷ್ ಪದಗಳು"),
    "pt_repeated": (
        "Repeated word, like the the",
        "दोहराया हुआ शब्द, जैसे the the",
        "ಪುನರಾವರ್ತಿತ ಪದ, ಉದಾಹರಣೆಗೆ the the"),
    "pt_lines_start": (
        "Lines that start with...",
        "जो पंक्तियाँ इससे शुरू हों…",
        "ಇದರಿಂದ ಶುರುವಾಗುವ ಸಾಲುಗಳು…"),
    "pt_lines_end": (
        "Lines that end with...",
        "जो पंक्तियाँ इससे खत्म हों…",
        "ಇದರಿಂದ ಕೊನೆಗೊಳ್ಳುವ ಸಾಲುಗಳು…"),
    "pt_any_of": (
        "Any of several words...",
        "कई शब्दों में से कोई भी…",
        "ಹಲವು ಪದಗಳಲ್ಲಿ ಯಾವುದಾದರೂ…"),
    "pt_words_start": (
        "Words that start with...",
        "जो शब्द इससे शुरू हों…",
        "ಇದರಿಂದ ಶುರುವಾಗುವ ಪದಗಳು…"),
    "pt_words_end": (
        "Words that end with...",
        "जो शब्द इससे खत्म हों…",
        "ಇದರಿಂದ ಕೊನೆಗೊಳ್ಳುವ ಪದಗಳು…"),
    "pi_lines_start": (
        "Type the text that the lines should start with:",
        "वह पाठ लिखें जिससे पंक्तियाँ शुरू हों:",
        "ಸಾಲುಗಳು ಯಾವ ಪಠ್ಯದಿಂದ ಶುರುವಾಗಬೇಕೋ ಅದನ್ನು ಟೈಪ್ ಮಾಡಿ:"),
    "pi_lines_end": (
        "Type the text that the lines should end with:",
        "वह पाठ लिखें जिससे पंक्तियाँ खत्म हों:",
        "ಸಾಲುಗಳು ಯಾವ ಪಠ್ಯದಿಂದ ಕೊನೆಗೊಳ್ಳಬೇಕೋ ಅದನ್ನು ಟೈಪ್ ಮಾಡಿ:"),
    "pi_any_of": (
        "Type the words, separated by commas:",
        "शब्द लिखें, अल्पविराम से अलग करके:",
        "ಪದಗಳನ್ನು ಅಲ್ಪವಿರಾಮದಿಂದ ಬೇರ್ಪಡಿಸಿ ಟೈಪ್ ಮಾಡಿ:"),
    "pi_words_start": (
        "Type the text that the words should start with:",
        "वह पाठ लिखें जिससे शब्द शुरू हों:",
        "ಪದಗಳು ಯಾವ ಪಠ್ಯದಿಂದ ಶುರುವಾಗಬೇಕೋ ಅದನ್ನು ಟೈಪ್ ಮಾಡಿ:"),
    "pi_words_end": (
        "Type the text that the words should end with:",
        "वह पाठ लिखें जिससे शब्द खत्म हों:",
        "ಪದಗಳು ಯಾವ ಪಠ್ಯದಿಂದ ಕೊನೆಗೊಳ್ಳಬೇಕೋ ಅದನ್ನು ಟೈಪ್ ಮಾಡಿ:"),
}
