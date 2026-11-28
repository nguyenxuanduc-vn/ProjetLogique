# Soutenance — Blackjack, règles formelles et connaissances

## Préparation

Lancer `python main.py` depuis le dossier du projet. Préparer une mise de **10 jetons** et ouvrir les onglets FOL et Connaissances. Les scénarios sont dans la liste à droite de **Nouvelle manche**. Les cartes sont fixées par `game/scenarios.py`, mais les transitions passent par le moteur normal et les mêmes évaluateurs.

Prévoir environ **6 minutes 30**, manipulations comprises. Le texte ci-dessous est destiné à être prononcé ; les indications entre crochets sont des gestes à effectuer. Les fiches de démonstration et les réponses aux questions servent de support, elles ne sont pas toutes lues pendant ces six minutes.

Avant la séance, exécuter :

```console
python -m unittest discover -s tests -v
python demo.py
python gui_smoke.py
```

Ouvrir aussi `logic/fol_rules.py`, `logic/fol_logic.py` et `logic/epistemic_logic.py` dans l'éditeur pour pouvoir montrer le code si l'enseignant le demande. Le compte rendu de validation précise les conditions d'exécution de ces commandes.

## Présentation orale : 5 à 7 minutes

### 0:00–0:40 — Problème et architecture

« Notre projet utilise le Blackjack pour distinguer deux questions logiques : quelles actions sont autorisées, et quelles informations le joueur connaît-il ? La première relève de la logique du premier ordre ; la seconde, de la logique épistémique.

Le jeu utilise un paquet de 52 cartes, des jetons virtuels, un croupier qui reste sur 17 et une variante sans vérification anticipée de son Blackjack. Le moteur de jeu, les deux logiques et l'interface sont séparés. Les logiques sont exécutées pendant les parties, et leurs résultats sont visibles dans l'interface. »

### 0:40–1:35 — Une véritable évaluation FOL

« Le langage contient des termes, des variables, des prédicats, des connecteurs et les quantificateurs universel et existentiel. Une formule est un arbre syntaxique. Un évaluateur générique calcule sa vérité dans un modèle fini et avec une affectation de variables.

Par exemple, pour séparer une main, il faut qu'elle soit active, comporte deux cartes, que le budget soit suffisant et qu'aucune séparation n'ait déjà eu lieu. Il faut également qu'il existe deux cartes distinctes de la main ayant le même rang. Ce dernier point est réellement représenté par deux quantificateurs existentiels.

Les faits primitifs, comme le score, sont calculés en Python. Mais la décision de légalité est obtenue en évaluant la formule. Le bouton et le moteur interrogent la même règle. L'interface ne peut donc pas autoriser seule une action interdite. »

