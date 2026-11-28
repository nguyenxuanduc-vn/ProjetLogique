"""Définitions FOL acycliques : seules les observations primitives sont en Python."""
from copy import deepcopy
from game.cards import standard_cards
from logic.fol_logic import (Var, Const, Func, Atom, Not, And, Or, Exists,
                             Compare, Eq, Model, evaluate, render)

h, s, p, c, d = map(Var, ('h', 's', 'p', 'c', 'd'))
sc = Func('Score', (h, s))
ds = Func('Score', (Const('dealer'), s))
typed = And(Atom('Hand', h), Atom('State', s))
natural = And(typed, Atom('TwoCards', h, s), Not(Atom('FromSplit', h, s)), Eq(sc, Const(21)))
bust = And(typed, Compare('>', sc, Const(21)))
live = And(typed, Atom('Active', h, s),
           Exists(p, And(Atom('Player', p), Atom('HandOf', h, p, s), Atom('Turn', p, s))),
           Compare('<', sc, Const(21)))
pair = Exists(c, Exists(d, And(Atom('HasCard', h, c, s), Atom('HasCard', h, d, s),
                               Not(Eq(c, d)), Atom('SameRank', c, d))))
funded = Exists(p, And(Atom('HandOf', h, p, s), Atom('EnoughChips', p, h, s)))
eligible = And(typed, Atom('Settling', s), Atom('HandOf', h, Const('P'), s))
hn = Atom('NaturalBlackjack', h, s)
dn = Atom('NaturalBlackjack', Const('dealer'), s)
hb = Atom('Bust', h, s)
db = Atom('Bust', Const('dealer'), s)
win = And(eligible, Not(hb), Or(And(hn, Not(dn)),
          And(Not(hn), Not(dn), Or(db, Compare('>', sc, ds)))))
push = And(eligible, Not(hb), Or(And(hn, dn),
           And(Not(hn), Not(dn), Not(db), Eq(sc, ds))))
RULES = {
    'Bust': bust,
    'NaturalBlackjack': natural,
    'CanHit': live,
    'CanStand': live,
    'CanDouble': And(live, Atom('TwoCards', h, s), funded),
    'CanSplit': And(live, Atom('TwoCards', h, s), funded, Atom('NoSplitYet', s), pair),
    'Win': win,
    'Push': push,
    'Lose': And(eligible, Not(Atom('Win', h, s)), Not(Atom('Push', h, s))),
}
ACTIONS = {'hit': 'CanHit', 'stand': 'CanStand', 'double': 'CanDouble', 'split': 'CanSplit'}


def build_model(game) -> Model:
    """Un instantané fini. Les identifiants de mains sont distincts des cartes et agents."""
    hands = {f'h{i}': hand for i, hand in enumerate(deepcopy(game.hands))}
    hands['dealer'] = deepcopy(game.dealer)
    phase, active, chips, split_used = game.phase, game.active, game.chips, game.split_used
    state = 's'
    cards = standard_cards()
    def valid(x, t): return isinstance(x, str) and x in hands and t == state
    predicates = {
        'Player': lambda x: x in ('P', 'D'),
        'Hand': lambda x: isinstance(x, str) and x in hands,
        'State': lambda x: x == state,
        'HandOf': lambda x, a, t: valid(x, t) and a == ('D' if x == 'dealer' else 'P'),
        'Turn': lambda a, t: a == 'P' and t == state and phase == 'player',
        'Active': lambda x, t: valid(x, t) and phase == 'player' and x == f'h{active}' and not hands[x].done,
        'HasCard': lambda x, card, t: valid(x, t) and card in hands[x].cards,
        'SameRank': lambda a, b: a in cards and b in cards and a.rank == b.rank,
        'TwoCards': lambda x, t: valid(x, t) and len(hands[x].cards) == 2,
        'FromSplit': lambda x, t: valid(x, t) and hands[x].from_split,
        'EnoughChips': lambda a, x, t: a == 'P' and valid(x, t) and chips >= hands[x].bet,
        'NoSplitYet': lambda t: t == state and not split_used,
        'Settling': lambda t: t == state and phase in ('settling', 'finished'),
    }
    # Le domaine contient aussi les constantes numériques et toute l'image de Score.
    numbers = tuple(sorted({0, 21, *(hand.score for hand in hands.values())}))
    return Model(('P', 'D', state, *hands, *cards, *numbers), predicates,
                 {'Score': lambda x, t: hands[x].score if valid(x, t) else 0},
                 {name: (('h', 's'), body) for name, body in RULES.items()})


def holds(game, name: str, index: int | str) -> bool:
    key = f'h{index}' if isinstance(index, int) else index
    return evaluate(Atom(name, Const(key), Const('s')), build_model(game))


def explain(game, action: str) -> str:
    name = ACTIONS[action]
    model = build_model(game)
    env = {'h': f'h{game.active}', 's': 's'}
    body = RULES[name]
    clauses = body.args if body.op == 'and' else (body,)
    lines = [f'{name}(h,s) ↔ {render(body)}',
             'Décision : ' + ('autorisée' if evaluate(body, model, env) else 'interdite')]
    lines += [('VRAI : ' if evaluate(f, model, env) else 'FAUX : ') + render(f) for f in clauses]
    return '\n'.join(lines)
