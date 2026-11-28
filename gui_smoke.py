"""Vérification Tk réelle, sans interaction manuelle : python gui_smoke.py."""
import tkinter as tk
from game.deck import Deck
from game.cards import Card
from ui.blackjack_gui import BlackjackGUI


def main():
    root = tk.Tk()
    root.withdraw()
    try:
        ui = BlackjackGUI(root)
        errors = []
        root.report_callback_exception = lambda *args: errors.append(args)
        root.update()
        assert all(str(button['state']) == 'disabled' for button in ui.buttons.values())
        ui.game.new_round(10, Deck([Card('8','♠'), Card('A','♥'), Card('8','♦'), Card('K','♣')]))
        ui.refresh()
        root.update()
        assert all(str(button['state']) == 'normal' for button in ui.buttons.values())
        assert str(ui.new_button['state']) == 'disabled'
        assert '49' in ui.epistemic_text.get('1.0','end')
        ui.act('stand')
        root.update()
        assert ui.game.phase == 'finished'
        assert all(str(button['state']) == 'disabled' for button in ui.buttons.values())
        assert 'K_P(DealerHasBlackjack) = VRAI' in ui.epistemic_text.get('1.0','end')
        assert 'Certain : le croupier a un Blackjack naturel.' in str(ui.status['text'])
        from game.blackjack_engine import BlackjackEngine
        cases = [
            ('Démo 1 — Connaissances', ('stand',), 990),
            ('Démo 1 — Variante As + 6', ('stand',), 990),
            ('Démo 2 — Split et Double', ('split','double','stand'), 1010),
            ('Démo 3 — Séparation des As', ('split',), 1020),
            ('Démo 3 — Naturel', (), 1015),
        ]
        for label, actions, balance in cases:
            ui.game = BlackjackEngine()
            ui.scenario.set(label)
            ui.bet.set('10')
            ui.refresh()
            ui.new_button.invoke()
            root.update()
            for action in actions:
                assert str(ui.buttons[action]['state']) == 'normal'
                ui.buttons[action].invoke()
                root.update()
            assert ui.game.chips == balance, (label, ui.game.chips)
            assert ui.game.phase == 'finished'
            assert str(ui.scenario_box['state']) == 'readonly'
        assert not errors, errors
        print('OK : fenêtre Tk, widgets, diagnostic modal, cinq scénarios des trois démonstrations via les boutons.')
    finally:
        root.destroy()


if __name__ == '__main__':
    main()