[Montrer brièvement `CanSplit` dans l'onglet FOL.]

### 1:35–3:05 — Démonstration 1 : ignorance puis connaissance

[Choisir **Démo 1 — Connaissances**, mise 10, puis **Nouvelle manche**. Ouvrir l'onglet Connaissances.]

« Le joueur a deux huit et voit un As chez le croupier. Les trois cartes publiques excluent trois cartes physiques : le modèle conserve 49 mondes possibles. Chaque monde propose une identité pour la carte cachée.

Pour le joueur, tous ces mondes sont indiscernables. Dire K_P phi signifie que phi est vraie dans tous les mondes accessibles. Ici, certains donnent un Blackjack et d'autres non. Le joueur ne sait donc pas que le croupier a un Blackjack ; mais cela ne signifie pas qu'il sait que le croupier n'en a pas. Les deux connaissances positives sont fausses.

Je reste. »

[Cliquer **Rester**.]

« Le Roi est révélé. Un seul monde reste compatible et K_P Blackjack devient vrai. Le diagnostic change parce que l'évaluateur modal change de réponse. Avant la révélation, le modèle n'avait reçu ni la carte secrète ni le contenu du paquet restant. Le script est connu du présentateur, mais n'est pas une observation de l'agent P que nous modélisons. »

### 3:05–4:15 — Démonstration 2 : Split, Double et mises

[Choisir **Démo 2 — Split et Double**, mise 10, nouvelle manche ; ouvrir FOL.]

« Les deux huit permettent la séparation. La formule autorise l'action et une seconde mise de 10 est engagée. »

[Cliquer **Séparer**, puis **Doubler**.]

« Les mains deviennent 8 plus 2 et 8 plus 3. Je double la première : sa mise passe à 20, elle reçoit exactement une carte et se termine à 20. La seconde devient active. Une nouvelle séparation est interdite. »

[Cliquer **Rester**.]

« Contre 17, la première main gagne et la seconde perd. Les formules de résultat déterminent ces deux cas. Le crédit est de 40 pour la main gagnante, sur 30 jetons engagés au total : le gain net de la manche est 10. »

### 4:15–5:15 — Démonstration 3 : 21 et Blackjack naturel

[Choisir **Démo 3 — Séparation des As**, mise 10, nouvelle manche, puis **Séparer**.]

« Après séparation des As, chaque main reçoit une seule carte et se termine automatiquement. Les deux mains font 21, mais ce ne sont pas des Blackjacks naturels : le prédicat FromSplit est vrai. Elles gagnent chacune 10, soit un gain net de 20. »

[Choisir **Démo 3 — Naturel**, puis **Nouvelle manche**.]

« Ici, As plus Roi arrive dès la distribution initiale. NaturalBlackjack est vrai et le gain est de 15 pour une mise de 10. Le même total de 21 ne suffit donc pas à déterminer le paiement : l'origine de la main compte. »

### 5:15–6:30 — Validation et limites

« L'audit a notamment corrigé deux défauts : les anciens modèles FOL pouvaient changer avec l'état du jeu, et les connaissances n'étaient pas actualisées après une séparation interrompue par un paquet vide. Les modèles sont maintenant des instantanés et les cartes déjà vues restent prises en compte après annulation.

Les 58 tests passent. Ils comprennent une table indépendante de 42 résultats, 120 manches simulées et une vérification des scores sur toutes les combinaisons de rangs jusqu'à quatre cartes. Les scénarios ont également été exécutés par les boutons de l'interface dans un test automatique.

Il faut préciser les limites : l'évaluateur FOL vérifie la vérité dans un modèle, il ne démontre pas des théorèmes. Le modèle de Kripke représente la carte cachée, pas l'ordre des futures cartes. Il ne calcule aucune probabilité et ne prétend pas savoir si le croupier dépassera 21.

La FOL gouverne la légalité et les résultats ; la logique épistémique gouverne ce que l'application peut affirmer au joueur. Ces responsabilités distinctes rendent les deux logiques observables et testables. »

## Trois démonstrations pratiques : fiches de manipulation

### 1. Ignorance, révélation et distinction entre deux négations

**Scénario :** `Démo 1 — Connaissances`. **Actions :** Nouvelle manche → Rester. **Mise :** 10.

| Moment | Observation ou résultat attendu |
|---|---|
| Distribution | Joueur 8♠, 8♥ ; croupier A♠ et carte cachée ; 49 mondes |
| Avant révélation | K_P(BJ) = faux ; K_P(¬BJ) = faux ; les deux négations de connaissance sont vraies |
| Action Rester | Révélation de K♠ ; un seul monde |
| Après révélation | K_P(BJ) = vrai ; diagnostic « Certain : le croupier a un Blackjack naturel. » |
| Solde | Variation −10 ; 990 si la session commence à 1 000 |

**À montrer :** l'onglet Connaissances, le journal Distribution → STAND → Révélation et le diagnostic sous les boutons.

**Variante pour une question de l'enseignant :** choisir `Démo 1 — Variante As + 6`, puis rester. Les observations initiales et les connaissances sont identiques. Le 6♠ révélé donne 17 souple ; S17 impose de rester. K_P(¬BJ) et K_P(DealerScoreIs17) deviennent vrais. Le joueur a 16 et perd également 10 : des connaissances finales différentes peuvent accompagner le même résultat financier.

**Point de rigueur :** une liste de candidats équiprobables n'est pas utilisée. Les 49 mondes représentent des possibilités, sans pondération. Le scénario est un protocole d'essai ; sa description n'est pas incluse dans les observations de P.

### 2. Autorisations FOL, deux mains et règlement indépendant

**Scénario :** `Démo 2 — Split et Double`. **Actions :** Nouvelle manche → Séparer → Doubler → Rester. **Mise :** 10.

| Étape | État attendu | Solde si départ à 1 000 |
|---|---|---:|
| Distribution | Joueur 8♠, 8♥ ; croupier 9♠ et 8♦ caché | 990 |
| Séparer | Main 1 : 8♠ + 2♠ = 10 ; main 2 : 8♥ + 3♠ = 11 | 980 |
| Doubler main 1 | Tirage K♠, total 20, mise 20 ; main 2 active | 970 |
| Rester main 2 | Croupier 17 ; victoire main 1, défaite main 2 ; crédit 40 | 1 010 |

**À montrer :** avant séparation, `CanSplit` vrai avec témoins de même rang ; après séparation, `NoSplitYet` faux. Après Double, la main 1 n'est plus active et le tour passe à la main 2. Le paiement final est fondé sur `Win(h0,s)` et `Lose(h1,s)`.

**Calcul à défendre :** 10 + 10 + 10 = 30 jetons engagés ; la mise doublée de 20 gagne 1:1, donc reçoit 40, restitution comprise ; la seconde mise reçoit 0. Variation nette : +10.

**Cas de budget :** la condition du budget porte sur le solde disponible après engagement des mises. Avec exactement 20 jetons au départ, séparer une mise de 10 est permis, puis doubler devient interdit. Ce cas est couvert par les tests.

### 3. As séparés, arrêt obligatoire et paiement 3:2

**Scénarios successifs :** `Démo 3 — Séparation des As`, puis `Démo 3 — Naturel`. **Mise :** 10 pour chaque manche.

1. Démarrer le premier scénario : joueur A♠, A♥ ; croupier 9♠ et 8♠ caché.
2. Cliquer **Séparer** : K♠ et Q♠ complètent les As. Les deux mains sont automatiquement terminées. Aucun tirage ou double supplémentaire n'est possible.
3. Observer `FromSplit` vrai, `NaturalBlackjack` absent des faits vrais et deux résultats « Victoire ». Crédit total 40 pour 20 engagés : gain net +20.
4. Choisir le scénario **Naturel** et démarrer une nouvelle manche. Le joueur reçoit A♠, K♠ et gagne automatiquement contre 9♠, 8♠.
5. Observer `NaturalBlackjack` vrai et le résultat « Blackjack ! ». Crédit 25 pour 10 engagés : gain net +15.

**Soldes avec une session neuve :** 1 000 → 1 020 → 1 035. Les valeurs de 21 après Split ne sont pas naturelles, même lorsqu'elles utilisent seulement deux cartes.

### Enchaînement pendant l'oral

Le menu conserve le solde. Si les trois démonstrations sont enchaînées dans l'ordre de l'oral, sans la variante As + 6 : **1 000 → 990 → 1 000 → 1 020 → 1 035**. La dernière démonstration comporte deux manches. Ne pas annoncer 1 010 après la deuxième démonstration dans cet enchaînement : cette valeur correspond à son lancement dans une session neuve.

## Dix questions techniques probables et réponses

### 1. « Où est la logique du premier ordre, puisque vous utilisez des `if` en Python ? »

Les `if` de `evaluate` implémentent la sémantique du langage, comme dans tout interpréteur. Les règles ne sont pas encodées comme une cascade de conditions de légalité : `RULES['CanSplit']` est un arbre contenant conjonctions, négation, prédicats et quantificateurs. L'évaluateur parcourt cet arbre. Les conditions primitives restent interprétées par des fonctions Python, ce qui correspond à la définition d'une structure logique. Montrer `fol_rules.py`, puis `available_actions()` et `act()`.

### 2. « Votre fonction Score sort-elle du domaine ? »

Non, dans le modèle du jeu corrigé. D contient les agents, mains, cartes, l'état, ainsi que 0, 21 et les scores actuels. Score renvoie un de ces scores sur une main valide, et 0 sinon. C'est donc une fonction totale D² → D. Les relations numériques sont fausses sur les objets non numériques. Les gardes `Hand` et `State` assurent le sens des règles. Un modèle personnalisé reste à construire correctement par son auteur.

### 3. « Pourquoi écrire une équivalence plutôt qu'une implication ? Et où exécutez-vous ∀ ? »

Une implication donne une condition suffisante mais ne détermine pas tous les cas interdits. Nous utilisons des définitions nécessaires et suffisantes : CanSplit est vrai exactement lorsque son corps est vrai. La définition est paramétrée par h et s, donc vaut pour leurs instances. Les clôtures universelles, réécrites avec deux implications, sont évaluées dans les tests. Pendant le jeu, nous évaluons l'instance demandée et ses quantificateurs existentiels ; nous ne prétendons pas refaire une preuve universelle à chaque clic.

### 4. « Le programme déduit-il de nouveaux théorèmes ? »

Non. Il effectue une évaluation compositionnelle dans un modèle fini donné, avec développement de prédicats définis de manière acyclique. Ce n'est ni un prouveur de théorèmes ni un système de résolution. L'intérêt est de rendre les règles explicites, exécutables, inspectables et indépendantes de l'interface.

### 5. « Qu'est-ce qu'un monde possible et pourquoi R_P est-elle universelle ? »

Un monde désigne une carte physique candidate à la place de la carte cachée. Toutes les autres observations représentées sont communes aux mondes du modèle courant. Le joueur ne peut donc distinguer aucun de ces candidats, d'où R_P = W × W. D voit sa carte : dans cette abstraction, R_D est l'identité. Ces deux relations sont réflexives, symétriques et transitives. Elles satisfont les conditions d'une interprétation S5.

### 6. « Quelle différence entre ¬K_P φ et K_P ¬φ ? »

La première signifie qu'au moins un monde accessible rend φ faux : le joueur ne sait pas que φ. La seconde exige que tous les mondes accessibles rendent φ faux : le joueur sait que non-φ. Lorsque le croupier montre un As, des cartes candidates donnent un Blackjack et d'autres non. Alors ¬K_P φ est vrai mais K_P ¬φ est faux. L'ignorance bilatérale est la conjonction ¬K_P φ ∧ ¬K_P ¬φ.

### 7. « Comment prouvez-vous que les connaissances n'utilisent pas la carte secrète ? »

Le moteur construit `PublicObservation`. Avant révélation, `revealed_hidden` vaut `None`, et le modèle ne reçoit ni le paquet ni le moteur. Les tests construisent deux parties aux mêmes cartes publiques mais aux secrets différents ; observations, mondes, valuations et explications doivent être identiques. Cette propriété est aussi vérifiée après un tirage public identique. Le présentateur, qui connaît les scénarios, n'est pas l'agent P modélisé.

### 8. « À quoi sert réellement la logique épistémique ? Modifie-t-elle les décisions ? »

Elle calcule ce que l'application peut affirmer au joueur : diagnostic certain ou indéterminé, modalités, explications et évolution des mondes. `blackjack_status()` dépend des évaluations de K_P, et l'interface affiche son résultat. Un test remplace le résultat modal et constate le changement de diagnostic. Elle ne choisit pas une stratégie et ne modifie pas la légalité ou les paiements : ceux-ci sont du ressort de la FOL et des transitions du jeu.

### 9. « Comment traitez-vous Split, Double et le Blackjack du croupier sans vérification anticipée ? »

Split exige un même rang et une mise supplémentaire disponible, une seule fois. Les mains sont indépendantes. Double engage une mise égale à celle de la main, distribue exactement une carte et termine cette main ; il est permis après Split hors As. Les As séparés reçoivent une seule carte puis s'arrêtent. Leurs 21 ne sont pas naturels. En no-peek, un naturel du croupier fait perdre toutes les mises engagées, y compris les suppléments, sauf égalité avec un naturel du joueur. Les crédits 2×, 2,5× et 1× incluent la restitution de la mise.

### 10. « Que garantissent vos tests et que ne garantissent-ils pas ? »

Ils contrôlent les constructeurs logiques, les quantificateurs, les relations de Kripke, les connaissances avant et après révélation, les finances et les cas limites. Les 42 résultats attendus sont indépendants des formules, et les scores sont comparés à une énumération des valeurs des As. Une simulation de 120 manches et un test des boutons complètent cela. Ce n'est pas une preuve de tous les comportements possibles ni une validation visuelle manuelle. Le modèle ne permet pas de prédire les futurs dépassements, car il ne représente pas l'ordre du paquet.
