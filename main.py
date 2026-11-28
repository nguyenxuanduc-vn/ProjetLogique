"""Lancement : python main.py."""
import tkinter as tk
from ui.blackjack_gui import BlackjackGUI


def main():
    root = tk.Tk()
    BlackjackGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
