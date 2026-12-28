from dataclasses import dataclass, field
from datetime import datetime

from .hash import hash_content

@dataclass
class FileEntry:
    path: str
    content_id: str

@dataclass
class Commit:
    id: str
    message: str
    timestamp: int
    parent_id: str
    snapshot: list[FileEntry] = field(default_factory=list)


def make_commit_id(message, timestamp, parent_id, snapshot):
    data = message + str(timestamp) + parent_id

    for file in snapshot:
        data += file.path + file.content_id

    return hash_content(data)


def print_commit(commit):
    commit_date = datetime.fromtimestamp(commit.timestamp)

    print("commit", commit.id)
    print("date:  ", commit_date.ctime())

    if commit.parent_id:
        print("parent:", commit.parent_id)
    else:
        print("parent: none")

    print("msg:   ", commit.message)

    for file in commit.snapshot:
        print(f"  {file.path} -> {file.content_id}")