# Git-Lite

**Git-Lite** is a lightweight local version control system built with Python for a Data Structures and Algorithms (DSA) final project.

It allows users to manage file changes, create commits, maintain branches, merge changes, and restore previous versions — all locally without requiring a remote server.

The project also features a graphical user interface built with **PyQt6** for an interactive version control experience.

## Features

### Repository Management
- Initialize a local Git-Lite repository.
- Add files to the staging area.
- Unstage files when needed.
- Track staged, modified, deleted, and untracked files.
- Create commits with messages.
- View commit history.
- Undo the last commit.

### Branch Management
- Create new branches.
- Switch between branches.
- View available branches.
- Merge one branch into another.
- Support merge commits with two parent commits.

### File Management
- View repository file structure.
- Compare file changes using a diff viewer.
- Restore previous file versions.
- Search through commit history.
- Sort commit history using different algorithms.

### Graphical User Interface
- Interactive desktop application built with PyQt6.
- Dashboard with repository information.
- Repository explorer and staging interface.
- Commit history and visual commit graph.
- Branch management and merge interface.
- Diff viewer with highlighted changes.
- Dark theme with custom styling.

## Data Structures and Algorithms

This project implements several data structures and algorithms from scratch.

| Data Structure / Algorithm | Application |
|---|---|
| Hash Table | Efficient commit and file lookup |
| Stack | Undo operations |
| Queue | Queue-based data handling |
| Linked List | Custom Stack and Queue implementation |
| Tree | Representing repository file structure |
| Graph | Representing commit history and relationships |
| DFS | Graph traversal |
| BFS | Graph traversal |
| Linear Search | Searching commit history |
| Binary Search | Searching sorted data |
| Bubble Sort | Sorting |
| Insertion Sort | Sorting |
| Merge Sort | Sorting |
| Quick Sort | Sorting |
| Hashing | Generating file and commit identifiers |

## Technologies Used

- **Language:** Python
- **GUI Framework:** PyQt6
- **Styling:** Qt Style Sheets (QSS)
- **Testing:** Pytest
- **Data Storage:** Local JSON files
- **Version Control Storage:** Local Git-Lite repository objects

## Requirements

- Python 3.8 or newer.
- PyQt6.
- Pytest (for running tests).

## Installation

Clone or download the project and navigate to its root directory.

Install the required packages:

```bash
pip install PyQt6 pytest
```

## Running the Application

From the project root directory, run:

```bash
python -m src.gui.main
```

## Running Tests

To run the project test suite:

```bash
pytest
```

## Project Structure

```text
git-lite/
│
├── src/
│   ├── core/
│   │   ├── commit.py
│   │   ├── hash.py
│   │   └── repository.py
│   │
│   ├── dsa/
│   │   ├── graph.py
│   │   ├── hash_table.py
│   │   ├── queue.py
│   │   ├── searching.py
│   │   ├── sorting.py
│   │   ├── stack.py
│   │   └── tree.py
│   │
│   └── gui/
│       ├── main.py
│       ├── main_window.py
│       ├── styles.qss
│       └── git_logo.svg
│
├── tests/
├── README.md
└── .gitignore
```

## Project Objective

The main objective of Git-Lite is to demonstrate the practical application of Data Structures and Algorithms by implementing a simplified version control system.

Instead of relying entirely on built-in data structures, this project uses custom implementations to demonstrate how data structures and algorithms can work together in a real-world application.

---

**Git-Lite — Simple, Local, Lightweight Version Control.**