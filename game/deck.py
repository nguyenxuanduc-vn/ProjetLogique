import random
from game.cards import Card, standard_cards


class DeckEmpty(RuntimeError):
    pass


class Deck:
    """La première carte de la liste est la prochaine distribuée."""

    def __init__(self, cards: list[Card] | None = None):
        self.cards = list(standard_cards() if cards is None else cards)
        if not all(isinstance(card, Card) for card in self.cards):
            raise ValueError('Le paquet doit contenir uniquement des objets Card')
        if len(set(self.cards)) != len(self.cards):
            raise ValueError('Une carte physique ne peut apparaître deux fois')
        if cards is None:
            random.shuffle(self.cards)

    def draw(self) -> Card:
        if not self.cards:
            raise DeckEmpty('Paquet épuisé')
        return self.cards.pop(0)
