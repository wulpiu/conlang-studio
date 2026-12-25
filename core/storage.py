import json
from pathlib import Path
from core.model import Language


class Storage:
    def __init__(self):
        self.path: Path | None = None
        self.lang = Language()
        self.dirty = False      # есть несохранённые изменения
        self._loading = False   # подавление пометки dirty при программной загрузке

    def new(self):
        self.path = None
        self.lang = Language()
        self.dirty = False

    def load(self, path: str | Path) -> bool:
        try:
            p = Path(path)
            with open(p, encoding="utf-8") as f:
                self.lang = Language.from_dict(json.load(f))
            self.path = p
            self.dirty = False
            return True
        except Exception as e:
            print(f"[Storage.load] {e}")
            return False

    def save(self, path: str | Path | None = None) -> bool:
        target = Path(path) if path else self.path
        if not target:
            return False
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "w", encoding="utf-8") as f:
                json.dump(self.lang.to_dict(), f, ensure_ascii=False, indent=2)
            self.path = target
            self.dirty = False
            return True
        except Exception as e:
            print(f"[Storage.save] {e}")
            return False

    def mark_dirty(self):
        if not self._loading:
            self.dirty = True

    def begin_load(self):
        """Подавляет пометку dirty на время программного заполнения виджетов."""
        self._loading = True

    def end_load(self):
        self._loading = False
        self.dirty = False
