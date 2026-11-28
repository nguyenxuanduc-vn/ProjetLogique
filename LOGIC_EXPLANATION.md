# Formalisation et exécution des deux logiques

## 1. Rôle de la logique du premier ordre

Les règles du Blackjack portent sur des objets identifiables (agents, mains, cartes et état) et leurs relations. Elles combinent des contraintes de possession, d'activité et de valeur numérique. La logique du premier ordre permet de donner à ces règles une syntaxe explicite et une sémantique vérifiable, séparées des transitions du programme.

Le projet ne prétend pas que toute condition Python est une formule FOL. Il distingue les faits primitifs extraits de l'état, les arbres syntaxiques représentant les règles, et l'évaluateur générique qui calcule leur vérité. Ce dernier traite réellement les variables, affectations, fonctions, connecteurs et quantificateurs.

## 2. Domaine fini et interprétation

À chaque interrogation, `build_model(game)` construit une structure pour l'état courant. Le domaine contient les deux agents `P` et `D`, l'identifiant d'état `s`, les mains `h0` et éventuellement `h1`, la main `dealer`, les 52 cartes physiques, ainsi que les nombres 0, 21 et tous les scores actuels des mains. Une carte est un couple immuable (rang, couleur). Deux huit de couleurs différentes sont donc des objets distincts. Les mains sont copiées et les valeurs de phase, de solde et d'activité sont capturées : modifier ensuite la partie ne modifie pas un modèle déjà construit.

Il s'agit d'une logique non typée à gardes : les quantificateurs parcourent tout le domaine. `Hand`, `State` et `Player` restreignent les objets pertinents. Un instantané ne contient qu'un état ; les suites de transitions sont gérées par le moteur, sans prétendre définir une logique temporelle.

Le domaine contient toute l'image de `Score` et les constantes numériques des règles. Il est donc fermé pour cette fonction : `Score : D² → D`. La fonction renvoie 0 pour un couple mal typé ; les règles utiles sont protégées par `Hand(h) ∧ State(s)`. Les relations `<`, `>`, `≤`, `≥` comparent les nombres et sont fausses dès qu'un argument n'est pas numérique. L'égalité compare tous les objets. Il s'agit d'une structure finie à relations numériques interprétées, sans domaine arithmétique implicite extérieur. Les quantificateurs parcourent aussi les objets numériques ; les gardes évitent de les confondre avec des mains ou des agents. Un modèle fourni manuellement à l'évaluateur doit, lui aussi, interpréter ses constantes et fonctions dans son domaine.

| Symbole | Interprétation primitive |
|---|---|
| `Player(p)` | p est P ou D |
| `Hand(h)`, `State(s)` | identifiants appartenant à leur catégorie |
| `HandOf(h,p,s)` | h appartient à p dans l'instantané |
| `Turn(p,s)` | phase des décisions du joueur et p = P |
| `Active(h,s)` | main sélectionnée, non terminée, en phase joueur |
| `HasCard(h,c,s)` | carte physique présente dans la main |
| `SameRank(c,d)` | deux cartes valides de même rang |
| `TwoCards(h,s)` | cardinal de la main égal à deux |
| `EnoughChips(p,h,s)` | p = P et solde disponible au moins égal à la mise de h |
| `FromSplit(h,s)` | main issue d'une séparation |
| `NoSplitYet(s)` | aucune séparation réalisée dans la manche |
| `Settling(s)` | règlement en cours ou résultat final disponible |
| `Score(h,s)` | meilleur total : As réduits de 11 à 1 si nécessaire |

`TwoCards`, le score et le budget sont des interprétations primitives calculées en Python. Ils ne sont pas présentés comme des théorèmes déduits. Les prédicats `Bust`, `NaturalBlackjack`, `CanHit`, `CanStand`, `CanDouble`, `CanSplit`, `Win`, `Push`, `Lose` sont au contraire des définitions par des formules évaluées récursivement.

## 3. Formules des autorisations

Toutes les équivalences suivantes ont leur clôture universelle sur les variables libres h et s. Les abréviations correspondent exactement aux arbres de `fol_rules.py`.

