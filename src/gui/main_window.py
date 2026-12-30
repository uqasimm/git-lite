from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy
)

from PyQt6.QtCore import Qt

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Git-Lite")
        self.setMinimumSize(1100, 700)

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 25, 20, 20)
        sidebar_layout.setSpacing(12)

        logo = QLabel("Git-Lite")
        logo.setObjectName("logo")

        subtitle = QLabel("VERSION CONTROL")
        subtitle.setObjectName("sidebar_subtitle")

        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(30)

        self.dashboard_btn = QPushButton("  Dashboard")
        self.repository_btn = QPushButton("  Repository")
        self.history_btn = QPushButton("  Commit History")
        self.branches_btn = QPushButton("  Branches")

        buttons = [
            self.dashboard_btn,
            self.repository_btn,
            self.history_btn,
            self.branches_btn
        ]

        for button in buttons:
            button.setObjectName("nav_button")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(42)
            sidebar_layout.addWidget(button)

        sidebar_layout.addStretch()

        version = QLabel("Git-Lite v1.0")
        version.setObjectName("version_label")
        sidebar_layout.addWidget(version)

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

        info = QLabel(
            "No repository opened yet.\n\n"
            "Your repository status, staged files, and commit "
            "information will appear here."
        )
        info.setObjectName("empty_state")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        content_layout.addWidget(info)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)