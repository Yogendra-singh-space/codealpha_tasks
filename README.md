# Language Translator

A simple desktop translator app made with Python and Tkinter. It can translate
text between different languages, copy the translated result, and play the
translation as speech.

---

## Features

- Source and target language selection
- Auto detect option for the source language
- Text translation using `deep-translator`
- Character counter while typing
- Copy translated text to clipboard
- Listen to translated text using text-to-speech
- Swap source and target languages

---

## Requirements

- Python 3.8+
- Internet connection

---

## Setup

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python translator_app.py
```

## How to Use

1. Select the source language or keep it as "Auto Detect".
2. Select the target language.
3. Type or paste text in the input box.
4. Click **Translate**.
5. Use **Copy** to copy the result or **Listen** to hear it.
6. Use the swap button to switch the selected languages.

---

## Troubleshooting

| Problem | Likely Cause / Fix |
|---|---|
| `Translation Error` popup | Usually no internet connection, or the translation service is briefly limiting requests. Wait a few seconds and click Translate again. |
| No sound when clicking Listen | Check your system's default audio output; `pygame` needs an active audio device. On Linux you may need `libsdl2` system packages installed for `pygame` to work correctly. |
| `gTTS` raises a connection error | `gTTS` needs internet access, so make sure you are online. |
| Language not in dropdown | The list in `LANGUAGES` (top of `translator_app.py`) is a curated subset. `deep-translator`'s `GoogleTranslator().get_supported_languages(as_dict=True)` can give you the full list to add more. |
| App window looks slightly different across OSes | Tkinter's `ttk` widgets (like the dropdowns) render using the OS's native theme engine for some elements; colors for custom buttons and cards stay consistent everywhere. |

---

## Project Files

```
trans/
├── translator_app.py
├── requirements.txt
└── README.md
```

---

## Notes

The app uses `deep-translator` for translation and `gTTS` for speech. Both need
an internet connection. If translation or speech does not work, check the
connection and try again after a few seconds.