```text
T(h,s) := Hand(h) ∧ State(s)

Live(h,s) := T(h,s) ∧ Active(h,s)
  ∧ ∃p (Player(p) ∧ HandOf(h,p,s) ∧ Turn(p,s))
  ∧ Score(h,s) < 21

Funded(h,s) := ∃p (HandOf(h,p,s) ∧ EnoughChips(p,h,s))

Pair(h,s) := ∃c ∃d (HasCard(h,c,s) ∧ HasCard(h,d,s)
  ∧ ¬(c=d) ∧ SameRank(c,d))

Bust(h,s) ↔ T(h,s) ∧ Score(h,s) > 21
NaturalBlackjack(h,s) ↔ T(h,s) ∧ TwoCards(h,s)
  ∧ ¬FromSplit(h,s) ∧ Score(h,s) = 21

CanHit(h,s) ↔ Live(h,s)
CanStand(h,s) ↔ Live(h,s)
CanDouble(h,s) ↔ Live(h,s) ∧ TwoCards(h,s) ∧ Funded(h,s)
CanSplit(h,s) ↔ Live(h,s) ∧ TwoCards(h,s) ∧ Funded(h,s)
  ∧ NoSplitYet(s) ∧ Pair(h,s)
```

Le choix d'équivalences exprime des conditions nécessaires **et** suffisantes : une simple implication ne suffirait pas à interdire les actions hors des conditions indiquées. Chaque équivalence peut se réécrire comme la conjonction des deux implications. Le test `test_universal_definition_consistency` évalue cette clôture universelle sur le domaine fini. Ce test contrôle l'évaluation des définitions, mais ne prouve pas à lui seul que les règles décrivent correctement le Blackjack ; des scénarios et une table indépendante de 42 résultats assurent cette seconde vérification. Pendant une action, le moteur évalue l'instance pertinente et ses quantificateurs existentiels ; il ne réévalue pas inutilement toutes les instances universelles.

Stand est interdit à 21 parce que le moteur termine automatiquement une telle main. Les mains issues d'une séparation des As sont également terminées automatiquement : `Active` devient faux. La contrainte « deux premières cartes » de Double est représentée par `TwoCards`, car les transitions n'enlèvent jamais une carte d'une main après sa création. Après Split, la nouvelle main à deux cartes peut doubler, sauf les As déjà terminés.

## 4. Formules des résultats

Soient `d = dealer`, `N(h) = NaturalBlackjack(h,s)`, `B(h) = Bust(h,s)`, `S(h) = Score(h,s)` et :

```text
E(h,s) := T(h,s) ∧ Settling(s) ∧ HandOf(h,P,s)

Win(h,s) ↔ E(h,s) ∧ ¬B(h) ∧
  ((N(h) ∧ ¬N(d)) ∨
   (¬N(h) ∧ ¬N(d) ∧ (B(d) ∨ S(h)>S(d))))

Push(h,s) ↔ E(h,s) ∧ ¬B(h) ∧
  ((N(h) ∧ N(d)) ∨
   (¬N(h) ∧ ¬N(d) ∧ ¬B(d) ∧ S(h)=S(d)))

Lose(h,s) ↔ E(h,s) ∧ ¬Win(h,s) ∧ ¬Push(h,s)
```

Ces formules expriment notamment la priorité du Blackjack naturel sur un 21 ordinaire. `Lose` dépend de `Win` et `Push`, qui dépendent uniquement de `Bust`, du naturel et des faits : il n'existe pas de cycle de définition. Le moteur interroge ces résultats avant de créditer les jetons. Le calcul du montant payé est une opération arithmétique du moteur, distincte de la décision logique du résultat.

## 5. Évaluateur et effet sur l'exécution

`fol_logic.py` définit `Var`, `Const`, `Func`, `Formula` et `Model`. `Atom`, `Not`, `And`, `Or`, `Implies`, `ForAll`, `Exists`, `Eq` et `Compare` construisent les arbres de syntaxe. `evaluate(formula, model, assignment)` procède par récurrence structurelle :

1. Un terme variable consulte l'affectation ; une constante désigne sa valeur ; une fonction applique son interprétation à ses arguments évalués.
2. Un prédicat primitif consulte son interprétation. Un prédicat défini substitue ses arguments dans une nouvelle affectation puis évalue son corps.
3. Les connecteurs suivent les tables de vérité classiques ; l'implication est vraie si l'antécédent est faux ou le conséquent vrai.
4. `∀x φ` parcourt tous les objets du domaine et exige toutes les évaluations vraies ; `∃x φ` en exige au moins une. Les affectations sont copiées, préservant la portée des variables.

Le modèle ne sature pas une base de règles et n'effectue pas une preuve symbolique. Il réalise une vérification de vérité dans une structure finie. Les définitions fournies sont acycliques ; l'évaluateur n'est pas conçu pour accepter des définitions récursives arbitraires.

