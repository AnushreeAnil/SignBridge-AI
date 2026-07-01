import json
from pathlib import Path


class SignLibrary:
    def __init__(self, data_path=None):
        default_path = Path(__file__).resolve().parents[1] / "data" / "sign_library.json"
        self.data_path = Path(data_path or default_path)
        with self.data_path.open("r", encoding="utf-8") as handle:
            self.entries = json.load(handle)

    def get_all(self):
        return [
            {
                "letter": letter,
                "description": details.get("description", ""),
                "practice": details.get("practice", ""),
                "image": details.get("image", ""),
            }
            for letter, details in sorted(self.entries.items())
        ]

    def get_letter(self, letter):
        return self.entries.get(letter.upper(), {})
