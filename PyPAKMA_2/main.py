import sys
from gui.application import PakmaApplication


def main():
    app = PakmaApplication(sys.argv)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