`available_actions()` interroge les quatre prédicats d'autorisation. `act()` réinterroge ces mêmes prédicats avant de modifier le jeu : contourner l'interface ne contourne donc pas les règles. L'interface ne possède pas son propre algorithme d'autorisation. `explain()` utilise `render()` sur les arbres effectivement exécutés et évalue leurs conditions, permettant de relier le texte affiché à la décision.

Les transitions (ajouter une carte, changer de main, révéler, faire jouer le croupier S17) restent des opérations impératives. La logique formelle détermine les permissions et les résultats ; elle ne remplace pas toute l'informatique du jeu.

## 6. Agents, observations et frontière du secret

P voit ses cartes, la première carte du croupier, les tirages publics ultérieurs et les actions publiques. D connaît en outre sa carte cachée. Aucun agent du modèle réduit ne connaît l'ordre futur du paquet.

`BlackjackEngine.public_observation()` construit un objet immuable `PublicObservation`. Avant révélation, `revealed_hidden` vaut `None` : ni la valeur secrète ni la liste des cartes restantes du paquet ne sont transmises à `KripkeModel`. La carte cachée n'est lue pour cette observation que lorsque `revealed` est vrai. L'interface ne calcule pas le total du croupier avant cette révélation.

Le test `test_no_secret_leak` construit deux parties aux mêmes observations mais aux cartes secrètes différentes. Il exige l'égalité des observations, des mondes, de leurs valuations et des explications. Cette propriété de non-interférence est plus forte qu'une simple vérification d'un libellé masqué.

## 7. Structure de Kripke réduite

Pour une observation publique o, on construit Mₒ = (Wₒ, R, V). Avant révélation :

```text
Wₒ = { c ∈ Cartes52 : c n'apparaît pas dans les cartes publiquement observées }
```

Un monde w_c signifie « la carte cachée du croupier est la carte physique c ». Il représente une classe de distributions futures possibles ; aucun ordre futur ne fait partie du monde. Avec les trois cartes initialement visibles, il reste 49 mondes. La multiplicité des rangs vient des cartes physiques : voir deux huit retire exactement ces deux huit, pas les quatre.

Toutes les observations publiques sont identiques au sein d'un même Mₒ :

```text
w R_P v pour tous w,v ∈ Wₒ
w R_D v si et seulement si w = v
```

P ne peut distinguer les candidats ; D distingue sa propre carte dans cette abstraction. Les deux relations sont des équivalences (réflexives, symétriques et transitives), donnant une interprétation S5 de la connaissance dans ce modèle. Aucun monde réel secret n'est fourni à l'API de connaissances du joueur. Pour évaluer les connaissances de D, on peut examiner chaque monde hypothétique ; le programme n'annonce pas quel monde est réel avant la révélation.

La valuation est une table de vérités par monde :

- `DealerHasBlackjack` : la première carte visible et c forment 21. Il s'agit toujours des **deux cartes initiales**, même après des tirages ultérieurs.
- `DealerHiddenCardIsTenValue` : c vaut 10.
- `DealerScoreIs17` : le total de toutes les cartes visibles du croupier et de c vaut actuellement 17.

`DealerWillBust` n'est pas défini : le modèle n'inclut pas les futurs tirages nécessaires pour lui donner une vérité déterminée.

## 8. Sémantique modale et ignorance

Pour l'agent a :

```text
M,w ⊨ K_a φ  ⇔  pour tout v tel que w R_a v, M,v ⊨ φ.
```

`Proposition`, `Neg`, `Conjunction`, `Disjunction` et `Knowledge` sont des constructions syntaxiques ; `KripkeModel.evaluate()` les interprète récursivement. Les modalités peuvent être imbriquées. Les formules affichées, constituées de K_P, de négations et de leur conjonction, sont constantes sur W puisque R_P est universelle ; leur évaluation peut choisir n'importe quel représentant, sans connaître le monde réel. `blackjack_status()` utilise ces évaluations pour choisir entre « certain : Blackjack », « certain : pas de Blackjack » et « indéterminé ». Ce diagnostic est affiché sous les boutons du jeu et dans le panneau épistémique ; il n'est pas déterminé par une lecture de la carte secrète.

Pour φ = `DealerHasBlackjack` :

| Formule | Sens |
|---|---|
| K_P φ | Tous les mondes donnent un Blackjack |
| ¬K_P φ | Au moins un monde ne donne pas de Blackjack |
| K_P ¬φ | Aucun monde ne donne de Blackjack |
| ¬K_P ¬φ | Au moins un monde donne un Blackjack |

