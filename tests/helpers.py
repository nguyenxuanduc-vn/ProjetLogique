from game.cards import Card, SUITS
from game.deck import Deck
from game.blackjack_engine import BlackjackEngine


def cards(*ranks):
    used = {}
    result = []
    for rank in ranks:
        rank = str(rank)
        n = used.get(rank, 0)
        result.append(Card(rank, SUITS[n]))
        used[rank] = n + 1
    return result


def game(*ranks, chips=100, bet=10):
    g = BlackjackEngine(chips)
    g.new_round(bet, Deck(cards(*ranks)))
    return g
