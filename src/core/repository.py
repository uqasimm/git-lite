import json
import time

from pathlib import Path

from src.core.hash import hash_content
from src.core.commit import FileEntry, Commit, make_commit_id
from src.dsa.graph import Graph
from ..dsa.hash_table import HashTable
from ..dsa.tree import Tree
from ..dsa.stack import Stack
from ..dsa.queue import Queue
from ..dsa.searching import linear_search, binary_search
from ..dsa.sorting import (
    bubble_sort,
    insertion_sort,
    merge_sort,
    quick_sort
)

IGNORED_FOLDERS = {
    ".venv",
    "__pycache__",
    ".git",
    ".gitlite",
    ".pytest_cache",
    "node_modules"
}

class Repository:
    def __init__(self, path):
        self.root = Path(path).resolve()
        self.metadata_dir = self.root / ".gitlite"
        self.commit_index = HashTable()
        self.file_tree = Tree("root")
        self.undo_stack = Stack()
        self.operation_queue = Queue()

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
        self.add_files([file_path])

    
    def add_files(self, file_paths):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        commits = self._read_json("commits.json")
        branches = self._read_json("branches.json")

        branch = self.get_current_branch()
        current_id = branches[branch]

        tracked_paths = self._get_commit_snapshot(
            current_id, commits
        )

        operation_queue = Queue()

        for file_path in file_paths:
            operation_queue.enqueue(file_path)

        staging = self._read_json("staging.json")

        while not operation_queue.empty():

            file_path = Path(operation_queue.dequeue()).resolve()

            try:
                relative_path = file_path.relative_to(self.root)
            except ValueError:
                raise ValueError("File is outside the repository!")

            relative_path = relative_path.as_posix()

            if not file_path.is_file() and relative_path not in tracked_paths:
                raise FileNotFoundError(
                    f"File does not exist: {file_path}"
                )

            if relative_path not in staging:
                staging.append(relative_path)

            print(f"File staged: {relative_path}")

        self._write_json("staging.json", staging)

        print("All file operations processed successfully!")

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
                if relative_path in snapshot:
                    del snapshot[relative_path]
                    continue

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

        self.commit_index.put(commit_id, commits[commit_id])

        branches[branch] = commit_id

        self._write_json("commits.json", commits)
        self._write_json("branches.json", branches)
        self._write_json("staging.json", [])
        self.undo_stack.push(commit_id)

        print("Commit created successfully!")
        print("Commit ID:", commit_id)

        return new_commit
    
    def status(self):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        staging = self._read_json("staging.json")
        commits = self._read_json("commits.json")
        branches = self._read_json("branches.json")

        branch = self.get_current_branch()
        latest_commit = branches[branch]

        tracked = {}

        if latest_commit:
            for entry in commits[latest_commit]["snapshot"]:
                tracked[entry["path"]] = entry["content_id"]

        staged = []
        staged_deleted = []
        modified = []
        untracked = []
        deleted = []

        for path in staging:
            if (self.root / path).is_file():
                staged.append(path)
            else:
                staged_deleted.append(path)

        for file_path in self.root.rglob("*"):

            if not file_path.is_file():
                continue

            relative_path = file_path.relative_to(
                self.root
            )

            if any(
                part in IGNORED_FOLDERS
                for part in relative_path.parts
            ):
                continue

            relative_path = relative_path.as_posix()

            if relative_path in staging:
                continue

            try:
                content = file_path.read_text(encoding="utf-8")
                current_hash = hash_content(content)

            except UnicodeDecodeError:
                if relative_path not in tracked:
                    untracked.append(relative_path)
                else:
                    modified.append(relative_path)

                continue

            if relative_path not in tracked:
                untracked.append(relative_path)

            elif current_hash != tracked[relative_path]:
                modified.append(relative_path)

        for path in tracked:
            if not (self.root / path).is_file():
                if path not in staging:
                    deleted.append(path)

        result = {
            "staged": staged,
            "staged_deleted": staged_deleted,
            "modified": modified,
            "untracked": untracked,
            "deleted": deleted
        }

        print("\n========== GIT-LITE STATUS ==========")
        print("Branch:", branch)
        print("\nStaged files:", staged)
        print("Staged deletions:", staged_deleted)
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

    
    def _get_ancestors(self, commit_id, commits):
        ancestors = {}
        pending = [(commit_id, 0)]

        while pending:
            current, distance = pending.pop(0)

            if not current or current in ancestors:
                continue

            ancestors[current] = distance

            commit = commits[current]

            pending.append((commit["parent_id"], distance + 1))

            merge_parent = commit.get("merge_parent_id", "")

            if merge_parent:
                pending.append((merge_parent, distance + 1))

        return ancestors

    def merge_branch(self, branch_name):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        current_branch = self.get_current_branch()

        if branch_name == current_branch:
            raise ValueError("Cannot merge the current branch!")

        branches = self._read_json("branches.json")
        commits = self._read_json("commits.json")

        if branch_name not in branches:
            raise ValueError("Branch does not exist!")

        result = self.status()

        if any(result[key] for key in (
            "staged", "modified", "untracked", "deleted"
        )):
            raise RuntimeError(
                "Commit or clean your changes before merging!"
            )

        ours_id = branches[current_branch]
        theirs_id = branches[branch_name]

        if theirs_id is None:
            raise ValueError("The target branch has no commits!")

        if ours_id == theirs_id:
            print("Already up to date!")
            return

        ours_ancestors = self._get_ancestors(ours_id, commits)
        theirs_ancestors = self._get_ancestors(theirs_id, commits)

        common = set(ours_ancestors) & set(theirs_ancestors)

        if not common:
            raise ValueError("No common ancestor found!")

        base_id = min(
            common,
            key=lambda cid: (
                ours_ancestors[cid] + theirs_ancestors[cid]
            )
        )

        def get_snapshot(commit_id):
            if not commit_id:
                return {}

            return {
                entry["path"]: entry["content_id"]
                for entry in commits[commit_id]["snapshot"]
            }

        base = get_snapshot(base_id)
        ours = get_snapshot(ours_id)
        theirs = get_snapshot(theirs_id)

        merged = {}
        conflicts = []

        all_paths = set(base) | set(ours) | set(theirs)

        for path in all_paths:
            base_value = base.get(path)
            ours_value = ours.get(path)
            theirs_value = theirs.get(path)

            if ours_value == theirs_value:
                chosen = ours_value

            elif ours_value == base_value:
                chosen = theirs_value

            elif theirs_value == base_value:
                chosen = ours_value

            else:
                conflicts.append(path)
                continue

            if chosen is not None:
                merged[path] = chosen

        if conflicts:
            raise ValueError(
                f"Merge conflicts detected: {conflicts}"
            )

        for path in set(ours) | set(merged):

            file_path = self.root / path

            if path not in merged:
                if file_path.is_file():
                    file_path.unlink()

            else:
                content_id = merged[path]

                object_path = (
                    self.metadata_dir / "objects" / content_id
                )

                if not object_path.is_file():
                    raise FileNotFoundError(
                        f"Missing object: {content_id}"
                    )

                file_path.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                content = object_path.read_text(
                    encoding="utf-8"
                )

                file_path.write_text(
                    content,
                    encoding="utf-8"
                )

        file_entries = [
            FileEntry(path, content_id)
            for path, content_id in merged.items()
        ]

        timestamp = int(time.time())
        message = f"Merge branch '{branch_name}'"

        commit_id = make_commit_id(
            message,
            timestamp,
            ours_id,
            file_entries,
            theirs_id
        )

        new_commit = Commit(
            id=commit_id,
            message=message,
            timestamp=timestamp,
            parent_id=ours_id,
            snapshot=file_entries,
            merge_parent_id=theirs_id
        )

        commits[commit_id] = {
            "id": commit_id,
            "message": message,
            "timestamp": timestamp,
            "parent_id": ours_id,
            "merge_parent_id": theirs_id,
            "snapshot": [
                {
                    "path": entry.path,
                    "content_id": entry.content_id
                }
                for entry in file_entries
            ]
        }
        self.commit_index.put(commit_id, commits[commit_id])

        branches[current_branch] = commit_id

        self._write_json("commits.json", commits)
        self._write_json("branches.json", branches)

        print("\nMerge successful!")
        print("Merged branch:", branch_name)
        print("Merge commit:", commit_id)

        return new_commit

    def _restore_snapshot(self, old_snapshot, new_snapshot):
        for path in old_snapshot:
            if path not in new_snapshot:
                file_path = self.root / path

                if file_path.is_file():
                    file_path.unlink()

        for path, content_id in new_snapshot.items():
            file_path = self.root / path

            object_path = (
                self.metadata_dir / "objects" / content_id
            )

            if not object_path.is_file():
                raise FileNotFoundError(
                    f"Missing stored object: {content_id}"
                )

            file_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            content = object_path.read_text(encoding="utf-8")

            file_path.write_text(content, encoding="utf-8")

    def _get_commit_snapshot(self, commit_id, commits):
        if not commit_id:
            return {}

        if commit_id not in commits:
            raise ValueError("Commit does not exist!")

        return {
            entry["path"]: entry["content_id"]
            for entry in commits[commit_id]["snapshot"]
        }
    
    def restore_file(self, file_path, commit_id=None):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        file_path = Path(file_path)

        if file_path.is_absolute():
            try:
                file_path = file_path.resolve().relative_to(self.root)
            except ValueError:
                raise ValueError("File is outside the repository!")

        relative_path = file_path.as_posix()

        commits = self._read_json("commits.json")
        branches = self._read_json("branches.json")

        if commit_id is None:
            branch = self.get_current_branch()
            commit_id = branches[branch]

        if not commit_id:
            raise ValueError("No commit available to restore from!")

        snapshot = self._get_commit_snapshot(commit_id, commits)

        if relative_path not in snapshot:
            raise ValueError("File does not exist in this commit!")

        content_id = snapshot[relative_path]

        object_path = self.metadata_dir / "objects" / content_id

        if not object_path.is_file():
            raise FileNotFoundError("Stored file object is missing!")

        destination = self.root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)

        content = object_path.read_text(encoding="utf-8")
        destination.write_text(content, encoding="utf-8")

        staging = self._read_json("staging.json")

        if relative_path in staging:
            staging.remove(relative_path)
            self._write_json("staging.json", staging)

        print(f"Restored: {relative_path}")
    
    def restore_all(self, commit_id=None):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        commits = self._read_json("commits.json")
        branches = self._read_json("branches.json")

        branch = self.get_current_branch()

        if commit_id is None:
            commit_id = branches[branch]

        if not commit_id:
            raise ValueError("No commit available to restore from!")

        current_snapshot = self._get_commit_snapshot(
            branches[branch], commits
        )

        target_snapshot = self._get_commit_snapshot(
            commit_id, commits
        )

        self._restore_snapshot(
            current_snapshot,
            target_snapshot
        )

        self._write_json("staging.json", [])

        print("Repository files restored successfully!")
    
    def undo_last_commit(self):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        commits = self._read_json("commits.json")
        branches = self._read_json("branches.json")

        branch = self.get_current_branch()
        current_id = branches[branch]

        if not current_id:
            raise ValueError("There is no commit to undo!")

        result = self.status()

        if any(result[key] for key in (
            "staged", "staged_deleted",
            "modified", "deleted"
        )):
            raise RuntimeError(
                "Commit or clean your changes before undoing!"
            )

        current_snapshot = self._get_commit_snapshot(
            current_id, commits
        )

        current_commit = commits[current_id]
        parent_id = current_commit["parent_id"]

        parent_snapshot = self._get_commit_snapshot(
            parent_id, commits
        )

        changed_paths = set(current_snapshot) | set(parent_snapshot)

        staging = []

        for path in changed_paths:
            if current_snapshot.get(path) != parent_snapshot.get(path):
                staging.append(path)

        branches[branch] = parent_id

        self._write_json("branches.json", branches)
        self._write_json("staging.json", sorted(staging))

        print("Latest commit undone successfully!")
        print("Changes from the undone commit are now staged!")
    
    def build_commit_graph(self):
        if not self.is_initialized():
            raise RuntimeError("Repository is not initialized!")

        commits = self._read_json("commits.json")

        graph = Graph()

        for commit_id in commits:
            graph.add_vertex(commit_id)

        for commit_id, commit in commits.items():

            parent_id = commit.get("parent_id", "")

            if parent_id and parent_id in commits:
                graph.add_edge(parent_id, commit_id)

            merge_parent_id = commit.get(
                "merge_parent_id", ""
            )

            if merge_parent_id and merge_parent_id in commits:
                graph.add_edge(merge_parent_id, commit_id)

        return graph

    def show_commit_graph(self):
        graph = self.build_commit_graph()

        print("\n========== COMMIT GRAPH ==========")
        graph.display_graph()

        return graph

    def build_commit_index(self):
        commits = self._read_json("commits.json")

        self.commit_index.clear()

        for commit_id, commit_data in commits.items():
            self.commit_index.put(commit_id, commit_data)

        return self.commit_index.size()

    def get_commit(self, commit_id):
        if not self.commit_index.contains(commit_id):
            self.build_commit_index()

        return self.commit_index.get(commit_id)

    def build_file_tree(self):
        self.file_tree = Tree("root")

        ignored_folders = IGNORED_FOLDERS

        for file_path in self.root.rglob("*"):

            relative_path = file_path.relative_to(self.root)

            if any(part in ignored_folders for part in relative_path.parts):
                continue

            if file_path.is_file():
                self.file_tree.add_path(
                    str(relative_path),
                    is_file=True
                )

        return self.file_tree
    
    def show_file_tree(self):
        self.build_file_tree()
        self.file_tree.display()

    def build_undo_stack(self, current_id, commits):
        self.undo_stack = Stack()

        commit_history = []
        commit_id = current_id

        while commit_id:
            commit_history.append(commit_id)

            commit_data = commits[commit_id]
            commit_id = commit_data["parent_id"]

        for commit_id in reversed(commit_history):
            self.undo_stack.push(commit_id)

        return self.undo_stack.size()

    def search_commit(self, commit_id):
        commits = self._read_json("commits.json")

        commit_ids = list(commits.keys())

        index = linear_search(commit_ids, commit_id)

        if index == -1:
            return None

        return commits[commit_ids[index]]

    def search_commit_binary(self, commit_id):
        commits = self._read_json("commits.json")

        commit_ids = sorted(commits.keys())

        index = binary_search(commit_ids, commit_id)

        if index == -1:
            return None

        return commits[commit_ids[index]]

    def sort_commits(self, algorithm="merge"):
        commits = self._read_json("commits.json")

        commit_lookup = {
            commit_id: commit
            for commit_id, commit in commits.items()
        }

        items = [
            (commit["timestamp"], commit_id)
            for commit_id, commit in commits.items()
        ]

        if algorithm == "bubble":
            sorted_items = bubble_sort(items)

        elif algorithm == "insertion":
            sorted_items = insertion_sort(items)

        elif algorithm == "merge":
            sorted_items = merge_sort(items)

        elif algorithm == "quick":
            sorted_items = quick_sort(items)

        else:
            raise ValueError("Invalid sorting algorithm!")

        return [
            commit_lookup[commit_id]
            for timestamp, commit_id in sorted_items
        ]

    def sort_files(self, algorithm="merge"):
        files = []

        for file in self.root.rglob("*"):

            relative_path = file.relative_to(self.root)

            if any(part in IGNORED_FOLDERS for part in relative_path.parts):
                continue

            if file.is_file():
                files.append(relative_path.as_posix())

        if algorithm == "bubble":
            return bubble_sort(files)

        elif algorithm == "insertion":
            return insertion_sort(files)

        elif algorithm == "merge":
            return merge_sort(files)

        elif algorithm == "quick":
            return quick_sort(files)

        else:
            raise ValueError("Invalid sorting algorithm!")

    def sort_branches(self, algorithm="merge"):
        branches = list(self.list_branches().keys())

        if algorithm == "bubble":
            return bubble_sort(branches)

        elif algorithm == "insertion":
            return insertion_sort(branches)

        elif algorithm == "merge":
            return merge_sort(branches)

        elif algorithm == "quick":
            return quick_sort(branches)

        else:
            raise ValueError("Invalid sorting algorithm!")