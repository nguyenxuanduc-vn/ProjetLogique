"""Transitions du jeu ; autorisations et règlements interrogent les formules FOL."""
from decimal import Decimal, InvalidOperation
from game.deck import Deck, DeckEmpty
from game.hand import Hand
from logic.fol_rules import ACTIONS, holds
from logic.epistemic_logic import PublicObservation, KripkeModel


class BlackjackEngine:
    def __init__(self, chips=1000):
        self.chips = Decimal(str(chips))
        if not self.chips.is_finite() or self.chips < 0: raise ValueError('Solde invalide')
        self.hands: list[Hand] = []
        self.dealer = Hand()
        self.phase = 'idle'
        self.active = 0
        self.split_used = False
        self.revealed = False
        self.actions: list[str] = []
        self.knowledge: KripkeModel | None = None
        self.knowledge_history: list[str] = []
        self.message = 'Choisissez une mise puis lancez une manche.'

    def new_round(self, bet=20, deck: Deck | None = None):
        if self.phase in ('player', 'settling'): raise ValueError('Terminez la manche en cours')
        try: amount = Decimal(str(bet))
        except InvalidOperation: raise ValueError('Mise invalide') from None
        if not amount.is_finite() or amount <= 0 or amount != amount.to_integral_value() or amount > self.chips:
            raise ValueError('La mise doit être un entier positif disponible')
        self.deck = deck if deck is not None else Deck()
        self.hands = [Hand(bet=amount)]
        self.dealer = Hand()
        self.chips -= amount
        self.active, self.split_used, self.revealed = 0, False, False
        self.actions, self.knowledge_history = [], []
        self.knowledge = None
        self.phase = 'player'
        try:
            for _ in range(2):
                self.hands[0].cards.append(self.deck.draw())
                self.dealer.cards.append(self.deck.draw())
        except DeckEmpty:
            self._void()
            return
        self.message = 'À vous de jouer — variante sans vérification anticipée.'
        self._update_knowledge('Distribution')
        if holds(self, 'NaturalBlackjack', 0):
            self.hands[0].done = True
            self._advance()

    def available_actions(self) -> dict[str, bool]:
        return {action: holds(self, rule, self.active) for action, rule in ACTIONS.items()}

    def act(self, action: str):
        if action not in ACTIONS or not self.available_actions()[action]:
            raise ValueError('Action interdite par les règles FOL')
        hand = self.hands[self.active]
        self.actions.append(action)
        try:
            if action == 'stand': hand.done = True
            elif action in ('hit', 'double'):
                if action == 'double':
                    self.chips -= hand.bet
                    hand.bet *= 2
                hand.cards.append(self.deck.draw())
                hand.done = action == 'double' or hand.score >= 21
            elif action == 'split':
                self.chips -= hand.bet
                self.split_used = True
                a, b = hand.cards
                self.hands = [Hand([a], hand.bet, True), Hand([b], hand.bet, True)]
                for item in self.hands:
                    item.cards.append(self.deck.draw())
                    item.done = a.rank == 'A' or item.score == 21
            self._update_knowledge(action.upper())
            self._advance()
        except DeckEmpty:
            self._void()

    def _advance(self):
        while self.active < len(self.hands) and self.hands[self.active].done:
            self.active += 1
        if self.active < len(self.hands): return
        self.active = len(self.hands) - 1
        self._settle()

    def _settle(self):
        self.phase = 'settling'
        self.revealed = True
        self._update_knowledge('Révélation')
        try:
            needs_play = any(not holds(self, 'Bust', i) and not holds(self, 'NaturalBlackjack', i)
                             for i in range(len(self.hands)))
            while needs_play and self.dealer.score < 17:
                self.dealer.cards.append(self.deck.draw())
                self._update_knowledge('Le croupier tire')
        except DeckEmpty:
            self._void()
            return
        for i, hand in enumerate(self.hands):
            if holds(self, 'Push', i):
                hand.outcome = 'Égalité'
                self.chips += hand.bet
            elif holds(self, 'Win', i):
                natural = holds(self, 'NaturalBlackjack', i)
                hand.outcome = 'Blackjack !' if natural else 'Victoire'
                self.chips += hand.bet * (Decimal('2.5') if natural else 2)
            elif holds(self, 'Lose', i): hand.outcome = 'Défaite'
            else: raise RuntimeError('Aucun résultat logique')
        self.phase = 'finished'
        self.message = ' / '.join(h.outcome for h in self.hands)

    def _void(self):
        """Politique explicite : annulation totale et restitution des mises engagées."""
        for hand in self.hands:
            self.chips += hand.bet
            hand.done, hand.outcome = True, 'Annulée'
        self.phase = 'void'
        self.message = 'Paquet épuisé : manche annulée, toutes les mises sont restituées.'
        if len(self.dealer.cards) >= 2:
            self._update_knowledge('Annulation — observations conservées')

    def public_observation(self) -> PublicObservation:
        if len(self.dealer.cards) < 2: raise ValueError('Distribution incomplète')
        # L'accès à la carte secrète est strictement conditionné à sa révélation publique.
        return PublicObservation(tuple(c for h in self.hands for c in h.cards),
                                 (self.dealer.cards[0], *self.dealer.cards[2:]),
                                 self.dealer.cards[1] if self.revealed else None,
                                 tuple(self.actions))

    def _update_knowledge(self, event: str):
        self.knowledge = KripkeModel(self.public_observation())
        facts = self.knowledge.facts()
        self.knowledge_history.append(f'{event} : {len(self.knowledge.worlds)} mondes ; '
                                      f'K_P(BJ)={facts["K_P(DealerHasBlackjack)"]} ; '
                                      f'K_P(¬BJ)={facts["K_P(¬DealerHasBlackjack)"]}')
