import unittest
from logic.fol_logic import (Var, Const, Func, Atom, And, Or, Not, Implies, ForAll,
                             Exists, Eq, Compare, Model, evaluate)
from logic.fol_rules import ACTIONS, RULES, build_model, holds, explain
from helpers import game


class FOLTests(unittest.TestCase):
    def setUp(self):
        self.x = Var('x')
        self.model = Model((1,2,3), {'Positive': lambda n: n > 0, 'Even': lambda n: n % 2 == 0},
                           {'Next': lambda n: n % 3 + 1})

    def test_connectives(self):
        yes, no = Atom('Even', Const(2)), Atom('Even', Const(1))
        for formula, expected in [(And(yes,no),False), (And(yes,yes),True),
                                  (Or(yes,no),True), (Not(no),True),
                                  (Implies(no,no),True), (Implies(yes,no),False)]:
            self.assertEqual(evaluate(formula,self.model),expected)

    def test_quantifiers(self):
        self.assertTrue(evaluate(ForAll(self.x, Atom('Positive',self.x)),self.model))
        self.assertTrue(evaluate(Exists(self.x, Atom('Even',self.x)),self.model))
        self.assertFalse(evaluate(ForAll(self.x, Atom('Even',self.x)),self.model))
        self.assertFalse(evaluate(Exists(self.x, Compare('>',self.x,Const(3))),self.model))

    def test_functions_assignment_and_shadowing(self):
        env = {'x': 2}
        self.assertTrue(evaluate(Eq(Func('Next',(self.x,)),Const(3)),self.model,env))
        evaluate(ForAll(self.x,Atom('Positive',self.x)),self.model,env)
        self.assertEqual(env, {'x':2})
        self.assertTrue(evaluate(ForAll(self.x, Exists(Var('y'), Eq(self.x,Var('y')))),self.model))

    def test_empty_domain(self):
        m = Model((), {})
        self.assertTrue(evaluate(ForAll(self.x,Eq(self.x,self.x)),m))
        self.assertFalse(evaluate(Exists(self.x,Eq(self.x,self.x)),m))

    def test_actions(self):
        g = game('8','9','8','K','2')
        self.assertTrue(all(g.available_actions().values()))
        self.assertIn('autorisée',explain(g,'split'))
        g.act('hit')
        self.assertFalse(g.available_actions()['double'])
        self.assertFalse(g.available_actions()['split'])
        self.assertTrue(g.available_actions()['hit'])

    def test_same_rank_not_same_value(self):
        g = game('K','9','Q','8')
        self.assertFalse(g.available_actions()['split'])

    def test_bust_disables_hit(self):
        g = game('K','9','6','8','K')
        g.act('hit')
        self.assertFalse(holds(g,'CanHit',0))

    def test_universal_definition_consistency(self):
        g = game('8','9','8','K')
        model = build_model(g)
        h, s = Var('h'), Var('s')
        for action, name in ACTIONS.items():
            body = RULES[name]
            atom = Atom(name,h,s)
            equivalence = ForAll(h,ForAll(s,And(Implies(body,atom),Implies(atom,body))))
            self.assertTrue(evaluate(equivalence,model))
            self.assertEqual(g.available_actions()[action],evaluate(body,model,{'h':'h0','s':'s'}))
