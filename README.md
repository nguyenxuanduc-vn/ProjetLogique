# Blackjack — logique du premier ordre et logique épistémique

Projet pédagogique en Python 3.11+ pour un module de logique de troisième année d'école d'ingénieurs. Un joueur humain affronte un croupier déterministe dans une interface Tkinter/ttk en français. Seuls des jetons virtuels sont utilisés.

Les deux logiques sont exécutées : les formules FOL déterminent les actions et le règlement des mains ; les formules épistémiques déterminent les connaissances affichées à partir des seules observations publiques.

## Installation et lancement

Aucune dépendance Python externe, aucun compte et aucune connexion réseau ne sont nécessaires. Ouvrir ce dossier `blackjack_logic` dans VS Code, sélectionner Python 3.11 ou ultérieur, puis exécuter dans son terminal :

```console
python main.py
```

Sous Windows, installer Python avec Tcl/Tk (inclus dans l'installation standard) ; `py main.py` est une alternative si le lanceur Python est configuré. Sous Linux, installer le paquet Tk de la distribution si nécessaire, par exemple `sudo apt install python3-tk` sur Debian/Ubuntu, puis utiliser `python3` à la place de `python`.

Le bouton **Nouvelle manche** engage la mise. Les boutons **Tirer**, **Rester**, **Doubler** et **Séparer** sont activés selon le modèle FOL. Une manche en cours doit être terminée avant d'en démarrer une autre. Fermer puis relancer le programme réinitialise les 1 000 jetons ; le solde n'est pas sauvegardé.

## Tests et démonstration

Depuis le dossier contenant `main.py` :

```console
python -m unittest discover -s tests -v
python demo.py
python gui_smoke.py
```

La suite principale comprend 58 tests, notamment 120 manches reproductibles, une table indépendante de 42 résultats et une comparaison exhaustive des 2 379 combinaisons de rangs de une à quatre cartes avec toutes les valeurs possibles des As. Elle ne crée pas de fenêtre ; son test d'importation de l'interface nécessite cependant le module Tkinter. `gui_smoke.py` construit une vraie fenêtre masquée et vérifie aussi les cinq scénarios des trois démonstrations en invoquant les boutons : il nécessite un environnement graphique. `demo.py` ne nécessite pas Tkinter.

La démonstration distribue 8♠ et 8♦ au joueur, A♥ et une carte cachée au croupier. La séparation est logiquement autorisée. Le joueur ignore si le croupier a un Blackjack (49 mondes). Il reste ; le Roi de trèfle est révélé, il ne reste qu'un monde et `K_P(DealerHasBlackjack)` devient vrai. Solde final : 90 pour un solde initial de 100 et une mise de 10.

Voir `VALIDATION.md` pour les vérifications réellement effectuées dans l'environnement de réalisation.

Pour présenter le projet, sélectionner un scénario dans la liste à droite de **Nouvelle manche**, saisir une mise de 10, puis démarrer la manche. Les trois démonstrations sont décrites dans `SOUTENANCE.md` (avec deux variantes complémentaires). Le solde est conservé entre les manches ; sélectionner un scénario ne réinitialise pas les jetons. Revenir à **Jeu aléatoire** pour le jeu normal. Le diagnostic sous les boutons indique ce que le joueur sait effectivement du Blackjack du croupier.

`AUDIT_LOGIQUE.md` présente l'évaluation critique, les défauts corrigés et les limites. `SOUTENANCE.md` contient un oral de 5 à 7 minutes, les manipulations et dix questions techniques avec réponses.

## Règles de la variante

- Un nouveau paquet standard de 52 cartes est mélangé à chaque manche. La distribution alterne joueur, croupier, joueur, croupier ; la seconde carte du croupier est cachée.
- Les figures valent 10. Les As valent 11 puis sont réduits à 1 autant que nécessaire. Un total supérieur à 21 perd.
- Le croupier reste sur tous les 17, même souples (S17). Il ne tire pas si toutes les mains sont déjà perdantes par dépassement ou sont des Blackjacks naturels.
- **No-peek** : le croupier ne vérifie pas sa carte cachée pendant les décisions du joueur. Un Blackjack du croupier fait perdre aussi les mises supplémentaires de Double et Split ; il fait égalité contre un Blackjack naturel du joueur.
- Un Blackjack naturel est un 21 à deux cartes non issues d'une séparation. Il gagne 3:2 ; une victoire ordinaire gagne 1:1 ; une égalité rend la mise. Les crédits incluent la restitution de la mise : respectivement 2,5×, 2× et 1×. `Decimal` conserve exactement les demi-jetons. Les mises saisies sont des entiers strictement positifs.
- Tirer ajoute une carte ; rester termine la main. À 21, la main se termine automatiquement.
- Doubler est permis sur deux cartes, même après séparation hors As, si le solde couvre la mise supplémentaire. Une seule carte est tirée et la main se termine.
- Séparer exige deux cartes de même **rang** (K et Q ne suffisent pas) et la mise supplémentaire disponible. Une seule séparation, sans nouvelle séparation. Une carte est distribuée à chacune des nouvelles mains, puis elles sont jouées dans l'ordre.
- Après séparation des As, une seule carte par main et arrêt automatique. Un 21 après séparation n'est jamais naturel.
- La carte cachée est révélée à la résolution, même si le joueur a dépassé 21. Le Blackjack naturel du joueur termine immédiatement ses décisions.
- **Paquet épuisé** : toute la manche est annulée et toutes les mises engagées sont restituées, y compris les suppléments. Cette règle explicite sert notamment aux paquets courts de test. Aucun nouveau mélange n'intervient au milieu d'une manche.

## Organisation

```text
main.py                  point d'entrée graphique
demo.py                  démonstration sans fenêtre
gui_smoke.py             vérification des widgets Tk
game/cards.py            cartes physiques immuables
game/deck.py             mélange et paquet injectable
game/hand.py             mains et calcul des scores
game/blackjack_engine.py  transitions, mises et observations publiques
game/scenarios.py         paquets complets pour les démonstrations dans l'interface
logic/fol_logic.py       termes, formules, modèle et évaluateur FOL
logic/fol_rules.py       définitions exécutables, interprétation et explications
logic/epistemic_logic.py observations, modèle de Kripke, modalités et explications
ui/blackjack_gui.py      table et onglets pédagogiques
tests/                   tests unitaires et d'intégration
LOGIC_EXPLANATION.md     formalisation détaillée pour la soutenance
AUDIT_LOGIQUE.md         évaluation critique et corrections
SOUTENANCE.md            oral, démonstrations et questions techniques
```

## Montrer les logiques à l'enseignant

1. Ouvrir `logic/fol_rules.py`, repérer `RULES['CanSplit']`, puis `evaluate` dans `logic/fol_logic.py`.
2. Montrer que `BlackjackEngine.available_actions()` et `act()` interrogent ces règles et que l'interface utilise les mêmes réponses.
3. Montrer `Win`, `Push`, `Lose`, puis leur usage dans `_settle()`.
4. Exécuter `demo.py`, puis montrer `PublicObservation`, `KripkeModel.accessible()` et `KripkeModel.evaluate()`.
5. Ouvrir les onglets de l'interface : conditions FOL vraies/fausses, mondes encore possibles, modalités et évolution des connaissances.

## Limites assumées

Pas d'assurance, abandon, multi-joueur, re-split, historique persistant ni argent réel. Le modèle FOL est un évaluateur sur modèle fini, pas un prouveur automatique ni un analyseur de texte logique. Les définitions sont du code Python construisant un arbre syntaxique ; elles ne sont pas saisies sous forme de chaînes.

Le modèle épistémique représente uniquement l'identité de la carte cachée, pas l'ordre des futures cartes. Il n'est pas probabiliste. `DealerWillBust` est volontairement exclu. Le paquet réduit injecté sert à contrôler la simulation ; sa composition et son ordre ne constituent pas une information donnée au joueur, qui raisonne toujours sur un paquet standard initial. Les transitions du croupier sont immédiates, sans animation temporelle ; leurs effets sur les connaissances sont conservés dans le journal.
