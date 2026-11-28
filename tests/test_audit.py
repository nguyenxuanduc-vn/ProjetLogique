"""Régressions de l'audit : attentes indépendantes et limites sémantiques."""
import unittest
from decimal import Decimal
from itertools import combinations_with_replacement, product
from unittest.mock import patch

from game.blackjack_engine import BlackjackEngine
from game.cards import Card, RANKS, standard_cards
from game.deck import Deck
from game.hand import Hand, score
from logic.fol_logic import Atom, Const, Compare, Func, ForAll, Exists, Var, evaluate
from logic.fol_rules import RULES, build_model, holds
from logic.epistemic_logic import (KripkeModel, PublicObservation, Proposition, Neg,
                                   Knowledge, Conjunction, Disjunction)
from game.scenarios import SCENARIOS, RANDOM_LABEL, scenario_deck
from helpers import cards, game


class AuditRegressionTests(unittest.TestCase):
    def test_modal_boolean_formulas(self):
        g = game('8','A','8','K')
        bj = Proposition('DealerHasBlackjack')
        ignorance = Conjunction((Neg(Knowledge('P', bj)), Neg(Knowledge('P', Neg(bj)))))
        for w in g.knowledge.worlds:
            self.assertTrue(g.knowledge.evaluate(ignorance, w))
            self.assertTrue(g.knowledge.evaluate(Disjunction((bj, Neg(bj))), w))
        g.act('stand')
        self.assertFalse(g.knowledge.evaluate(ignorance, g.knowledge.worlds[0]))

    def test_modal_evaluation_controls_visible_diagnostic(self):
        g = game('8','A','8','K')
        self.assertTrue(g.knowledge.blackjack_status().startswith('Indéterminé'))
        g.act('stand')
        self.assertEqual(g.knowledge.blackjack_status(), 'Certain : le croupier a un Blackjack naturel.')
        # Preuve d'intégration : remplacer le résultat modal modifie le diagnostic.
        with patch.object(g.knowledge, 'evaluate', return_value=False):
            self.assertTrue(g.knowledge.blackjack_status().startswith('Indéterminé'))

    def test_demo_decks_are_complete(self):
        for label in SCENARIOS:
            deck = scenario_deck(label)
            self.assertEqual(len(deck.cards), 52)
            self.assertEqual(set(deck.cards), set(standard_cards()))
            self.assertEqual(deck.cards, scenario_deck(label).cards)
        self.assertIsNone(scenario_deck(RANDOM_LABEL))
        with self.assertRaises(ValueError): scenario_deck('inconnu')

    def test_three_demonstrations(self):
        cases = [
            ('Démo 1 — Connaissances', ('stand',), 990),
            ('Démo 1 — Variante As + 6', ('stand',), 990),
            ('Démo 2 — Split et Double', ('split','double','stand'), 1010),
            ('Démo 3 — Séparation des As', ('split',), 1020),
            ('Démo 3 — Naturel', (), 1015),
        ]
        for label, actions, expected in cases:
            with self.subTest(label=label):
                g = BlackjackEngine()
                g.new_round(10, scenario_deck(label))
                for action in actions: g.act(action)
                self.assertEqual(g.phase, 'finished')
                self.assertEqual(g.chips, expected)

    def test_quantifier_scope_and_definition_environment(self):
        from logic.fol_logic import Model, Eq, And
        x, y = Var('x'), Var('y')
        model = Model((0,1), {}, definitions={'Zero': (('x',), Eq(x, Const(0)))})
        env = {'x': 1}
        self.assertTrue(evaluate(And(Exists(x, Atom('Zero', x)), Eq(x, Const(1))), model, env))
        self.assertFalse(evaluate(Exists(x, ForAll(y, Eq(x,y))), model))
        self.assertTrue(evaluate(ForAll(y, Exists(x, Eq(x,y))), model))
        self.assertEqual(env, {'x': 1})

    def test_fol_model_is_a_snapshot(self):
        g = game('8', '9', '8', 'K', '2')
        model = build_model(g)
        query = Atom('CanDouble', Const('h0'), Const('s'))
        self.assertTrue(evaluate(query, model))
        g.act('hit')
        self.assertTrue(evaluate(query, model), 'Un ancien modèle doit conserver son interprétation')
        self.assertFalse(evaluate(query, build_model(g)))

    def test_score_function_is_closed_on_domain(self):
        model = build_model(game('8', '9', '8', 'K'))
        self.assertIn(21, model.domain)
        for h in model.domain:
            for s in model.domain:
                self.assertIn(model.functions['Score'](h, s), model.domain)

    def test_numeric_relation_is_total_on_mixed_domain(self):
        model = build_model(game('8', '9', '8', 'K'))
        x = Var('x')
        self.assertFalse(evaluate(Compare('<', Const('P'), Const(21)), model))
        self.assertTrue(evaluate(ForAll(x, Exists(Var('n'),
            Compare('>=', Func('Score', (x, Const('s'))), Var('n')))), model))

    def test_partial_split_exhaustion_updates_knowledge(self):
        g = game('8', 'A', '8', 'K', '2')
        g.act('split')
        self.assertEqual(g.phase, 'void')
        self.assertEqual(g.chips, 100)
        self.assertEqual(g.knowledge.observation, g.public_observation())
        self.assertNotIn(Card('2', '♠'), g.knowledge.worlds)
        self.assertEqual(len(g.knowledge.worlds), 48)

    def test_invalid_deck_object_is_rejected(self):
        with self.assertRaises(ValueError): Deck(['A♠'])

    def test_invalid_observation_object_is_rejected(self):
        with self.assertRaises(ValueError):
            KripkeModel(PublicObservation(('8♠',), (Card('A', '♥'),)))

    def test_formula_really_controls_engine(self):
        g = game('8', '9', '8', 'K', '2')
        # Substituer une formule fausse doit empêcher la transition malgré la main valide.
        with patch.dict(RULES, {'CanHit': Compare('>', Const(0), Const(21))}):
            self.assertFalse(g.available_actions()['hit'])
            with self.assertRaises(ValueError): g.act('hit')
        self.assertEqual(len(g.hands[0].cards), 2)
        self.assertTrue(g.available_actions()['hit'])

    def test_scores_against_enumeration_of_all_ace_values(self):
        for size in range(1, 5):
            for ranks in combinations_with_replacement(RANKS, size):
                hand = cards(*ranks)
                totals = [sum(values) for values in product(*[(1, 11) if c.rank == 'A' else (c.value,) for c in hand])]
                safe = [n for n in totals if n <= 21]
                self.assertEqual(score(hand), max(safe) if safe else min(totals), ranks)

    def test_results_against_independent_table(self):
        # Totaux et statuts attendus écrits explicitement, sans utiliser Score ou les résultats du jeu.
        player_cases = [(('K','6'),16,False,False), (('K','7'),17,False,False),
                        (('K','Q'),20,False,False), (('A','K'),21,True,False),
                        (('A','K'),21,False,True), (('7','6','8'),21,False,False),
                        (('K','Q','2'),22,False,False)]
        dealer_cases = [(('K','7'),17,False), (('K','8'),18,False),
                        (('K','Q'),20,False), (('A','K'),21,True),
                        (('7','6','8'),21,False), (('K','Q','2'),22,False)]
        for pr, ps, pn, split in player_cases:
            for dr, ds, dn in dealer_cases:
                with self.subTest(player=pr, split=split, dealer=dr):
                    g = BlackjackEngine(90)
                    all_cards = cards(*pr, *dr)
                    g.hands = [Hand(all_cards[:len(pr)], Decimal(10), split, True)]
                    g.dealer = Hand(all_cards[len(pr):])
                    g.phase = 'settling'
                    g.deck = Deck([])
                    if ps > 21: expected = 'Lose'
                    elif pn or dn: expected = 'Push' if pn == dn else 'Win' if pn else 'Lose'
                    elif ds > 21 or ps > ds: expected = 'Win'
                    elif ps == ds: expected = 'Push'
                    else: expected = 'Lose'
                    truths = {name: holds(g, name, 0) for name in ('Win', 'Push', 'Lose')}
                    self.assertEqual([name for name, truth in truths.items() if truth], [expected])
                    g._settle()
                    credit = Decimal('25') if expected == 'Win' and pn else 20 if expected == 'Win' else 10 if expected == 'Push' else 0
                    self.assertEqual(g.chips, 90 + credit)

    def test_double_push_and_double_bust(self):
        g = game('5','K','6','Q','9')
        g.act('double')
        self.assertEqual(g.chips, 100)
        g = game('K','9','6','8','Q')
        g.act('double')
        self.assertEqual(g.chips, 80)

    def test_exact_budget_and_restart(self):
        g = game('8','9','8','K','2','3', chips=20)
        self.assertTrue(g.available_actions()['split'])
        g.act('split')
        self.assertEqual(g.chips, 0)
        self.assertFalse(g.available_actions()['double'])
        g.act('stand')
        g.act('stand')
        self.assertEqual(g.chips, 0)
        with self.assertRaises(ValueError): g.new_round(1)
        g = game('8','9','8','K')
        g.act('stand')
        balance = g.chips
        g.new_round(10, Deck(cards('5','9','6','8','K')))
        self.assertFalse(g.split_used)
        self.assertFalse(g.revealed)
        self.assertEqual(g.chips, balance-10)
        self.assertEqual(len(g.knowledge_history), 1)

    def test_split_first_hand_bust_second_still_playable(self):
        g = game('8','9','8','8','K','2','Q')
        g.act('split')
        g.act('hit')
        self.assertEqual(g.phase, 'player')
        self.assertEqual(g.active, 1)
        g.act('stand')
        self.assertEqual(g.chips, 80)

    def test_s5_factivity_and_introspection(self):
        m = game('8','A','8','K').knowledge
        phi = Proposition('DealerHasBlackjack')
        for a in ('P','D'):
            k = Knowledge(a, phi)
            for w in m.worlds:
                known = m.evaluate(k,w)
                self.assertTrue(not known or m.evaluate(phi,w))
                self.assertTrue(not known or m.evaluate(Knowledge(a,k),w))
                self.assertTrue(known or m.evaluate(Knowledge(a,Neg(k)),w))

    def test_revelation_is_a_restriction_and_truthful(self):
        g = game('8','A','8','6')
        old = g.knowledge
        g.act('stand')
        self.assertLessEqual(set(g.knowledge.worlds), set(old.worlds))
        self.assertEqual(g.knowledge.worlds, (g.public_observation().revealed_hidden,))

    def test_dealer_draw_keeps_initial_blackjack_distinct(self):
        g = game('K','5','8','6','K')
        g.act('stand')
        self.assertEqual(g.dealer.score, 21)
        self.assertTrue(g.knowledge.facts()['K_P(¬DealerHasBlackjack)'])
        self.assertEqual(g.knowledge.observation, g.public_observation())
        self.assertEqual(len(g.knowledge.worlds), 1)

    def test_secret_noninterference_after_same_hit(self):
        a, b = game('8','A','8','K','2'), game('8','A','8','6','2')
        a.act('hit')
        b.act('hit')
        self.assertEqual(a.knowledge.explain(), b.knowledge.explain())
        self.assertEqual(a.knowledge_history, b.knowledge_history)

    def test_no_empty_knowledge_model(self):
        all_cards = standard_cards()
        with self.assertRaises(ValueError):
            KripkeModel(PublicObservation(all_cards[1:], all_cards[:1]))
