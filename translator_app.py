"""
Language Translator - Desktop App

A Tkinter application for translating text between different languages.
It also includes copy-to-clipboard support, a character counter, and
text-to-speech playback for translated text.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
import tempfile

# --- Third-party libraries ---
# pip install deep-translator gtts pyperclip pygame
from deep_translator import GoogleTranslator
import pyperclip
from gtts import gTTS
import pygame


# =========================================================
# THEME / COLOR PALETTE
# =========================================================
COLORS = {
    "bg": "#f0f2f8",
    "card": "#ffffff",
    "primary": "#4361ee",
    "primary_hover": "#3a56d4",
    "primary_dark": "#2f3fb0",
    "secondary": "#6c757d",
    "accent": "#4cc9f0",
    "success": "#2dc653",
    "text": "#1b1f3b",
    "text_light": "#6b7280",
    "border": "#e2e5f1",
    "output_bg": "#eef2ff",
}

FONT_FAMILY = "Segoe UI"


# =========================================================
# LANGUAGE LIST (deep-translator / Google Translate codes)
# =========================================================
LANGUAGES = {
    "Auto Detect": "auto",
    "English": "en",
    "Hindi": "hi",
    "Gujarati": "gu",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Japanese": "ja",
    "Korean": "ko",
    "Chinese (Simplified)": "zh-CN",
    "Chinese (Traditional)": "zh-TW",
    "Arabic": "ar",
    "Bengali": "bn",
    "Punjabi": "pa",
    "Tamil": "ta",
    "Telugu": "te",
    "Marathi": "mr",
    "Urdu": "ur",
    "Turkish": "tr",
    "Dutch": "nl",
    "Greek": "el",
    "Polish": "pl",
    "Thai": "th",
    "Vietnamese": "vi",
    "Indonesian": "id",
}

# Target language box should not include "Auto Detect"
TARGET_LANGUAGES = {k: v for k, v in LANGUAGES.items() if k != "Auto Detect"}


class HoverButton(tk.Button):
    def __init__(self, master, bg, hover_bg, fg="white", **kwargs):
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("bd", 0)
        kwargs.setdefault("cursor", "hand2")
        kwargs.setdefault("font", (FONT_FAMILY, 10, "bold"))
        kwargs.setdefault("padx", 14)
        kwargs.setdefault("pady", 8)

        super().__init__(
            master, bg=bg, fg=fg, activebackground=hover_bg, activeforeground=fg,
            **kwargs
        )
        self._bg = bg
        self._hover_bg = hover_bg
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _event):
        if self["state"] != "disabled":
            self.configure(bg=self._hover_bg)

    def _on_leave(self, _event):
        if self["state"] != "disabled":
            self.configure(bg=self._bg)


class TranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Language Translator")
        self.root.geometry("860x680")
        self.root.minsize(760, 600)
        self.root.configure(bg=COLORS["bg"])

        # For text-to-speech audio playback
        pygame.mixer.init()
        self._temp_audio_file = None

        self._build_ui()

    # -----------------------------------------------------
    # UI CONSTRUCTION
    # -----------------------------------------------------
    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TCombobox",
            font=(FONT_FAMILY, 11),
            padding=6,
            relief="flat",
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", COLORS["card"])],
            background=[("readonly", COLORS["card"])],
            bordercolor=[("focus", COLORS["primary"])],
        )

        # ===== Outer scroll-free container =====
        container = tk.Frame(self.root, bg=COLORS["bg"])
        container.pack(fill="both", expand=True, padx=24, pady=20)

        # ---- Header ----
        header_frame = tk.Frame(container, bg=COLORS["bg"])
        header_frame.pack(fill="x", pady=(0, 18))

        title_lbl = tk.Label(
            header_frame, text="🌐 Language Translator",
            font=(FONT_FAMILY, 22, "bold"), bg=COLORS["bg"], fg=COLORS["text"]
        )
        title_lbl.pack(anchor="w")

        subtitle_lbl = tk.Label(
            header_frame,
            text="Free instant translation \u2022 Text-to-Speech \u2022 Copy in one click",
            font=(FONT_FAMILY, 10), bg=COLORS["bg"], fg=COLORS["text_light"]
        )
        subtitle_lbl.pack(anchor="w", pady=(2, 0))

        # ===== Language selection "card" =====
        lang_card = tk.Frame(container, bg=COLORS["card"], highlightbackground=COLORS["border"],
                              highlightthickness=1, bd=0)
        lang_card.pack(fill="x", pady=(0, 16))
        lang_inner = tk.Frame(lang_card, bg=COLORS["card"])
        lang_inner.pack(fill="x", padx=18, pady=16)

        # Source language
        src_frame = tk.Frame(lang_inner, bg=COLORS["card"])
        src_frame.pack(side="left", expand=True, fill="x")
        tk.Label(
            src_frame, text="SOURCE LANGUAGE", font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card"], fg=COLORS["text_light"]
        ).pack(anchor="w", pady=(0, 4))
        self.source_lang = ttk.Combobox(
            src_frame, values=list(LANGUAGES.keys()), state="readonly",
            font=(FONT_FAMILY, 11)
        )
        self.source_lang.set("Auto Detect")
        self.source_lang.pack(fill="x")

        # Swap button
        swap_btn = HoverButton(
            lang_inner, bg=COLORS["accent"], hover_bg="#3ab4d9", fg="white",
            text="⇄", font=(FONT_FAMILY, 13, "bold"), padx=10, pady=6,
            command=self._swap_languages
        )
        swap_btn.pack(side="left", padx=14, pady=(18, 0))

        # Target language
        tgt_frame = tk.Frame(lang_inner, bg=COLORS["card"])
        tgt_frame.pack(side="left", expand=True, fill="x")
        tk.Label(
            tgt_frame, text="TARGET LANGUAGE", font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card"], fg=COLORS["text_light"]
        ).pack(anchor="w", pady=(0, 4))
        self.target_lang = ttk.Combobox(
            tgt_frame, values=list(TARGET_LANGUAGES.keys()), state="readonly",
            font=(FONT_FAMILY, 11)
        )
        self.target_lang.set("Hindi")
        self.target_lang.pack(fill="x")

        # ===== Input card =====
        input_card = tk.Frame(container, bg=COLORS["card"], highlightbackground=COLORS["border"],
                               highlightthickness=1, bd=0)
        input_card.pack(fill="both", expand=True, pady=(0, 14))
        input_inner = tk.Frame(input_card, bg=COLORS["card"])
        input_inner.pack(fill="both", expand=True, padx=18, pady=14)

        input_header = tk.Frame(input_inner, bg=COLORS["card"])
        input_header.pack(fill="x")
        tk.Label(
            input_header, text="Enter text", font=(FONT_FAMILY, 11, "bold"),
            bg=COLORS["card"], fg=COLORS["text"]
        ).pack(side="left")
        self.char_count_var = tk.StringVar(value="0 characters")
        tk.Label(
            input_header, textvariable=self.char_count_var, font=(FONT_FAMILY, 9),
            bg=COLORS["card"], fg=COLORS["text_light"]
        ).pack(side="right")

        self.input_text = tk.Text(
            input_inner, height=7, wrap="word", font=(FONT_FAMILY, 12),
            relief="flat", bd=0, bg="#fafbff", fg=COLORS["text"],
            insertbackground=COLORS["primary"], padx=10, pady=10
        )
        self.input_text.pack(fill="both", expand=True, pady=(8, 0))
        self.input_text.bind("<KeyRelease>", self._update_char_count)

        # ===== Action buttons row =====
        action_frame = tk.Frame(container, bg=COLORS["bg"])
        action_frame.pack(fill="x", pady=(0, 14))

        self.translate_btn = HoverButton(
            action_frame, bg=COLORS["primary"], hover_bg=COLORS["primary_hover"],
            text="Translate  ➜", font=(FONT_FAMILY, 11, "bold"),
            command=self._on_translate_clicked
        )
        self.translate_btn.pack(side="left")

        clear_btn = HoverButton(
            action_frame, bg=COLORS["secondary"], hover_bg="#5a6168",
            text="Clear", command=self._clear_all
        )
        clear_btn.pack(side="left", padx=10)

        self.status_var = tk.StringVar(value="Ready.")
        status_lbl = tk.Label(
            action_frame, textvariable=self.status_var, font=(FONT_FAMILY, 9, "italic"),
            bg=COLORS["bg"], fg=COLORS["text_light"]
        )
        status_lbl.pack(side="right")

        # ===== Output card =====
        output_card = tk.Frame(container, bg=COLORS["card"], highlightbackground=COLORS["border"],
                                highlightthickness=1, bd=0)
        output_card.pack(fill="both", expand=True)
        output_inner = tk.Frame(output_card, bg=COLORS["card"])
        output_inner.pack(fill="both", expand=True, padx=18, pady=14)

        output_header = tk.Frame(output_inner, bg=COLORS["card"])
        output_header.pack(fill="x")
        tk.Label(
            output_header, text="Translation", font=(FONT_FAMILY, 11, "bold"),
            bg=COLORS["card"], fg=COLORS["text"]
        ).pack(side="left")

        btn_row = tk.Frame(output_header, bg=COLORS["card"])
        btn_row.pack(side="right")

        self.speak_btn = HoverButton(
            btn_row, bg=COLORS["success"], hover_bg="#25a847",
            text="🔊 Listen", font=(FONT_FAMILY, 9, "bold"), padx=10, pady=5,
            command=self._speak_translation
        )
        self.speak_btn.pack(side="right", padx=(8, 0))

        self.copy_btn = HoverButton(
            btn_row, bg=COLORS["primary"], hover_bg=COLORS["primary_hover"],
            text="📋 Copy", font=(FONT_FAMILY, 9, "bold"), padx=10, pady=5,
            command=self._copy_to_clipboard
        )
        self.copy_btn.pack(side="right")

        self.output_text = tk.Text(
            output_inner, height=7, wrap="word", font=(FONT_FAMILY, 12),
            relief="flat", bd=0, bg=COLORS["output_bg"], fg=COLORS["text"],
            padx=10, pady=10
        )
        self.output_text.pack(fill="both", expand=True, pady=(8, 0))
        self.output_text.configure(state="disabled")

    # -----------------------------------------------------
    # HELPERS
    # -----------------------------------------------------
    def _update_char_count(self, _event=None):
        count = len(self.input_text.get("1.0", "end-1c"))
        self.char_count_var.set(f"{count} characters")

    # -----------------------------------------------------
    # EVENT HANDLERS
    # -----------------------------------------------------
    def _on_translate_clicked(self):
        text = self.input_text.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Empty Input", "Please enter some text to translate.")
            return

        target_name = self.target_lang.get()
        source_name = self.source_lang.get()

        if not target_name:
            messagebox.showwarning("Missing Selection", "Please select a target language.")
            return

        target_code = TARGET_LANGUAGES[target_name]
        source_code = "auto" if source_name == "Auto Detect" else LANGUAGES[source_name]

        # Run translation in a background thread so the UI doesn't freeze
        self.translate_btn.configure(state="disabled")
        self.status_var.set("Translating...")
        threading.Thread(
            target=self._do_translation, args=(text, source_code, target_code), daemon=True
        ).start()

    def _do_translation(self, text, source_code, target_code):
        try:
            translator = GoogleTranslator(source=source_code, target=target_code)
            translated_text = translator.translate(text)
            self.root.after(0, self._show_result, translated_text, source_code)
        except Exception as e:
            self.root.after(0, self._show_error, str(e))

    def _show_result(self, translated_text, source_code):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", translated_text)
        self.output_text.configure(state="disabled")

        detected_label = ""
        if source_code == "auto":
            detected_label = " (source auto-detected)"

        self.status_var.set(f"Translation complete.{detected_label}")
        self.translate_btn.configure(state="normal")

    def _show_error(self, error_message):
        self.status_var.set("Error during translation.")
        self.translate_btn.configure(state="normal")
        messagebox.showerror(
            "Translation Error",
            "Could not complete the translation.\n\n"
            "This usually means there's no internet connection, or the free "
            "Google Translate endpoint used by deep-translator is temporarily "
            "rate-limiting requests. Wait a moment and try again.\n\n"
            f"Details: {error_message}"
        )

    def _swap_languages(self):
        src = self.source_lang.get()
        tgt = self.target_lang.get()
        if src == "Auto Detect":
            messagebox.showinfo(
                "Cannot Swap", "Select a specific source language before swapping."
            )
            return
        # Swap dropdown values
        self.source_lang.set(tgt)
        self.target_lang.set(src)
        # Also swap text content
        translated = self.output_text.get("1.0", "end").strip()
        original = self.input_text.get("1.0", "end").strip()
        self.input_text.delete("1.0", "end")
        self.input_text.insert("1.0", translated)
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", original)
        self.output_text.configure(state="disabled")
        self._update_char_count()

    def _clear_all(self):
        self.input_text.delete("1.0", "end")
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.configure(state="disabled")
        self.status_var.set("Ready.")
        self._update_char_count()

    def _copy_to_clipboard(self):
        translated = self.output_text.get("1.0", "end").strip()
        if not translated:
            messagebox.showwarning("Nothing to Copy", "There is no translated text yet.")
            return
        pyperclip.copy(translated)
        self.status_var.set("Translated text copied to clipboard.")

    def _speak_translation(self):
        translated = self.output_text.get("1.0", "end").strip()
        if not translated:
            messagebox.showwarning("Nothing to Play", "There is no translated text yet.")
            return

        target_name = self.target_lang.get()
        lang_code = TARGET_LANGUAGES.get(target_name, "en")
        # gTTS uses simplified codes for some languages (e.g. zh-CN -> zh)
        tts_lang_code = lang_code.split("-")[0]

        self.speak_btn.configure(state="disabled")
        self.status_var.set("Generating speech...")
        threading.Thread(
            target=self._do_tts, args=(translated, tts_lang_code), daemon=True
        ).start()

    def _do_tts(self, text, lang_code):
        try:
            tts = gTTS(text=text, lang=lang_code)

            # Clean up any previous temp file
            if self._temp_audio_file and os.path.exists(self._temp_audio_file):
                try:
                    os.remove(self._temp_audio_file)
                except OSError:
                    pass

            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
            tmp.close()
            tts.save(tmp.name)
            self._temp_audio_file = tmp.name

            pygame.mixer.music.load(tmp.name)
            pygame.mixer.music.play()

            self.root.after(0, lambda: self.status_var.set("Playing audio..."))
        except Exception as e:
            self.root.after(0, self._show_tts_error, str(e))
        finally:
            self.root.after(0, lambda: self.speak_btn.configure(state="normal"))

    def _show_tts_error(self, error_message):
        messagebox.showerror(
            "Text-to-Speech Error",
            f"Could not generate or play speech.\n\nDetails: {error_message}"
        )

    def on_close(self):
        """Clean up temp audio file and pygame mixer on exit."""
        try:
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        except Exception:
            pass
        if self._temp_audio_file and os.path.exists(self._temp_audio_file):
            try:
                os.remove(self._temp_audio_file)
            except OSError:
                pass
        self.root.destroy()


def main():
    root = tk.Tk()
    app = TranslatorApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
