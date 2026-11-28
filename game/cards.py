from dataclasses import dataclass

RANKS = ('A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K')
SUITS = ('♠', '♥', '♦', '♣')


@dataclass(frozen=True)
class Card:
    rank: str
    suit: str

    def __post_init__(self):
        if self.rank not in RANKS or self.suit not in SUITS:
            raise ValueError('Carte invalide')

    @property
    def value(self) -> int:
        return 11 if self.rank == 'A' else 10 if self.rank in ('J', 'Q', 'K') else int(self.rank)

    def __str__(self):
        return self.rank + self.suit


def standard_cards() -> tuple[Card, ...]:
    return tuple(Card(r, s) for s in SUITS for r in RANKS)
