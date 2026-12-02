import json
import os

class Translator:
    def __init__(self, default_lang="ar"):
        self.lang = default_lang
        self.translations = {}
        self.load_language(self.lang)

    def load_language(self, lang_code):
        self.lang = lang_code
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        file_path = os.path.join(base_dir, "locales", f"{lang_code}.json")
        with open(file_path, "r", encoding="utf-8") as f:
            self.translations = json.load(f)

    def t(self, key):
        return self.translations.get(key, key)

    def toggle_language(self):
        new_lang = "en" if self.lang == "ar" else "ar"
        self.load_language(new_lang)
        return new_lang

    @property
    def is_rtl(self):
        return self.lang == "ar"
