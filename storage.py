import json
from pathlib import Path
from kivy.app import App

class FavoritesStore:
    def __init__(self):
        self.path = Path(App.get_running_app().user_data_dir) / "favorites.json"

    def all(self):
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []

    def add(self, item):
        items = self.all()
        identifier = item.get("identifier")
        if identifier and not any(x.get("identifier") == identifier for x in items):
            items.append(item)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    def remove(self, identifier):
        items = [x for x in self.all() if x.get("identifier") != identifier]
        self.path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
