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
    
    def add_file(self, file_path):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        file_path = Path(file_path).resolve()

        try:
            relative_path = file_path.relative_to(self.root)
        except ValueError:
            raise ValueError("File is outside the repository!")

        if not file_path.is_file():
            raise FileNotFoundError("File does not exist!")

        content = file_path.read_text(encoding="utf-8")

        staging = self._read_json("staging.json")

        relative_path = relative_path.as_posix()

        if relative_path not in staging:
            staging.append(relative_path)

        self._write_json("staging.json", staging)

        print(f"File staged: {relative_path}")

    def get_staged_files(self):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        return self._read_json("staging.json")

    def unstage_file(self, file_path):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        file_path = Path(file_path)

        if file_path.is_absolute():
            try:
                file_path = file_path.resolve().relative_to(self.root)
            except ValueError:
                raise ValueError("File is outside the repository!")

        relative_path = file_path.as_posix()

        staging = self._read_json("staging.json")

        if relative_path in staging:
            staging.remove(relative_path)
            self._write_json("staging.json", staging)
            print(f"File unstaged: {relative_path}")
        else:
            print("File is not staged.")