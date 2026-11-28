"""Démonstration déterministe sans fenêtre : python demo.py."""
from game.cards import Card
from game.deck import Deck
from game.blackjack_engine import BlackjackEngine
from logic.fol_rules import explain


def main():
    g = BlackjackEngine(100)
    g.new_round(10, Deck([Card('8', '♠'), Card('A', '♥'), Card('8', '♦'), Card('K', '♣')]))
    print('JOUEUR : 8♠ 8♦ ; CROUPIER : A♥ et carte cachée\n')
    print(explain(g, 'split'))
    print('\nAVANT RÉVÉLATION\n' + g.knowledge.explain())
    g.act('stand')
    print('\nAPRÈS RÉVÉLATION\n' + g.knowledge.explain())
    print('\nRésultat :', g.message, '— solde :', g.chips)
    assert g.knowledge.facts()['K_P(DealerHasBlackjack)']
    assert g.chips == 90


if __name__ == '__main__':
    main()
