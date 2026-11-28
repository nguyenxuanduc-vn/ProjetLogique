from dataclasses import dataclass, field
from decimal import Decimal
from game.cards import Card


def score(cards: list[Card] | tuple[Card, ...]) -> int:
    total = sum(c.value for c in cards)
    aces = sum(c.rank == 'A' for c in cards)
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total


@dataclass
class Hand:
    cards: list[Card] = field(default_factory=list)
    bet: Decimal = Decimal(0)
    from_split: bool = False
    done: bool = False
    outcome: str = ''

    @property
    def score(self) -> int:
        return score(self.cards)
