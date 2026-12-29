import json
import time

from pathlib import Path

from src.core.hash import hash_content
from src.core.commit import FileEntry, Commit, make_commit_id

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
        
        (self.metadata_dir / "objects").mkdir()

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
    
    def create_commit(self, message):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        if not message.strip():
            raise ValueError("Commit message cannot be empty!")

        staging = self._read_json("staging.json")

        if not staging:
            raise ValueError("Nothing to commit!")

        commits = self._read_json("commits.json")
        branches = self._read_json("branches.json")

        branch = (self.metadata_dir / "HEAD").read_text(
            encoding="utf-8"
        ).strip()

        parent_id = branches[branch] or ""

        snapshot = {}

        if parent_id:
            parent = commits[parent_id]

            for entry in parent["snapshot"]:
                snapshot[entry["path"]] = entry["content_id"]

        for relative_path in staging:
            file_path = self.root / relative_path

            if not file_path.is_file():
                raise FileNotFoundError(
                    f"Staged file no longer exists: {relative_path}"
                )

            content = file_path.read_text(encoding="utf-8")
            content_id = hash_content(content)

            object_path = self.metadata_dir / "objects" / content_id

            object_path.write_text(content, encoding="utf-8")

            snapshot[relative_path] = content_id

        file_entries = [
            FileEntry(path, content_id)
            for path, content_id in snapshot.items()
        ]

        timestamp = int(time.time())

        commit_id = make_commit_id(
            message,
            timestamp,
            parent_id,
            file_entries
        )

        new_commit = Commit(
            id=commit_id,
            message=message,
            timestamp=timestamp,
            parent_id=parent_id,
            snapshot=file_entries
        )

        commits[commit_id] = {
            "id": new_commit.id,
            "message": new_commit.message,
            "timestamp": new_commit.timestamp,
            "parent_id": new_commit.parent_id,
            "snapshot": [
                {
                    "path": entry.path,
                    "content_id": entry.content_id
                }
                for entry in new_commit.snapshot
            ]
        }

        branches[branch] = commit_id

        self._write_json("commits.json", commits)
        self._write_json("branches.json", branches)
        self._write_json("staging.json", [])

        print("Commit created successfully!")
        print("Commit ID:", commit_id)

        return new_commit

    
    def status(self):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        staging = self._read_json("staging.json")
        commits = self._read_json("commits.json")
        branches = self._read_json("branches.json")

        branch = (self.metadata_dir / "HEAD").read_text(
            encoding="utf-8"
        ).strip()

        latest_commit = branches[branch]

        tracked = {}

        if latest_commit:
            for entry in commits[latest_commit]["snapshot"]:
                tracked[entry["path"]] = entry["content_id"]

        staged = []
        modified = []
        untracked = []
        deleted = []

        for path in staging:
            if (self.root / path).is_file():
                staged.append(path)
            else:
                deleted.append(path)

        for file_path in self.root.rglob("*"):

            if not file_path.is_file():
                continue

            if self.metadata_dir in file_path.parents:
                continue

            relative_path = file_path.relative_to(
                self.root
            ).as_posix()

            if relative_path in staging:
                continue

            content = file_path.read_text(encoding="utf-8")
            current_hash = hash_content(content)

            if relative_path not in tracked:
                untracked.append(relative_path)

            elif current_hash != tracked[relative_path]:
                modified.append(relative_path)

        for path in tracked:
            if not (self.root / path).is_file():
                if path not in deleted:
                    deleted.append(path)

        result = {
            "staged": staged,
            "modified": modified,
            "untracked": untracked,
            "deleted": deleted
        }

        print("\n========== GIT-LITE STATUS ==========")
        print("Branch:", branch)

        print("\nStaged files:", staged)
        print("Modified files:", modified)
        print("Untracked files:", untracked)
        print("Deleted files:", deleted)

        return result

    
    def log(self):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        commits = self._read_json("commits.json")
        branches = self._read_json("branches.json")

        branch = (self.metadata_dir / "HEAD").read_text(
            encoding="utf-8"
        ).strip()

        current_commit = branches[branch]

        if current_commit is None:
            print("No commits yet.")
            return []

        history = []

        print("\n========== COMMIT HISTORY ==========")

        while current_commit:

            if current_commit not in commits:
                raise ValueError("Broken commit history!")

            commit = commits[current_commit]

            history.append(commit)

            print("\nCommit:", commit["id"])
            print("Message:", commit["message"])
            print("Timestamp:", commit["timestamp"])
            print("Files:", len(commit["snapshot"]))

            current_commit = commit["parent_id"]

        return history
    
    def get_current_branch(self):
        return (self.metadata_dir / "HEAD").read_text(
            encoding="utf-8"
        ).strip()

    def create_branch(self, branch_name):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        if not branch_name or any(
            char.isspace() for char in branch_name
        ):
            raise ValueError("Invalid branch name!")

        branches = self._read_json("branches.json")

        if branch_name in branches:
            raise ValueError("Branch already exists!")

        current_branch = self.get_current_branch()

        branches[branch_name] = branches[current_branch]

        self._write_json("branches.json", branches)

        print(f"Branch '{branch_name}' created successfully!")

    def switch_branch(self, branch_name):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        branches = self._read_json("branches.json")

        if branch_name not in branches:
            raise ValueError("Branch does not exist!")

        current_branch = self.get_current_branch()

        if current_branch == branch_name:
            print("Already on this branch.")
            return

        result = self.status()

        if any(result[key] for key in (
            "staged", "modified", "deleted"
        )):
            raise RuntimeError(
                "Commit or stage your changes before switching branches!"
            )

        commits = self._read_json("commits.json")

        old_commit_id = branches[current_branch]
        new_commit_id = branches[branch_name]

        old_snapshot = {}
        new_snapshot = {}

        if old_commit_id:
            for entry in commits[old_commit_id]["snapshot"]:
                old_snapshot[entry["path"]] = entry["content_id"]

        if new_commit_id:
            for entry in commits[new_commit_id]["snapshot"]:
                new_snapshot[entry["path"]] = entry["content_id"]

        for path in old_snapshot:
            if path not in new_snapshot:
                file_path = self.root / path

                if file_path.is_file():
                    file_path.unlink()

        for path, content_id in new_snapshot.items():
            file_path = self.root / path

            if path not in old_snapshot and file_path.exists():
                raise RuntimeError(
                    f"Untracked file would be overwritten: {path}"
                )

            object_path = self.metadata_dir / "objects" / content_id

            if not object_path.is_file():
                raise FileNotFoundError(
                    f"Missing object: {content_id}"
                )

            file_path.parent.mkdir(parents=True, exist_ok=True)

            content = object_path.read_text(encoding="utf-8")
            file_path.write_text(content, encoding="utf-8")

        (self.metadata_dir / "HEAD").write_text(
            branch_name,
            encoding="utf-8"
        )

        print(f"Switched to branch '{branch_name}'!")

    def list_branches(self):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        branches = self._read_json("branches.json")
        current = self.get_current_branch()

        print("\n========== BRANCHES ==========")

        for name in branches:
            marker = "*" if name == current else " "
            print(f"{marker} {name}")

        return branches