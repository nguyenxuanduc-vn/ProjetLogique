import unittest
from game.cards import Card
from logic.epistemic_logic import PublicObservation, KripkeModel, Proposition, Knowledge, Neg
from helpers import game


class EpistemicTests(unittest.TestCase):
    def setUp(self):
        self.g = game('8','A','8','K','2')
        self.m = self.g.knowledge
        self.bj = Proposition('DealerHasBlackjack')

    def test_worlds_and_multiplicity(self):
        self.assertEqual(len(self.m.worlds),49)
        for card in self.g.public_observation().player_cards + self.g.public_observation().dealer_visible:
            self.assertNotIn(card,self.m.worlds)
        self.assertEqual(sum(c.rank == '8' for c in self.m.worlds),2)

    def test_relations(self):
        for w in self.m.worlds:
            self.assertEqual(self.m.accessible('P',w),self.m.worlds)
            self.assertEqual(self.m.accessible('D',w),(w,))
        # Universelle et identité : réflexives, symétriques, transitives.
        for agent in ('P','D'):
            for w in self.m.worlds:
                self.assertIn(w,self.m.accessible(agent,w))
                for v in self.m.accessible(agent,w):
                    self.assertIn(w,self.m.accessible(agent,v))
                    self.assertEqual(self.m.accessible(agent,w),self.m.accessible(agent,v))

    def test_ignorance_not_knowledge_of_negation(self):
        w = self.m.worlds[0]
        self.assertTrue(self.m.evaluate(Neg(Knowledge('P',self.bj)),w))
        self.assertFalse(self.m.evaluate(Knowledge('P',Neg(self.bj)),w))
        self.assertTrue(self.m.evaluate(Neg(Knowledge('P',Neg(self.bj))),w))

    def test_reveal_blackjack(self):
        self.g.act('stand')
        self.assertEqual(len(self.g.knowledge.worlds),1)
        self.assertTrue(self.g.knowledge.facts()['K_P(DealerHasBlackjack)'])

    def test_reveal_six(self):
        g = game('8','A','8','6')
        self.assertFalse(g.knowledge.facts()['K_P(¬DealerHasBlackjack)'])
        g.act('stand')
        self.assertTrue(g.knowledge.facts()['K_P(¬DealerHasBlackjack)'])
        self.assertTrue(g.knowledge.facts()['K_P(DealerScoreIs17)'])

    def test_public_hit_filters_worlds(self):
        self.g.act('hit')
        self.assertEqual(len(self.g.knowledge.worlds),48)
        self.assertNotIn(Card('2','♠'),self.g.knowledge.worlds)

    def test_no_secret_leak(self):
        other = game('8','A','8','6','2')
        self.assertEqual(self.g.public_observation(),other.public_observation())
        self.assertEqual(self.g.knowledge.worlds,other.knowledge.worlds)
        self.assertEqual(self.g.knowledge.valuation,other.knowledge.valuation)
        self.assertEqual(self.g.knowledge.explain(),other.knowledge.explain())

    def test_dealer_knows_at_each_world(self):
        for w in self.m.worlds:
            self.assertEqual(self.m.evaluate(Knowledge('D',self.bj),w), self.m.evaluate(self.bj,w))

    def test_known_non_blackjack_with_low_upcard(self):
        g = game('8','7','8','K')
        self.assertTrue(g.knowledge.facts()['K_P(¬DealerHasBlackjack)'])

    def test_reject_inconsistent_observation(self):
        c = Card('A','♠')
        self.assertRaises(ValueError,KripkeModel,PublicObservation((c,),(c,)))
        self.assertRaises(ValueError,KripkeModel,PublicObservation((),(c,),c))
