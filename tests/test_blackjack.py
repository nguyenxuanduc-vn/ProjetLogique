import unittest
from decimal import Decimal
from game.cards import Card, standard_cards
from game.deck import Deck, DeckEmpty
from game.hand import score
from logic.fol_rules import holds
from helpers import cards, game


class BlackjackTests(unittest.TestCase):
    def test_scores(self):
        for ranks, expected in [(('2','9','K'),21), (('A','6'),17), (('A','K','5'),16),
                                (('A','A','9'),21), (('A','A','A','9'),12), (('K','Q','2'),22)]:
            with self.subTest(ranks=ranks): self.assertEqual(score(cards(*ranks)), expected)

    def test_deck(self):
        d = Deck()
        self.assertEqual(set(d.cards), set(standard_cards()))
        for _ in range(52): d.draw()
        self.assertRaises(DeckEmpty, d.draw)
        self.assertRaises(ValueError, Deck, [Card('A','♠')]*2)

    def test_natural_payment_fractional(self):
        g = game('A','9','K','8', bet=3)
        self.assertEqual(g.chips, Decimal('104.5'))
        self.assertEqual(g.hands[0].outcome, 'Blackjack !')
        self.assertTrue(holds(g, 'NaturalBlackjack', 0))

    def test_both_naturals(self):
        g = game('A','A','K','Q')
        self.assertEqual(g.chips, 100)
        self.assertEqual(g.hands[0].outcome, 'Égalité')

    def test_results(self):
        for ranks, balance, result in [(('K','9','Q','8'),110,'Victoire'),
                                       (('9','K','8','Q'),90,'Défaite'),
                                       (('K','K','Q','Q'),100,'Égalité'),
                                       (('9','K','8','6','K'),110,'Victoire')]:
            with self.subTest(result=result, ranks=ranks):
                g = game(*ranks)
                g.act('stand')
                self.assertEqual(g.chips, balance)
                self.assertEqual(g.hands[0].outcome, result)

    def test_bust(self):
        g = game('K','9','6','8','K')
        g.act('hit')
        self.assertTrue(holds(g, 'Bust', 0))
        self.assertEqual(g.chips, 90)
        self.assertFalse(any(g.available_actions().values()))

    def test_s17(self):
        g = game('K','A','8','6','2')
        g.act('stand')
        self.assertEqual(len(g.dealer.cards), 2)
        self.assertEqual(g.chips, 110)

    def test_double(self):
        g = game('5','9','6','8','K')
        g.act('double')
        self.assertEqual(g.hands[0].bet, 20)
        self.assertEqual(len(g.hands[0].cards), 3)
        self.assertEqual(g.chips, 120)

    def test_no_peek_double_loses_full_bet(self):
        g = game('5','A','6','K','Q')
        self.assertFalse(g.revealed)
        self.assertEqual(g.phase, 'player')
        g.act('double')
        self.assertEqual(g.chips, 80)

    def test_split_successive(self):
        g = game('8','9','8','8','2','3','K')
        g.act('split')
        self.assertEqual(len(g.hands), 2)
        self.assertEqual(g.chips, 80)
        self.assertEqual(g.active, 0)
        g.act('double')
        self.assertEqual(g.active, 1)
        g.act('stand')
        self.assertEqual(g.chips, 110)
        self.assertEqual([h.outcome for h in g.hands], ['Victoire', 'Défaite'])

    def test_no_resplit(self):
        g = game('8','9','8','K','8','8')
        g.act('split')
        self.assertFalse(g.available_actions()['split'])

    def test_split_aces_finish_and_not_natural(self):
        g = game('A','9','A','8','K','Q')
        g.act('split')
        self.assertEqual(g.phase, 'finished')
        self.assertEqual(g.chips, 120)
        self.assertTrue(all(h.done and len(h.cards) == 2 for h in g.hands))
        self.assertFalse(holds(g, 'NaturalBlackjack', 0))

    def test_split_21_loses_to_natural(self):
        g = game('A','A','A','K','Q','J')
        g.act('split')
        self.assertEqual(g.chips, 80)

    def test_insufficient_chips(self):
        g = game('8','9','8','K', chips=15)
        self.assertFalse(g.available_actions()['double'])
        self.assertFalse(g.available_actions()['split'])
        before = (g.chips, list(g.hands[0].cards))
        self.assertRaises(ValueError, g.act, 'double')
        self.assertEqual(before, (g.chips, g.hands[0].cards))

    def test_bad_bets_and_round_guard(self):
        from game.blackjack_engine import BlackjackEngine
        g = BlackjackEngine()
        for bet in ('NaN','Infinity','abc',0,-1,'1.5',1001):
            self.assertRaises(ValueError, g.new_round, bet)
        g = game('8','9','8','K')
        self.assertRaises(ValueError, g.new_round)

    def test_empty_deck_refunds_every_stage(self):
        cases = [(('8',), None), (('8','9','8','K'), 'hit'),
                 (('8','9','8','K'), 'double'), (('8','9','8','K','2'), 'split'),
                 (('8','9','8','6'), 'stand')]
        for ranks, action in cases:
            with self.subTest(ranks=ranks, action=action):
                g = game(*ranks)
                if action: g.act(action)
                self.assertEqual(g.phase, 'void')
                self.assertEqual(g.chips, 100)
                self.assertFalse(any(g.available_actions().values()))
