import json
from pathlib import Path

class Repository:
    def __init__(self, path):
        self.root = Path(path).resolve()
        self.metadata_dir = self.root / ".gitlite"

    def initialize(self):
        self.root.mkdir(parents=True, exist_ok=True)

        if self.metadata_dir.exists():
            raise FileExistsError("Git-Lite repository already exists!")

        self.metadata_dir.mkdir()

        self._write_json("commits.json", {})

        self._write_json("branches.json", {"main": None})

        self._write_json("staging.json", [])

        (self.metadata_dir / "HEAD").write_text(
            "main",
            encoding="utf-8"
        )

        print("Git-Lite repository initialized successfully!")

    def _write_json(self, filename, data):
        file_path = self.metadata_dir / filename

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def _read_json(self, filename):
        file_path = self.metadata_dir / filename

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def is_initialized(self):
        return self.metadata_dir.exists()