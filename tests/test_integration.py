import random
import unittest
from game.blackjack_engine import BlackjackEngine
from game.deck import Deck
from game.cards import standard_cards
from logic.fol_rules import ACTIONS, build_model, RULES
from logic.fol_logic import evaluate


class IntegrationTests(unittest.TestCase):
    def test_random_complete_rounds(self):
        rng = random.Random(42)
        for _ in range(120):
            cards = list(standard_cards())
            rng.shuffle(cards)
            g = BlackjackEngine(100)
            g.new_round(10,Deck(cards))
            count = 0
            while g.phase == 'player':
                available = g.available_actions()
                for action,name in ACTIONS.items():
                    self.assertEqual(available[action],evaluate(RULES[name],build_model(g),{'h':f'h{g.active}','s':'s'}))
                g.act(rng.choice([a for a, ok in available.items() if ok]))
                count += 1
                self.assertLess(count,30)
                self.assertGreaterEqual(g.chips,0)
                obs = g.public_observation()
                if obs.revealed_hidden is None:
                    self.assertEqual(len(g.knowledge.worlds),52-len(obs.player_cards)-len(obs.dealer_visible))
            self.assertEqual(g.phase,'finished')
            expected = 100
            for hand in g.hands:
                if hand.outcome == 'Victoire': expected += hand.bet
                elif hand.outcome == 'Blackjack !': expected += hand.bet * 3 / 2
                elif hand.outcome == 'Défaite': expected -= hand.bet
            self.assertEqual(g.chips,expected)

    def test_ui_import(self):
        from ui.blackjack_gui import BlackjackGUI
        self.assertTrue(callable(BlackjackGUI))
