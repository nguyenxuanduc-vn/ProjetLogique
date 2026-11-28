"""Modèle réduit : une carte physique cachée par monde, aucun ordre futur."""
from dataclasses import dataclass
from game.cards import Card, standard_cards
from game.hand import score


@dataclass(frozen=True)
class PublicObservation:
    player_cards: tuple[Card, ...]
    dealer_visible: tuple[Card, ...]
    revealed_hidden: Card | None = None
    actions: tuple[str, ...] = ()


@dataclass(frozen=True)
class Proposition:
    name: str


@dataclass(frozen=True)
class Neg:
    formula: object


@dataclass(frozen=True)
class Knowledge:
    agent: str
    formula: object


@dataclass(frozen=True)
class Conjunction:
    formulas: tuple


@dataclass(frozen=True)
class Disjunction:
    formulas: tuple


class KripkeModel:
    """R_P est universelle sur W ; R_D est l'identité (D voit sa carte)."""

    def __init__(self, observation: PublicObservation):
        self.observation = observation
        if not observation.dealer_visible:
            raise ValueError('Une carte visible du croupier est nécessaire')
        observed = observation.player_cards + observation.dealer_visible
        hidden = observation.revealed_hidden
        if not all(isinstance(c, Card) for c in observed) or (hidden is not None and not isinstance(hidden, Card)):
            raise ValueError('Les observations doivent contenir des cartes physiques valides')
        if len(set(observed)) != len(observed):
            raise ValueError('Observations physiques incohérentes')
        if hidden is not None and hidden in observed:
            raise ValueError('Carte révélée déjà comptée')
        self.worlds = (hidden,) if hidden is not None else tuple(c for c in standard_cards() if c not in observed)
        if not self.worlds:
            raise ValueError('Aucun monde cohérent')
        self.valuation = {}
        for w in self.worlds:
            initial = (observation.dealer_visible[0], w)
            self.valuation[w] = {
                'DealerHasBlackjack': score(initial) == 21,
                'DealerHiddenCardIsTenValue': w.value == 10,
                'DealerScoreIs17': score((*observation.dealer_visible, w)) == 17,
            }

    def accessible(self, agent: str, world: Card) -> tuple[Card, ...]:
        if world not in self.worlds: raise ValueError('Monde absent')
        if agent == 'P': return self.worlds
        if agent == 'D': return (world,)
        raise ValueError('Agent inconnu')

    def evaluate(self, formula, world: Card) -> bool:
        if world not in self.worlds: raise ValueError('Monde absent')
        if isinstance(formula, Proposition): return self.valuation[world][formula.name]
        if isinstance(formula, Neg): return not self.evaluate(formula.formula, world)
        if isinstance(formula, Conjunction): return all(self.evaluate(f, world) for f in formula.formulas)
        if isinstance(formula, Disjunction): return any(self.evaluate(f, world) for f in formula.formulas)
        if isinstance(formula, Knowledge):
            return all(self.evaluate(formula.formula, w) for w in self.accessible(formula.agent, world))
        raise TypeError('Formule modale inconnue')

    def facts(self) -> dict[str, bool]:
        bj = Proposition('DealerHasBlackjack')
        formulas = {
            'K_P(DealerHasBlackjack)': Knowledge('P', bj),
            '¬K_P(DealerHasBlackjack)': Neg(Knowledge('P', bj)),
            'K_P(¬DealerHasBlackjack)': Knowledge('P', Neg(bj)),
            '¬K_P(¬DealerHasBlackjack)': Neg(Knowledge('P', Neg(bj))),
            'K_P(DealerHiddenCardIsTenValue)': Knowledge('P', Proposition('DealerHiddenCardIsTenValue')),
            'K_P(DealerScoreIs17)': Knowledge('P', Proposition('DealerScoreIs17')),
            '¬K_P(BJ) ∧ ¬K_P(¬BJ)': Conjunction((Neg(Knowledge('P', bj)), Neg(Knowledge('P', Neg(bj))))),
        }
        # R_P universelle : ces formules sont constantes sur W, aucun monde réel requis.
        return {label: self.evaluate(f, self.worlds[0]) for label, f in formulas.items()}

    def blackjack_status(self) -> str:
        """Diagnostic visible décidé par l'évaluation des modalités, jamais par le secret."""
        facts = self.facts()
        if facts['K_P(DealerHasBlackjack)']:
            return 'Certain : le croupier a un Blackjack naturel.'
        if facts['K_P(¬DealerHasBlackjack)']:
            return 'Certain : le croupier n’a pas de Blackjack naturel.'
        return 'Indéterminé : le joueur ne sait ni si le croupier a un Blackjack, ni s’il n’en a pas.'

    def explain(self) -> str:
        o = self.observation
        known = o.player_cards + o.dealer_visible + ((o.revealed_hidden,) if o.revealed_hidden else ())
        lines = [self.blackjack_status(), 'Cartes connues : ' + ', '.join(map(str, known)),
                 'Inconnu : ordre futur du paquet' + (' et carte cachée.' if o.revealed_hidden is None else '.'),
                 f'Mondes possibles : {len(self.worlds)}',
                 'Chaque monde propose une carte cachée : ' + ', '.join(map(str, self.worlds)),
                 'K_P(φ) est vrai exactement lorsque φ est vrai dans tous ces mondes.']
        lines += [f'{k} = {"VRAI" if v else "FAUX"}' for k, v in self.facts().items()]
        return '\n\n'.join(lines)
