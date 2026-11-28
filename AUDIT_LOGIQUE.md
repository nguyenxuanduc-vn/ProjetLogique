# Évaluation critique du projet

Audit du 16 novembre 2026, réalisé par lecture de l'ensemble des modules et documents, ajout de tests de régression, exécution avant et après correction et vérification programmatique de l'interface.

## Avis d'ensemble

Le projet constitue une implémentation pédagogique défendable des deux logiques. La FOL n'est pas un habillage de conditions de légalité : des arbres de formules, des variables et des quantificateurs sont réellement interprétés. Le modèle épistémique est un modèle fini de Kripke cohérent pour l'identité de la carte cachée. Il faut cependant annoncer clairement sa portée réduite et la différence entre vérifier une formule dans un modèle et prouver un théorème.

La FOL détermine les permissions et les résultats. La logique épistémique détermine les affirmations et explications accessibles au joueur ; elle n'intervient pas dans les paiements ou la stratégie du croupier. C'est une influence réelle sur le comportement pédagogique de l'application. Si un enseignant exigeait une stratégie de jeu fondée sur K_P, cette exigence supplémentaire ne serait pas satisfaite et ne doit pas être revendiquée.

## Vérification des cinq critères

| Critère | Constat vérifiable |
|---|---|
| FOL quantifiée | `Formula`, `Var`, `Func`, `ForAll`, `Exists` et `evaluate` dans `fol_logic.py`. `CanSplit` contient réellement `∃c∃d`, les conditions de tour et de budget contiennent `∃p`. Les clôtures universelles sont évaluées dans les tests. |
| Kripke | `worlds`, `accessible`, `valuation` et l'évaluation récursive de `Knowledge`. R_P universelle sur une classe d'observations ; R_D identité. Les tests contrôlent relations d'équivalence, factivité et introspections. |
| Influence effective | `act()` refuse une action si la formule est fausse ; `_settle()` interroge `Win/Push/Lose`. Le diagnostic `blackjack_status()` et l'interface dépendent des modalités évaluées. Des tests de substitution contrôlée montrent que modifier le résultat logique change le comportement. |
| Blackjack | S17, no-peek, pertes des mises supplémentaires contre naturel du croupier, paiements exacts, Split par rang, Double après Split hors As, arrêt des As séparés et distinction du naturel. Les scénarios et 42 cas de règlement indépendants confirment ces règles. |
| Cohérence | Documentation du domaine corrigée ; modèle figé ; connaissances actualisées sur annulation ; exemples de soutenance exécutables par menu ; journaux des vérifications conservés. |

## Défauts reproduits et corrections

### 1. Structure FOL annoncée comme un instantané, mais liée à l'état mutable

**Impact : significatif pour la rigueur du modèle.** Les fonctions Python de l'interprétation capturaient `game` et les mains mutables. Après Hit, une formule évaluée dans un ancien modèle pouvait changer de vérité alors que le modèle était supposé représenter un état fixe.

**Correction :** copie des mains et capture des valeurs scalaires à la construction. `test_fol_model_is_a_snapshot` échouait avant correction et passe ensuite.

### 2. Domaine numérique insuffisamment formalisé

**Impact : significatif pour la soutenance.** Le domaine quantifié initial ne contenait ni les scores ni 21 ; le document invoquait un domaine de valeurs extérieur sans spécifier complètement une logique à plusieurs sortes. Les comparaisons pouvaient aussi lever une exception sur un objet non numérique.

**Correction :** domaine fini unique enrichi avec 0, 21 et l'image de Score. Ainsi Score est une fonction D² → D. Les relations numériques sont totales, fausses sur les objets non numériques. Les gardes conservent leur rôle. Tests `test_score_function_is_closed_on_domain` et `test_numeric_relation_is_total_on_mixed_domain`.

### 3. Connaissances périmées lors d'un Split interrompu

**Impact : défaut fonctionnel.** Si une carte était distribuée à la première main séparée puis que le paquet s'épuisait, les mises étaient correctement rendues, mais le modèle gardait 49 mondes et pouvait encore considérer la carte nouvellement visible comme cachée.

