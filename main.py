"""
DriveShare – Entry Point
========================
Run this file to launch the application:
    python main.py

Design Patterns used
────────────────────
  1. Singleton             → patterns/singleton.py  (SessionManager)
  2. Observer              → patterns/observer.py   (Car watch-list notifications)
  3. Builder               → patterns/builder.py    (Car listing construction)
  4. Proxy                 → patterns/proxy.py      (Payment gateway)
  5. Chain of Responsibility → patterns/chain.py    (Password recovery)
  6. Mediator              → patterns/mediator.py   (UI component coordination)
"""

import sys
import os

# Ensure the driveshare package root is on the path so all relative imports work
sys.path.insert(0, os.path.dirname(__file__))

from gui.app import DriveShareApp


def main():
    app = DriveShareApp()
    app.mainloop()


if __name__ == "__main__":
    main()
