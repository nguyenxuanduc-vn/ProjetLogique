"""Distributions publiques de démonstration, injectées sans changer les règles."""
from game.cards import standard_cards
from game.deck import Deck


RANDOM_LABEL = 'Jeu aléatoire'
SCENARIOS = {
    'Démo 1 — Connaissances': ('8', 'A', '8', 'K'),
    'Démo 1 — Variante As + 6': ('8', 'A', '8', '6'),
    'Démo 2 — Split et Double': ('8', '9', '8', '8', '2', '3', 'K'),
    'Démo 3 — Séparation des As': ('A', '9', 'A', '8', 'K', 'Q'),
    'Démo 3 — Naturel': ('A', '9', 'K', '8'),
}


def scenario_deck(label: str) -> Deck | None:
    """Préfixe fixé, complété à 52 cartes distinctes ; None laisse le jeu mélanger."""
    if label == RANDOM_LABEL:
        return None
    if label not in SCENARIOS:
        raise ValueError('Scénario inconnu')
    remaining = list(standard_cards())
    prefix = []
    for rank in SCENARIOS[label]:
        card = next(c for c in remaining if c.rank == rank)
        prefix.append(card)
        remaining.remove(card)
    return Deck(prefix + remaining)
