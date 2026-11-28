# Vérifications effectuées

Date : 16 novembre 2026. Environnement : Windows, Python 3.12.14 fourni par Codex.

| Vérification exécutée | Résultat |
|---|---|
| `python -m unittest discover -s tests -v` | 58 tests réussis, dont 120 manches simulées, 42 résultats comparés à une table indépendante et 2 379 combinaisons de rangs vérifiées |
| `python demo.py` | Réussite, 49 puis 1 monde, connaissance du Blackjack après révélation, solde final 90 |
| `python -m compileall -q .` | Compilation des modules sans erreur |
| `python gui_smoke.py` | Fenêtre Tk masquée ; widgets, diagnostic modal, menu de scénarios et cinq scénarios des trois démonstrations vérifiés via les boutons |

Les sorties complètes sont conservées dans le dossier `validation/`.

Lors de l'audit, les tests de régression ont d'abord reproduit cinq échecs et une erreur sur l'ancienne version : modèle FOL non figé, absence des nombres dans le domaine, comparaison numérique non totale, connaissances périmées après Split interrompu et deux défauts de validation des entrées. Après correction, l'ensemble des tests passe. Le détail et les références sont consignés dans `AUDIT_LOGIQUE.md`.

## Particularité de l'environnement de réalisation

L'alias Windows `python` était inaccessible. Les commandes ont donc été exécutées avec le chemin absolu du Python 3.12.14 fourni par Codex.

La première création de fenêtre a échoué avec `Can't find a usable init.tcl` dans le répertoire protégé du runtime. Pour vérifier les widgets, les bibliothèques Tcl/Tk déjà présentes ont été copiées dans le dossier de travail temporaire et les variables `TCL_LIBRARY` et `TK_LIBRARY` ont été définies pour ce processus de test uniquement. Le test graphique a ensuite réussi. Aucune dépendance spécifique à cet environnement ni chemin absolu n'est introduit dans le projet livré.

## Portée des vérifications

L'importation, la compilation, le moteur, les deux systèmes logiques et le fonctionnement programmatique des widgets ont été vérifiés. Il n'y a pas eu d'inspection visuelle manuelle de la fenêtre ni de partie jouée à la souris. L'exécution sous Linux n'a pas été effectuée ; le code utilise uniquement les bibliothèques standard portables Python/Tkinter.
