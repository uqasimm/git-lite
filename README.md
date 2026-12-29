# Git-Lite

A lightweight local version control system built in Python for my DSA final project.
It tracks file changes, saves commits, and lets you compare and restore earlier
versions, all locally with no server.

## Features (planned)
- init, add (staging), commit
- log, search and sort commit history
- diff between versions
- restore a previous commit
- undo

## Data structures and algorithms
- Hash table: commit and file lookup (custom implementation)
- Stack: undo
- Graph: commit history and traversal
- Merge sort and quick sort: sorting commits
- Linear search and binary search: searching history

## Requirements
Python 3.8 or newer. No build step and no extra packages.

## Usage
python src/main.py init
python src/main.py add <file>
python src/main.py commit -m "message"
python src/main.py status
