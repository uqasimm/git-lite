from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy,
    QFileDialog,
    QMessageBox,
    QGridLayout,
    QGroupBox,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
    QPlainTextEdit,
    QTextBrowser,
    QTextEdit
)

import html

import difflib
from pathlib import Path

from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import (
    QPen, QBrush, QColor, QFont, QPainter, QPolygonF
)
from PyQt6.QtWidgets import (
    QScrollArea,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsEllipseItem,
    QGraphicsLineItem,
    QGraphicsTextItem,
    QGraphicsPolygonItem,
    QGraphicsRectItem,
)
from src.core.repository import Repository

import math

from PyQt6.QtSvgWidgets import QSvgWidget

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Git-Lite")
        self.setMinimumSize(1100, 700)

        self.current_repo = None

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(245)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 25, 18, 20)
        sidebar_layout.setSpacing(9)

        brand_layout = QHBoxLayout()
        brand_layout.setSpacing(11)

        logo_icon = QSvgWidget(
            str(Path(__file__).with_name("git_logo.svg"))
        )
        logo_icon.setFixedSize(42, 42)

        brand_text_layout = QVBoxLayout()
        brand_text_layout.setSpacing(1)

        logo = QLabel("Git-Lite")
        logo.setObjectName("logo")

        subtitle = QLabel("VERSION CONTROL")
        subtitle.setObjectName("sidebar_subtitle")

        brand_text_layout.addWidget(logo)
        brand_text_layout.addWidget(subtitle)

        brand_layout.addWidget(logo_icon)
        brand_layout.addLayout(brand_text_layout)
        brand_layout.addStretch()

        sidebar_layout.addLayout(brand_layout)
        sidebar_layout.addSpacing(35)

        # Navigation section
        nav_heading = QLabel("WORKSPACE")
        nav_heading.setObjectName("sidebar_section")
        sidebar_layout.addWidget(nav_heading)
        sidebar_layout.addSpacing(7)

        self.dashboard_btn = QPushButton("   ◈    Dashboard")
        self.repository_btn = QPushButton("   ▤    Repository")
        self.history_btn = QPushButton("   ◷    Commit History")
        self.branches_btn = QPushButton("   ⑂    Branches")

        self.nav_buttons = [
            self.dashboard_btn,
            self.repository_btn,
            self.history_btn,
            self.branches_btn
        ]

        for button in self.nav_buttons:
            button.setObjectName("nav_button")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(46)
            button.setProperty("active", False)
            sidebar_layout.addWidget(button)

        sidebar_layout.addStretch()

        footer = QFrame()
        footer.setObjectName("sidebar_footer")

        footer_layout = QVBoxLayout(footer)
        footer_layout.setContentsMargins(13, 13, 13, 13)
        footer_layout.setSpacing(5)

        footer_title = QLabel("GIT-LITE")
        footer_title.setObjectName("footer_title")

        version = QLabel("Desktop Client  •  v1.0")
        version.setObjectName("version_label")

        footer_layout.addWidget(footer_title)
        footer_layout.addWidget(version)

        sidebar_layout.addWidget(footer)

        content = QWidget()
        content.setObjectName("content")

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(35, 30, 35, 30)
        content_layout.setSpacing(20)

        header = QHBoxLayout()

        heading_layout = QVBoxLayout()

        title = QLabel("Dashboard")
        title.setObjectName("page_title")

        description = QLabel(
            "Manage your repository and track your project."
        )
        description.setObjectName("page_description")

        heading_layout.addWidget(title)
        heading_layout.addWidget(description)

        header.addLayout(heading_layout)
        header.addStretch()

        self.open_repo_btn = QPushButton("+ Open Repository")
        self.open_repo_btn.setObjectName("primary_button")
        self.open_repo_btn.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        header.addWidget(self.open_repo_btn)
        self.open_repo_btn.clicked.connect(self.open_repository)

        content_layout.addLayout(header)

        welcome = QFrame()
        welcome.setObjectName("welcome_card")

        welcome_layout = QVBoxLayout(welcome)
        welcome_layout.setContentsMargins(25, 25, 25, 25)

        welcome_title = QLabel("Welcome to Git-Lite")
        welcome_title.setObjectName("welcome_title")

        welcome_text = QLabel(
            "Your lightweight version control system.\n"
            "Open a repository to get started."
        )
        welcome_text.setObjectName("welcome_text")

        welcome_layout.addWidget(welcome_title)
        welcome_layout.addWidget(welcome_text)

        content_layout.addWidget(welcome)


        section_title = QLabel("Repository Overview")
        section_title.setObjectName("section_title")

        content_layout.addWidget(section_title)

        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)

        self.branch_value = QLabel("Not opened")
        self.commits_value = QLabel("0")
        self.staged_value = QLabel("0")
        self.changes_value = QLabel("0")

        self.branch_card = self.create_card(
            "Current Branch", self.branch_value
        )

        self.commits_card = self.create_card(
            "Total Commits", self.commits_value
        )

        self.staged_card = self.create_card(
            "Staged Files", self.staged_value
        )

        self.changes_card = self.create_card(
            "Changes", self.changes_value
        )

        cards_layout.addWidget(self.branch_card, 0, 0)
        cards_layout.addWidget(self.commits_card, 0, 1)
        cards_layout.addWidget(self.staged_card, 1, 0)
        cards_layout.addWidget(self.changes_card, 1, 1)

        content_layout.addLayout(cards_layout)

        self.repo_path_label = QLabel("No repository opened")
        self.repo_path_label.setObjectName("page_description")

        content_layout.addWidget(self.repo_path_label)

        explorer_title = QLabel("Repository Explorer")
        explorer_title.setObjectName("section_title")

        content_layout.addWidget(explorer_title)

        explorer_layout = QHBoxLayout()
        explorer_layout.setSpacing(15)

        unstaged_panel = QFrame()
        unstaged_panel.setObjectName("welcome_card")

        unstaged_layout = QVBoxLayout(unstaged_panel)

        unstaged_heading = QLabel("Unstaged Changes")
        unstaged_heading.setObjectName("welcome_title")

        self.unstaged_list = QListWidget()
        self.unstaged_list.setObjectName("file_list")

        self.stage_btn = QPushButton("Stage Selected")
        self.stage_btn.setObjectName("primary_button")

        unstaged_layout.addWidget(unstaged_heading)
        unstaged_layout.addWidget(self.unstaged_list)
        unstaged_layout.addWidget(self.stage_btn)

        staged_panel = QFrame()
        staged_panel.setObjectName("welcome_card")

        staged_layout = QVBoxLayout(staged_panel)

        staged_heading = QLabel("Staged Changes")
        staged_heading.setObjectName("welcome_title")

        self.staged_list = QListWidget()
        self.staged_list.setObjectName("file_list")

        self.unstage_btn = QPushButton("Unstage Selected")
        self.unstage_btn.setObjectName("secondary_button")

        staged_layout.addWidget(staged_heading)
        staged_layout.addWidget(self.staged_list)
        staged_layout.addWidget(self.unstage_btn)

        explorer_layout.addWidget(unstaged_panel)
        explorer_layout.addWidget(staged_panel)

        content_layout.addLayout(explorer_layout)

        commit_panel = QFrame()
        commit_panel.setObjectName("welcome_card")

        commit_layout = QVBoxLayout(commit_panel)
        commit_layout.setContentsMargins(20, 20, 20, 20)
        commit_layout.setSpacing(12)

        commit_title = QLabel("Create a Commit")
        commit_title.setObjectName("section_title")

        self.commit_message = QLineEdit()
        self.commit_message.setObjectName("commit_input")
        self.commit_message.setPlaceholderText(
            "Enter your commit message..."
        )

        self.commit_btn = QPushButton("Commit Changes")
        self.commit_btn.setObjectName("primary_button")
        self.commit_btn.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        commit_layout.addWidget(commit_title)
        commit_layout.addWidget(self.commit_message)
        commit_layout.addWidget(self.commit_btn)

        self.undo_btn = QPushButton("Undo Last Commit")
        self.undo_btn.setObjectName("secondary_button")

        commit_layout.addWidget(self.undo_btn)

        self.undo_btn.clicked.connect(self.undo_commit)

        content_layout.addWidget(commit_panel)

        diff_panel = QFrame()
        diff_panel.setObjectName("welcome_card")

        diff_layout = QVBoxLayout(diff_panel)
        diff_layout.setContentsMargins(20, 20, 20, 20)
        diff_layout.setSpacing(12)

        diff_title = QLabel("Diff Viewer")
        diff_title.setObjectName("section_title")

        diff_description = QLabel(
            "Select a file to inspect its changes."
        )
        diff_description.setObjectName("page_description")

        self.diff_output = QTextEdit()
        self.diff_output.setObjectName("diff_output")
        self.diff_output.setReadOnly(True)
        self.diff_output.setPlaceholderText(
            "File differences will appear here..."
        )
        self.diff_output.setMinimumHeight(250)

        diff_layout.addWidget(diff_title)
        diff_layout.addWidget(diff_description)
        diff_layout.addWidget(self.diff_output)

        content_layout.addWidget(diff_panel)

        self.history_panel = QFrame()
        self.history_panel.setObjectName("welcome_card")

        history_layout = QVBoxLayout(self.history_panel)
        history_layout.setContentsMargins(20, 20, 20, 20)

        history_title = QLabel("Recent Commits")
        history_title.setObjectName("section_title")

        self.history_list = QListWidget()
        self.history_list.setObjectName("file_list")

        history_layout.addWidget(history_title)
        history_layout.addWidget(self.history_list)

        content_layout.addWidget(self.history_panel)

        graph_panel = QFrame()
        graph_panel.setObjectName("welcome_card")

        graph_layout = QVBoxLayout(graph_panel)
        graph_layout.setContentsMargins(20, 20, 20, 20)
        graph_layout.setSpacing(12)

        graph_title = QLabel("Visual Commit Graph")
        graph_title.setObjectName("section_title")

        graph_description = QLabel(
            "Visual representation of your repository history."
        )
        graph_description.setObjectName("page_description")

        self.graph_scene = QGraphicsScene(self)

        self.graph_view = QGraphicsView(self.graph_scene)
        self.graph_view.setObjectName("commit_graph")
        self.graph_view.setMinimumHeight(500)
        self.graph_view.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.graph_view.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.graph_view.setDragMode(
           QGraphicsView.DragMode.ScrollHandDrag
        )

        graph_layout.addWidget(graph_title)
        graph_layout.addWidget(graph_description)
        graph_layout.addWidget(self.graph_view)

        content_layout.addWidget(graph_panel)

        self.branch_panel = QFrame()
        self.branch_panel.setObjectName("welcome_card")

        branch_layout = QVBoxLayout(self.branch_panel)
        branch_layout.setContentsMargins(20, 20, 20, 20)
        branch_layout.setSpacing(12)

        branch_title = QLabel("Branch Management")
        branch_title.setObjectName("section_title")

        branch_description = QLabel(
            "Create, switch, and merge repository branches."
        )
        branch_description.setObjectName("page_description")

        self.branch_list = QListWidget()
        self.branch_list.setObjectName("file_list")

        self.branch_input = QLineEdit()
        self.branch_input.setObjectName("commit_input")
        self.branch_input.setPlaceholderText(
            "Enter new branch name..."
        )

        self.create_branch_btn = QPushButton("+ Create Branch")
        self.create_branch_btn.setObjectName("primary_button")

        self.switch_branch_btn = QPushButton("Switch Branch")
        self.switch_branch_btn.setObjectName("secondary_button")

        self.merge_branch_btn = QPushButton("Merge into Current Branch")
        self.merge_branch_btn.setObjectName("primary_button")

        branch_layout.addWidget(branch_title)
        branch_layout.addWidget(branch_description)
        branch_layout.addWidget(self.branch_list)
        branch_layout.addWidget(self.branch_input)
        branch_layout.addWidget(self.create_branch_btn)
        branch_layout.addWidget(self.switch_branch_btn)
        branch_layout.addWidget(self.merge_branch_btn)

        content_layout.addWidget(self.branch_panel)

        self.create_branch_btn.clicked.connect(self.create_new_branch)
        self.switch_branch_btn.clicked.connect(self.switch_selected_branch)
        self.merge_branch_btn.clicked.connect(self.merge_selected_branch)

        self.commit_btn.clicked.connect(self.create_commit)

        self.stage_btn.clicked.connect(self.stage_selected_file)
        self.unstage_btn.clicked.connect(self.unstage_selected_file)

        content_layout.addStretch()
        main_layout.addWidget(sidebar)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        scroll_area.setWidget(content)

        main_layout.addWidget(scroll_area)

        self.dashboard_btn.clicked.connect(
            lambda: self.navigate_to(welcome, self.dashboard_btn)
        )

        self.repository_btn.clicked.connect(
            lambda: self.navigate_to(unstaged_panel, self.repository_btn)
        )

        self.history_btn.clicked.connect(
            lambda: self.navigate_to(self.history_panel, self.history_btn)
        )

        self.branches_btn.clicked.connect(
            lambda: self.navigate_to(self.branch_panel, self.branches_btn)
        )

        self.set_active_nav(self.dashboard_btn)

        self.unstaged_list.itemDoubleClicked.connect(
            lambda: self.show_file_diff(self.unstaged_list)
        )

        self.staged_list.itemDoubleClicked.connect(
            lambda: self.show_file_diff(self.staged_list)
        )

    def set_active_nav(self, active_button):
            for button in self.nav_buttons:
                button.setProperty(
                    "active",
                    button is active_button
                )

                button.style().unpolish(button)
                button.style().polish(button)
                button.update()

    def navigate_to(self, target, button):
            self.set_active_nav(button)

            scroll_area = self.centralWidget().findChild(QScrollArea)

            if scroll_area:
                scroll_area.ensureWidgetVisible(target)
    
    def create_card(self, title, value_label):
        card = QFrame()
        card.setObjectName("welcome_card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)

        title_label = QLabel(title)
        title_label.setObjectName("page_description")

        value_label.setObjectName("stat_value")

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card

    def open_repository(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Git-Lite Repository"
        )

        if not folder:
            return

        try:
            repo = Repository(folder)

            if not repo.is_initialized():

                answer = QMessageBox.question(
                    self,
                    "Initialize Repository",
                    "This folder is not a Git-Lite repository.\n"
                    "Would you like to initialize it?",
                    QMessageBox.StandardButton.Yes |
                    QMessageBox.StandardButton.No
                )

                if answer == QMessageBox.StandardButton.Yes:
                    repo.initialize()
                else:
                    return

            self.current_repo = repo
            self.update_dashboard()

            QMessageBox.information(
                self,
                "Repository Opened",
                f"Repository opened successfully!\n\n{folder}"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )

    def update_dashboard(self):

        if self.current_repo is None:
            return

        repo = self.current_repo

        branch = repo.get_current_branch()

        history = repo.log()

        self.history_list.clear()

        if not history:
            self.history_list.addItem("No commits yet.")

        else:
            total_commits = len(history)

            for index, commit in enumerate(history, start=1):

                commit_number = total_commits - index + 1

                commit_id = commit["id"]
                message = commit["message"]
                timestamp = commit["timestamp"]

                display_text = (
                    f"Commit #{commit_number}  |  {message}\n"
                    f"ID: {commit_id}\n"
                    f"Timestamp: {timestamp}"
                )

                self.history_list.addItem(display_text)

        status = repo.status()

        self.branch_value.setText(branch)

        self.commits_value.setText(str(len(history)))

        self.staged_value.setText(
            str(
                len(status["staged"]) +
                len(status["staged_deleted"])
            )
        )

        changes = (
            len(status["modified"]) +
            len(status["untracked"]) +
            len(status["deleted"])
        )

        self.changes_value.setText(str(changes))

        self.repo_path_label.setText(str(repo.root))

        self.unstaged_list.clear()
        self.staged_list.clear()

        for file_path in status["staged"]:
            self.staged_list.addItem(file_path)

        for file_path in status["staged_deleted"]:
            self.staged_list.addItem(f"{file_path}  [DELETED]")

        for file_path in status["modified"]:
            self.unstaged_list.addItem(file_path)

        for file_path in status["untracked"]:
            self.unstaged_list.addItem(file_path)

        for file_path in status["deleted"]:
            self.unstaged_list.addItem(f"{file_path}  [DELETED]")

        self.branch_list.clear()

        branches = repo.list_branches()
        current_branch = repo.get_current_branch()

        for branch_name in branches:

            item = QListWidgetItem(branch_name)

            if branch_name == current_branch:
                item.setText(f"{branch_name}  (Current)")

            item.setData(
                Qt.ItemDataRole.UserRole,
                branch_name
            )

            self.branch_list.addItem(item)

        self.render_commit_graph()
    
    def stage_selected_file(self):
        if self.current_repo is None:
            return

        selected = self.unstaged_list.currentItem()

        if selected is None:
            QMessageBox.warning(
                self,
                "No File Selected",
                "Please select a file to stage."
            )
            return

        relative_path = selected.text().replace(
            "  [DELETED]", ""
        )

        try:
            file_path = self.current_repo.root / relative_path

            self.current_repo.add_file(str(file_path))

            self.update_dashboard()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Staging Error",
                str(error)
            )

    def unstage_selected_file(self):
        if self.current_repo is None:
            return

        selected = self.staged_list.currentItem()

        if selected is None:
            QMessageBox.warning(
                self,
                "No File Selected",
                "Please select a staged file."
            )
            return

        relative_path = selected.text()

        try:
            self.current_repo.unstage_file(relative_path)

            self.update_dashboard()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Unstaging Error",
                str(error)
            )
    
    def create_commit(self):
        if self.current_repo is None:
            QMessageBox.warning(
                self,
                "No Repository",
                "Please open a repository first."
            )
            return

        message = self.commit_message.text().strip()

        if not message:
            QMessageBox.warning(
                self,
                "Empty Message",
                "Please enter a commit message."
            )
            return

        try:

            staged_files = self.current_repo.get_staged_files()

            if not staged_files:
                QMessageBox.warning(
                    self,
                    "Nothing to Commit",
                    "Please stage some files before committing."
                )
                return

            self.current_repo.create_commit(message)

            self.commit_message.clear()

            self.update_dashboard()

            QMessageBox.information(
                self,
                "Commit Successful",
                "Your changes have been committed successfully!"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Commit Error",
                str(error)
            )
    
    def create_new_branch(self):

        if self.current_repo is None:
            QMessageBox.warning(
                self,
                "No Repository",
                "Please open a repository first."
            )
            return

        branch_name = self.branch_input.text().strip()

        if not branch_name:
            QMessageBox.warning(
                self,
                "Invalid Name",
                "Please enter a branch name."
            )
            return

        try:

            self.current_repo.create_branch(branch_name)

            self.branch_input.clear()

            self.update_dashboard()

            QMessageBox.information(
                self,
                "Branch Created",
                f"Branch '{branch_name}' created successfully!"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Branch Creation Error",
                str(error)
            )

    def switch_selected_branch(self):

        if self.current_repo is None:
            QMessageBox.warning(
                self,
                "No Repository",
                "Please open a repository first."
            )
            return

        selected = self.branch_list.currentItem()

        if selected is None:
            QMessageBox.warning(
                self,
                "No Branch Selected",
                "Please select a branch first."
            )
            return

        branch_name = selected.data(
            Qt.ItemDataRole.UserRole
        )

        try:

            self.current_repo.switch_branch(branch_name)

            self.update_dashboard()

            QMessageBox.information(
                self,
                "Branch Switched",
                f"Now switched to '{branch_name}'!"

            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Branch Switching Error",
                str(error)
            )

    def merge_selected_branch(self):

        if self.current_repo is None:
            QMessageBox.warning(
                self,
                "No Repository",
                "Please open a repository first."
            )
            return

        selected = self.branch_list.currentItem()

        if selected is None:
            QMessageBox.warning(
                self,
                "No Branch Selected",
                "Please select the branch you want to merge."
            )
            return

        branch_name = selected.data(
            Qt.ItemDataRole.UserRole
        )

        current_branch = self.current_repo.get_current_branch()

        if branch_name == current_branch:
            QMessageBox.warning(
                self,
                "Invalid Merge",
                "You cannot merge the current branch into itself. "
                "Select another branch."
            )
            return

        # This implementation requires a clean working tree before merging.
        status = self.current_repo.status()

        has_changes = any([
            status["staged"],
            status["staged_deleted"],
            status["modified"],
            status["untracked"],
            status["deleted"],
        ])

        if has_changes:
            QMessageBox.warning(
                self,
                "Working Tree Not Clean",
                "Please commit or otherwise clear all pending changes "
                "before merging branches."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Merge",
            f"Merge '{branch_name}' into '{current_branch}'?\n\n"
            "This will create a merge commit in the current branch.",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.current_repo.merge_branch(branch_name)

            self.update_dashboard()

            QMessageBox.information(
                self,
                "Merge Successful",
                f"Branch '{branch_name}' was successfully merged "
                f"into '{current_branch}'."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Merge Error",
                str(error)
            )

    def undo_commit(self):
        if self.current_repo is None:
            QMessageBox.warning(
                self,
                "No Repository",
                "Please open a repository first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Undo",
            "Are you sure you want to undo the last commit?\n\n"
            "The repository will be restored to its previous commit.",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:

            self.current_repo.undo_last_commit()

            self.update_dashboard()

            QMessageBox.information(
                self,
                "Commit Undone",
                "The last commit was successfully undone."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Undo Error",
                str(error)
            )

    def show_file_diff(self, file_list):
        if self.current_repo is None:
            QMessageBox.warning(
                self,
                "No Repository",
                "Please open a repository first."
            )
            return
        
        selected_item = file_list.currentItem()

        if selected_item is None:
            QMessageBox.warning(
                self,
                "No File Selected",
                "Please select a file first."
            )
            return

        relative_path = selected_item.text()
        relative_path = relative_path.replace("  [DELETED]", "").strip()

        try:
            commits = self.current_repo._read_json("commits.json")
            branches = self.current_repo._read_json("branches.json")

            current_branch = self.current_repo.get_current_branch()
            commit_id = branches[current_branch]

            snapshot = self.current_repo._get_commit_snapshot(
                commit_id, commits
            )

            if relative_path in snapshot:
                object_path = (
                    self.current_repo.metadata_dir
                    / "objects"
                    / snapshot[relative_path]
                )

                old_content = object_path.read_text(
                    encoding="utf-8"
                )
            else:
                old_content = ""

            file_path = self.current_repo.root / relative_path

            if file_path.is_file():
                new_content = file_path.read_text(
                    encoding="utf-8"
                )
            else:
                new_content = ""

            diff = difflib.unified_diff(
                old_content.splitlines(keepends=True),
                new_content.splitlines(keepends=True),
                fromfile=f"HEAD/{relative_path}",
                tofile=f"WORKING/{relative_path}"
            )

            diff_text = "".join(diff)

            if not diff_text:
                diff_text = "No differences found."

            self.display_colored_diff(diff_text)

        except UnicodeDecodeError:
            self.diff_output.setPlainText(
                "Cannot display differences for a binary file."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Diff Viewer Error",
                str(error)
            )

    def display_colored_diff(self, diff_text):
        colored_lines = []

        for line in diff_text.splitlines():
            escaped_line = html.escape(line)

            if line.startswith("+++") or line.startswith("---"):
                color = "#60a5fa"

            elif line.startswith("+"):
                color = "#22c55e"

            elif line.startswith("-"):
                color = "#ef4444"

            elif line.startswith("@@"):
                color = "#c084fc"

            else:
                color = "#e5e7eb"

            colored_lines.append(
                f'<span style="color: {color};">'
                f'{escaped_line}</span>'
            )

        formatted_html = (
            '<pre style="font-family: Consolas; font-size: 13px;">'
            + "\n".join(colored_lines)
            + "</pre>"
        )

        self.diff_output.setHtml(formatted_html)

    
    def render_commit_graph(self):
        self.graph_scene.clear()

        if self.current_repo is None:
            return

        repo = self.current_repo

        graph = repo.build_commit_graph()
        commits = repo._read_json("commits.json")
        branches = repo._read_json("branches.json")

        if not graph.vertices:
            self.graph_scene.addText("No commits to display.")
            return

        # Each branch gets a distinct color and horizontal lane.
        colors = [
            "#3b82f6",  # Blue
            "#22c55e",  # Green
            "#a78bfa",  # Purple
            "#f59e0b",  # Orange
            "#ec4899",  # Pink
            "#06b6d4",  # Cyan
        ]

        branch_names = list(branches.keys())

        if "main" in branch_names:
            branch_names.remove("main")
            branch_names.insert(0, "main")

        lane_by_commit = {}
        branch_lanes = {}

        # Assign each branch's first-parent history to its lane.
        # Shared commits keep the lane assigned by the first branch.
        for lane, branch_name in enumerate(branch_names):
            branch_lanes[branch_name] = lane
            current_id = branches[branch_name]

            while (
                current_id
                and current_id in commits
                and current_id not in lane_by_commit
            ):
                lane_by_commit[current_id] = lane
                current_id = commits[current_id].get("parent_id", "")

        # Include commits that are not reachable from a current branch tip.
        for commit_id in graph.vertices:
            if commit_id not in lane_by_commit:
                lane_by_commit[commit_id] = 0

        # Position commits in chronological rows and branch lanes.
        positions = {}
        lane_spacing = 220
        row_spacing = 110
        start_x = 180
        start_y = 70

        for index, commit_id in enumerate(graph.vertices):
            lane = lane_by_commit[commit_id]
            positions[commit_id] = (
                start_x + lane * lane_spacing,
                start_y + index * row_spacing,
            )

        # Draw parent-to-child connections before drawing the commit nodes.
        for source_index, neighbors in enumerate(graph.adjacency_list):
            source_id = graph.vertices[source_index]

            for destination_index in neighbors:
                destination_id = graph.vertices[destination_index]

                x1, y1 = positions[source_id]
                x2, y2 = positions[destination_id]

                dx = x2 - x1
                dy = y2 - y1
                distance = math.hypot(dx, dy)

                if distance == 0:
                    continue

                unit_x = dx / distance
                unit_y = dy / distance

                # Stop the line at the edge of each circular commit node.
                radius = 24
                start_x = x1 + unit_x * radius
                start_y = y1 + unit_y * radius
                end_x = x2 - unit_x * radius
                end_y = y2 - unit_y * radius

                is_merge = (
                    commits[destination_id].get("merge_parent_id")
                    == source_id
                )

                if is_merge:
                    edge_color = QColor("#c084fc")
                    pen = QPen(edge_color, 3)
                    pen.setStyle(Qt.PenStyle.DashLine)
                else:
                    destination_lane = lane_by_commit[destination_id]
                    edge_color = QColor(
                        colors[destination_lane % len(colors)]
                    )
                    pen = QPen(edge_color, 2)

                line = QGraphicsLineItem(
                    start_x, start_y, end_x, end_y
                )
                line.setPen(pen)
                self.graph_scene.addItem(line)

                # Add an arrowhead pointing toward the child commit.
                arrow_length = 12
                arrow_width = 6

                base_x = end_x - unit_x * arrow_length
                base_y = end_y - unit_y * arrow_length
                perpendicular_x = -unit_y
                perpendicular_y = unit_x

                arrow = QPolygonF([
                    QPointF(end_x, end_y),
                    QPointF(
                        base_x + perpendicular_x * arrow_width,
                        base_y + perpendicular_y * arrow_width,
                    ),
                    QPointF(
                        base_x - perpendicular_x * arrow_width,
                        base_y - perpendicular_y * arrow_width,
                    ),
                ])

                arrow_item = QGraphicsPolygonItem(arrow)
                arrow_item.setBrush(QBrush(edge_color))
                arrow_item.setPen(QPen(edge_color, 1))
                self.graph_scene.addItem(arrow_item)

        # Draw commit nodes and their labels.
        for commit_id in graph.vertices:
            x, y = positions[commit_id]
            commit = commits[commit_id]
            lane = lane_by_commit[commit_id]

            node_color = QColor(colors[lane % len(colors)])

            node = QGraphicsEllipseItem(
                x - 22, y - 22, 44, 44
            )
            node.setBrush(QBrush(node_color))
            node.setPen(QPen(QColor("#e2e8f0"), 2))
            node.setToolTip(
                f"{commit.get('message', '')}\\n"
                f"Commit ID: {commit_id}"
            )
            self.graph_scene.addItem(node)

            message = QGraphicsTextItem(
                commit.get("message", "No message")
            )
            message.setDefaultTextColor(QColor("#e5e7eb"))
            message.setFont(QFont("Segoe UI", 10))
            message.setPos(x + 38, y - 15)
            self.graph_scene.addItem(message)

            short_id = QGraphicsTextItem(commit_id[:8])
            short_id.setDefaultTextColor(QColor("#94a3b8"))
            short_id.setFont(QFont("Consolas", 8))
            short_id.setPos(x + 38, y + 5)
            self.graph_scene.addItem(short_id)

        # Draw colored branch tags beside their latest commits.
        for branch_name, commit_id in branches.items():
            if commit_id not in positions:
                continue

            x, y = positions[commit_id]
            lane = branch_lanes[branch_name]
            tag_color = QColor(colors[lane % len(colors)])

            tag_width = max(76, len(branch_name) * 8 + 20)
            tag_x = x - tag_width - 35
            tag_y = y - 13

            tag = QGraphicsRectItem(
                tag_x, tag_y, tag_width, 26
            )
            tag.setBrush(QBrush(tag_color))
            tag.setPen(QPen(tag_color, 1))
            self.graph_scene.addItem(tag)

            label = QGraphicsTextItem(branch_name)
            label.setDefaultTextColor(QColor("#ffffff"))
            label.setFont(
                QFont("Segoe UI", 9, QFont.Weight.Bold)
            )
            label.setPos(tag_x + 10, tag_y + 3)
            self.graph_scene.addItem(label)

        # Fit the scene bounds without shrinking the graph to the viewport.
        self.graph_scene.setSceneRect(
            self.graph_scene.itemsBoundingRect().adjusted(
                -30, -30, 200, 50
            )
        )

        self.graph_view.setAlignment(
            Qt.AlignmentFlag.AlignLeft |
            Qt.AlignmentFlag.AlignTop
        )

        self.graph_view.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )
        self.graph_view.setRenderHint(
            QPainter.RenderHint.TextAntialiasing
        )