Ainsi ¬K_P φ n'équivaut pas à K_P ¬φ. Face à un As visible, certains candidats sont de valeur 10, d'autres non : les deux connaissances positives sont fausses. La conjonction des deux négations de connaissance décrit l'ignorance, sans lui attribuer de probabilité.

## 9. Actualisation

À chaque nouvelle observation, le modèle est reconstruit depuis l'ensemble des cartes publiques. Un tirage visible c retire le monde w_c, car la même carte physique ne peut être à la fois tirée et cachée. La révélation publique de r restreint les mondes à {w_r}. Les assertions incohérentes (objet qui n'est pas une carte, doublon public ou carte révélée déjà observée ailleurs) sont rejetées. Si le paquet s'épuise après une distribution partielle lors d'un Split, l'annulation rembourse les mises mais conserve l'observation des cartes déjà distribuées : les connaissances sont donc actualisées aussi sur ce chemin d'erreur. Une distribution initiale incomplète ne crée pas de modèle de carte cachée.

Cette reconstruction implémente le filtrage par observations cumulées pour cette abstraction. Les actions sont conservées dans l'observation et le journal, mais n'ajoutent pas de contraintes sur la carte cachée avant révélation : dans la variante no-peek, aucun contrôle secret du Blackjack n'a été effectué et les décisions du joueur ne constituent pas une observation de cette carte. Le croupier joue seulement après révélation, donc les mondes sont déjà réduits à un singleton à ce stade.

## 10. Exemple reproductible et valeurs exactes

`python demo.py` utilise une liste déterministe dans l'ordre de distribution : 8♠, A♥, 8♦, K♣. Le paquet de test est court mais n'est pas communiqué au modèle épistémique : pour le joueur, l'univers initial reste le paquet standard.

1. Solde initial 100, mise 10, solde disponible 90. Main active : deux huit, total 16. `Live`, `TwoCards`, `Funded`, `NoSplitYet` et `Pair` sont vrais ; `CanSplit` est vrai. Les autres actions sont également autorisées.
2. Les cartes publiques sont 8♠, 8♦ et A♥. W contient 49 cartes, dont 16 cartes valant 10. `K_P(BJ)` est faux et `K_P(¬BJ)` est faux ; leurs négations sont vraies.
3. Le joueur choisit Stand. Les décisions se terminent et K♣ est révélé. W contient seulement K♣ ; `K_P(BJ)` est vrai, `K_P(¬BJ)` est faux.
4. Le croupier a 21 naturel ; le joueur a 16. `Win` et `Push` sont faux, `Lose` est vrai. Solde final 90.

Dans le scénario parallèle testé avec un 6 caché, la révélation donne As + 6 = 17 souple. S17 impose de rester. `K_P(¬BJ)` et `K_P(DealerScoreIs17)` deviennent vrais. Les deux variantes aux mêmes cartes publiques avaient exactement les mêmes connaissances avant révélation.

## 11. Limites et défense du modèle

Ce modèle est une abstraction explicitement limitée à la carte cachée et aux propositions qui en dépendent avec les observations publiques. Il ne permet ni de prédire le dépassement futur ni d'évaluer des connaissances sur l'ordre du paquet. La connaissance de D est celle de son identité de carte cachée dans cette abstraction ; ce n'est pas une modélisation exhaustive d'un agent cognitif.

Les responsabilités sont séparées : `game` conserve l'état et effectue les transitions, `logic/fol_*` décide les permissions et résultats, `logic/epistemic_logic.py` calcule les vérités modales, `ui` présente ces décisions et observations. Les tests peuvent donc exercer les deux logiques sans intervention graphique. Les onglets rendent visibles les calculs logiques pendant une partie, tandis que les tests déterministes permettent de les reproduire lors de la soutenance.

L'influence des logiques est différente et doit être présentée honnêtement : la FOL gouverne les actions et le règlement ; la logique épistémique gouverne les affirmations du diagnostic et les explications. La connaissance ne modifie ni les règles de mise ni la stratégie S17. Ce choix constitue une utilisation opérationnelle pédagogique des modalités, pas un agent stratégique fondé sur les connaissances.

Les scénarios déterministes sélectionnables dans l'interface sont des outils de présentation. Le présentateur peut connaître leur script ; cette connaissance extérieure n'est pas attribuée à P. Le modèle décrit les observations des cartes et actions dans la partie, pas la mémoire d'une exécution précédente du scénario. Chaque paquet de démonstration est complété à 52 cartes physiques distinctes.
