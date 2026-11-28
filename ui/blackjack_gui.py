"""Présentation française ; aucune règle d'autorisation dupliquée dans l'interface."""
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from game.blackjack_engine import BlackjackEngine
from game.scenarios import RANDOM_LABEL, SCENARIOS, scenario_deck
from logic.fol_rules import ACTIONS, build_model, explain
from logic.fol_logic import Atom, Const, evaluate


class BlackjackGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.game = BlackjackEngine()
        root.title('Blackjack • Logique & connaissances')
        root.geometry('1180x850')
        root.minsize(950, 800)
        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('TButton', padding=9, font=('Segoe UI', 10))
        style.configure('Title.TLabel', font=('Segoe UI', 21, 'bold'))
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1, minsize=260)
        header = ttk.Frame(root, padding=16)
        header.grid(row=0, column=0, sticky='ew')
        ttk.Label(header, text='BLACKJACK / LABORATOIRE DE LOGIQUE', style='Title.TLabel').pack(anchor='w')
        ttk.Label(header, text='52 cartes · S17 · Sans vérification anticipée · Jetons virtuels').pack(anchor='w')
        controls = ttk.Frame(root, padding=(16, 0, 16, 12))
        controls.grid(row=1, column=0, sticky='ew')
        self.balance = ttk.Label(controls)
        self.balance.pack(side='left', padx=(0, 20))
        ttk.Label(controls, text='Mise :').pack(side='left')
        self.bet = tk.StringVar(value='20')
        ttk.Entry(controls, textvariable=self.bet, width=8).pack(side='left', padx=8)
        self.new_button = ttk.Button(controls, text='Nouvelle manche', command=self.new_round)
        self.new_button.pack(side='left')
        self.scenario = tk.StringVar(value=RANDOM_LABEL)
        self.scenario_box = ttk.Combobox(controls, textvariable=self.scenario,
                                        values=(RANDOM_LABEL, *SCENARIOS), state='readonly', width=32)
        self.scenario_box.pack(side='right', padx=8)
        self.table = tk.Canvas(root, background='#0b5148', highlightthickness=0, height=300)
        self.table.grid(row=2, column=0, sticky='nsew', padx=16)
        self.table.bind('<Configure>', lambda event: self.draw_table())
        bar = ttk.Frame(root, padding=12)
        bar.grid(row=3, column=0)
        self.buttons = {}
        for action, label in [('hit', 'Tirer (HIT)'), ('stand', 'Rester (STAND)'),
                              ('double', 'Doubler'), ('split', 'Séparer')]:
            self.buttons[action] = ttk.Button(bar, text=label, command=lambda a=action: self.act(a))
            self.buttons[action].pack(side='left', padx=5)
        self.status = ttk.Label(root, anchor='center', wraplength=1000)
        self.status.grid(row=4, column=0, sticky='ew', pady=(0, 8))
        notebook = ttk.Notebook(root)
        notebook.grid(row=5, column=0, sticky='ew', padx=16, pady=(0, 16))
        fol_frame, epistemic_frame = ttk.Frame(notebook), ttk.Frame(notebook)
        notebook.add(fol_frame, text='Logique du premier ordre (FOL)')
        notebook.add(epistemic_frame, text='Connaissances et mondes possibles')
        self.fol_text = ScrolledText(fol_frame, height=12, wrap='word', font=('Consolas', 10))
        self.fol_text.pack(fill='both', expand=True)
        ttk.Button(epistemic_frame, text='Expliquer les connaissances', command=self.explain_knowledge).pack(anchor='e')
        self.epistemic_text = ScrolledText(epistemic_frame, height=10, wrap='word', font=('Segoe UI', 10))
        self.epistemic_text.pack(fill='both', expand=True)
        self.refresh()

    def new_round(self):
        try: self.game.new_round(self.bet.get(), scenario_deck(self.scenario.get()))
        except ValueError as error: messagebox.showerror('Mise ou manche invalide', str(error))
        self.refresh()

    def act(self, action):
        try: self.game.act(action)
        except ValueError as error: messagebox.showerror('Action impossible', str(error))
        self.refresh()

    @staticmethod
    def write(widget, text):
        widget.configure(state='normal')
        widget.delete('1.0', 'end')
        widget.insert('end', text)
        widget.configure(state='disabled')

    def refresh(self):
        g = self.game
        self.balance.configure(text=f'Solde : {g.chips} jetons')
        knowledge_status = '\n' + g.knowledge.blackjack_status() if g.knowledge else ''
        self.status.configure(text=g.message + knowledge_status)
        for action, allowed in g.available_actions().items():
            self.buttons[action].configure(state='normal' if allowed else 'disabled')
        self.new_button.configure(state='disabled' if g.phase in ('player', 'settling') else 'normal')
        self.scenario_box.configure(state='disabled' if g.phase in ('player', 'settling') else 'readonly')
        lines = ['Les boutons et les transitions interrogent exactement les mêmes formules.']
        if g.hands:
            model = build_model(g)
            true_facts = []
            for i in range(len(g.hands)):
                for name in ('TwoCards', 'FromSplit', 'Active', 'Bust', 'NaturalBlackjack', 'Win', 'Push', 'Lose'):
                    if evaluate(Atom(name, Const(f'h{i}'), Const('s')), model):
                        true_facts.append(f'{name}(h{i},s)')
            lines += ['Prédicats vrais des mains du joueur : ' + ', '.join(true_facts)]
        lines += [explain(g, action) for action in ACTIONS]
        self.write(self.fol_text, '\n\n'.join(lines))
        text = 'Démarrez une manche pour construire les mondes possibles.'
        if g.knowledge:
            text = g.knowledge.explain() + '\n\nÉvolution :\n' + '\n'.join(g.knowledge_history)
        self.write(self.epistemic_text, text)
        self.draw_table()

    def draw_table(self):
        canvas, g = self.table, self.game
        canvas.delete('all')
        width = max(canvas.winfo_width(), 900)
        height = max(canvas.winfo_height(), 280)
        canvas.create_text(25, 22, text='CROUPIER', fill='#c2e4d8', anchor='w', font=('Segoe UI', 12, 'bold'))
        if g.dealer.cards:
            # Pas de total calculé avec la carte secrète à l'écran.
            label = str(g.dealer.score) if g.revealed else f'{g.dealer.cards[0].value} visible · total inconnu'
            canvas.create_text(width-25, 22, text=label, fill='white', anchor='e', font=('Segoe UI', 12))
        self.draw_cards(g.dealer.cards, 25, 45, hidden=not g.revealed)
        y = max(150, height // 2)
        for i, hand in enumerate(g.hands):
            x = 25 + i * width / max(len(g.hands), 1)
            active = g.phase == 'player' and g.active == i
            title = f'{"▶ " if active else ""}MAIN {i+1} · {hand.score} points · Mise {hand.bet} · {hand.outcome}'
            canvas.create_text(x, y, text=title, fill='#ffdc84' if active else 'white', anchor='w', font=('Segoe UI', 11, 'bold'))
            self.draw_cards(hand.cards, x, y+22, area=width / max(len(g.hands), 1)-50)

    def draw_cards(self, cards, x, y, hidden=False, area=850):
        step = min(72, max(20, (area-64) / max(1, len(cards)-1)))
        for i, card in enumerate(cards):
            left = x + i*step
            concealed = hidden and i == 1
            self.table.create_rectangle(left, y, left+62, y+78, fill='#244f76' if concealed else '#fffaf0', outline='#b5cfc1', width=2)
            self.table.create_text(left+31, y+39, text='?' if concealed else str(card),
                                   fill='white' if concealed else '#b22b3c' if card.suit in ('♥', '♦') else '#1b2636',
                                   font=('Segoe UI', 17, 'bold'))

    def explain_knowledge(self):
        messagebox.showinfo('Pourquoi ces connaissances ?', self.game.knowledge.explain() if self.game.knowledge else 'Démarrez une manche.')
