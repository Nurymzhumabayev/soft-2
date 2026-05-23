"""
main.py
Entry point for the School Manager application.

Run:
    python main.py

Default login: admin / admin123
"""

import sys
import os

# Add project root to sys.path so imports work correctly
sys.path.insert(0, os.path.dirname(__file__))

from database.db_manager import initialize_database
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


def main() -> None:
    """Initializes the DB, shows the login window, then the main window."""
    # Create tables on first run
    initialize_database()

    # Show login window
    login = LoginWindow()
    login.mainloop()

    if not login.authenticated:
        # User closed the window without logging in
        sys.exit(0)

    # Main window runs until explicitly closed by the user
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
