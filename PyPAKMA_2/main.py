# -*- coding: utf-8 -*-
"""Diem vao PyPAKMA. Crash logger duoc cai TRUOC tien (chi stdlib) de bat duoc
ca crash luc import PyQt6, roi moi khoi dong ung dung."""
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from crash_log import run_guarded


def main():
    from gui.application import PakmaApplication
    app = PakmaApplication(sys.argv)
    return app.exec()


if __name__ == "__main__":
    sys.exit(run_guarded(main))