**Correction :** actualisation dans `_void()` dès qu'une distribution initiale complète existe. La carte visible est désormais exclue, il reste 48 mondes dans la régression et l'observation du modèle correspond à celle du moteur. Test `test_partial_split_exhaustion_updates_knowledge`.

### 4. Frontières d'entrée trop permissives

**Impact : robustesse des modèles.** `Deck` acceptait une chaîne à la place d'une carte et les observations épistémiques pouvaient ignorer silencieusement un objet public invalide. Des annotations de type ne constituent pas une validation à l'exécution.

**Correction :** rejet explicite par `ValueError`. Deux tests reproduisaient cette absence de rejet. Le constructeur `Card` valide déjà rang et couleur ; les doublons et les ensembles de mondes vides étaient déjà rejetés.

### 5. Conjonction épistémique et intégration peu démonstratives

**Impact : expressivité et pédagogie.** Les deux termes de l'ignorance étaient évalués séparément, mais leur conjonction n'était pas un objet du langage modal. Les modalités influençaient déjà le panneau, sans diagnostic bref dans la zone de jeu.

**Correction :** ajout de `Conjunction` et `Disjunction`, évaluation de `¬K_P(BJ) ∧ ¬K_P(¬BJ)`, diagnostic explicite sous les boutons et tests avant/après révélation. Aucun changement artificiel de règle de Blackjack n'est introduit.

### 6. Tests de cohérence trop proches de l'implémentation

**Impact : confiance limitée dans les seuls tests initiaux.** Comparer un prédicat défini à son propre corps confirme le mécanisme de définition mais ne valide pas le contenu métier. De même, recalculer un solde à partir d'un résultat produit par le moteur peut laisser passer un mauvais classement de la main.

**Correction :** table indépendante de 42 résultats avec totaux et statuts naturels explicitement attendus ; contrôle des crédits ; énumération indépendante de toutes les valeurs des As pour 2 379 combinaisons de rangs. Les tests d'intégration existants restent utiles et sont conservés.

## Couverture ajoutée

Les 22 nouveaux tests portent sur les six régressions, la portée des quantificateurs, l'influence effective des formules, les connecteurs modaux, les propriétés S5, la restriction des mondes après révélation, la non-interférence après un même tirage, le Blackjack initial distinct d'un 21 obtenu par tirage, Double avec égalité ou dépassement, solde exactement suffisant, reprise d'une nouvelle manche, première main séparée perdante et deuxième encore active, ainsi que les scénarios de présentation.

Résultat final : **58 tests réussis**. La vérification Tk invoque les boutons des cinq scénarios constituant les trois démonstrations. Les sorties se trouvent dans `validation/`. Il ne s'agit pas d'une inspection visuelle manuelle ni d'une preuve exhaustive de tous les états possibles.

## Limites à annoncer à l'oral

- L'évaluateur est un vérificateur de vérité sur modèle fini, pas un solveur ou un prouveur automatique. Le langage est un arbre Python, sans parseur textuel. Les modèles personnalisés doivent respecter leur signature et la fermeture du domaine ; les définitions fournies sont acycliques.
- Les primitives de score, de budget et de cardinalité sont calculées en Python. Les formules composent ces interprétations pour décider les autorisations et les résultats.
- Le modèle de Kripke n'inclut pas les ordres futurs du paquet : pas de proposition `DealerWillBust`, pas de probabilités. D distingue les cartes cachées, pas tous les états physiques possibles du jeu réel.
- Les mondes sont reconstruits depuis les observations cumulées. L'historique ne donne pas d'information supplémentaire sur la carte secrète en no-peek ; le croupier joue après révélation.
- Le script des démonstrations est connu du présentateur, mais n'appartient pas aux observations de P. Les scénarios ne doivent pas être présentés comme une modélisation de la mémoire du présentateur.
- Les modes d'épuisement testés annulent la manche selon une convention documentée. Ce n'est pas une règle universelle des casinos.
- Les tests ont été exécutés sous Windows avec Python 3.12.14. Linux et l'ergonomie à la souris ne sont pas validés expérimentalement ici.
