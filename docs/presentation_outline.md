# Plan de présentation — 10 minutes / 10 diapositives

## Fil conducteur

Présenter une chaîne QA complète, de l'exigence à la matrice de traçabilité, et distinguer les résultats réellement obtenus des essais bloqués par l'environnement. Prévoir **10 minutes**, environ une minute par diapositive.

| # | Diapositive | Temps | Contenu visuel | Notes orales |
| ---: | --- | ---: | --- | --- |
| 1 | Titre et problématique | 0:45 | Titre, FSS, ISTQB, SauceDemo; question : comment générer des tests fiables sans faire confiance aveuglément au LLM ? | « Le projet transforme une demande métier en tests traçables. L'IA accélère la rédaction, mais le schéma, la revue et les résultats pytest restent vérifiables. » |
| 2 | Application et périmètre | 0:55 | Capture de la page de login; comptes démo; parcours e-commerce | « SauceDemo fournit une cible connue. La page publique et les routes protégées ont été consultées; je distinguerai ces observations des parcours authentifiés qui nécessitent un navigateur. » |
| 3 | User Stories et modèle d'états | 1:00 | US1 à US5 et diagramme Déconnecté → Connecté → panier → checkout → terminé | « Chaque exigence est structurée Given/When/Then avec contraintes et règles métier. Le diagramme sert à concevoir les transitions, notamment le logout et l'annulation. » |
| 4 | Conception ISTQB des cas | 1:00 | Carte des cinq techniques et cas limites 0/1/6 | « Les 52 cas validés couvrent les 20 critères. On combine partitions, bornes, tables de décision, transitions et devinettes d'erreur; 34 cas positifs et 18 négatifs. » |
| 5 | Génération LLM et prompts | 1:05 | Diagramme des modules; extrait du prompt strict JSON; mock vs fournisseurs | « Le prompt fixe rôle ISTQB, contexte, JSON strict, deux exemples et une couverture diversifiée. La correction est bornée à trois appels. Aujourd'hui le jeu livré vient du mode mock hors-ligne, pas d'un appel LLM distant. » |
| 6 | Validation et revue | 1:00 | Schéma JSON, matrice de couverture, checklist | « Le validateur vérifie unicité, doublons, chaque critère, le mix de types et les techniques. Résultat : 52 validés, 0 rejeté, 0 corrigé. La revue statique est faite; l'oracle navigateur reste à confirmer. » |
| 7 | POM et automatisation Selenium | 1:05 | Page Objects Login, Inventory, Cart, Checkout, Menu; extrait d'un marqueur `@pytest.mark.tc` | « Les pages séparent locateurs et actions métier. Les attentes sont explicites, les données utiles viennent du JSON validé et une capture est prévue à l'échec. » |
| 8 | Quatre suites et résultats réels | 1:10 | Tableau functional, cross-browser, responsive, performance/robustness; 51/0/73 | « Le run complet a collecté 124 tests : 51 unitaires passés, 0 échec, 73 UI skippés car aucun navigateur n'est installé. Les skips ne sont jamais comptés comme des réussites d'application. » |
| 9 | Analyse, anomalies et limites | 1:00 | `analysis.json`, `traceability_matrix.csv`, classification | « L'analyse classe les échecs si présents. Aucune anomalie applicative n'est détectée dans ce run, car aucun scénario UI n'a démarré. Le contrôle `problem_user` est prévu, mais non observé. » |
| 10 | Conclusion et démo conseillée | 1:00 | Conclusion, étapes pour reproduire, QR/lien dépôt si disponible | « Le pipeline est opérationnel; la suite est d'installer un navigateur, de lancer les quatre suites, d'inspecter les comptes spéciaux et de mettre à jour la checklist. » |

## Démonstration live conseillée (2–3 minutes, en remplacement de contenu si le temps est limité)

1. Exécuter `python main.py generate` puis `python main.py validate` pour montrer le JSON brut, le CSV validé et la matrice de couverture.
2. Lancer `python main.py run --suite functional --browser chrome` dans un environnement où Chrome est disponible; montrer une connexion `standard_user`, l'ajout d'un produit et le checkout.
3. Montrer `reports/test-report.html`, `reports/test-results.json` et une ligne de `reports/traceability_matrix.csv`.
4. Si aucun navigateur n'est disponible le jour de la présentation, ne pas simuler une réussite : afficher le motif `skip`, puis présenter la vérification réelle des routes protégées et les 51 tests unitaires passés.

## Commandes de secours

```bash
python main.py all
python main.py run --suite cross_browser
python main.py run --suite responsive
python main.py run --suite performance_robustness
python main.py analyze
```
