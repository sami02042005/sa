# Rapport de projet

## Automatisation intelligente des tests logiciels d'une application avec IA générative

**Faculté des Sciences de Sfax — ISTQB — 1ère année ingénieur**  
**Application étudiée :** SauceDemo / Swag Labs  
**Date des observations et de l'exécution :** 1 décembre 2026  
**Référentiels d'exécution :** `reports/test-results.json`, `reports/test-report.html`, `reports/analysis.json`

---

## Résumé exécutif

Ce projet met en place une chaîne QA reproductible : exigences en User Stories, génération de cas contrôlée par prompts ISTQB, validation JSON Schema et de couverture, automatisation Selenium en Page Object Model, puis analyse et traçabilité des résultats.

Le lot livré contient **52 cas de test validés statiquement** (11 pour US1, 11 pour US2, 10 pour chacune des US3–US5), exportés en JSON et CSV. Tous les 20 critères d'acceptation ont au moins un cas associé. Les quatre suites Selenium comportent **73 scénarios UI collectés** après expansion des paramètres cross-browser et responsive, liés à **52 IDs distincts**. Le run complet a réellement collecté et exécuté pytest : **51 tests unitaires réussis, 0 échec, 73 tests UI skippés**.

Les skips ne sont pas des succès applicatifs. Aucun navigateur Chrome, Firefox ou Edge n'est installé dans le sandbox et l'accès terminal direct au site est filtré. La page publique et les routes protégées ont toutefois été consultées en lecture : le nom Swag Labs, les comptes de démonstration et les réponses des trois routes protégées ont été observés. Les parcours authentifiés restent à confirmer sur un navigateur installé; aucun résultat Selenium fictif n'est présenté.

## 1. Contexte et objectifs

Les tests manuels sont répétitifs et la couverture métier devient difficile à tracer lorsque les exigences et scripts sont gérés séparément. L'objectif est d'évaluer une démarche d'automatisation assistée par IA générative, tout en gardant une validation déterministe et une revue humaine :

- structurer les exigences selon une approche ISTQB;
- générer des cas variés et traçables par User Story;
- vérifier leur forme, leurs critères couverts et la diversité des techniques;
- automatiser les parcours web avec Selenium, pytest et Page Object Model;
- produire des rapports interprétables et une matrice US → critère → TC → script → résultat;
- distinguer les faits vérifiés des attentes qui restent à confirmer.

## 2. Application et observations réelles

SauceDemo est une application web de démonstration de commerce en ligne accessible à <https://www.saucedemo.com/>. La page d'accueil consultée indique les utilisateurs `standard_user`, `locked_out_user`, `problem_user`, `performance_glitch_user`, `error_user` et `visual_user`, ainsi que le mot de passe de démonstration commun `secret_sauce`.

Les routes consultées sans session ont retourné vers l'écran de connexion les messages suivants :

- `/inventory.html` : `Epic sadface: You can only access '/inventory.html' when you are logged in.`
- `/cart.html` : `Epic sadface: You can only access '/cart.html' when you are logged in.`
- `/checkout-step-one.html` : `Epic sadface: You can only access '/checkout-step-one.html' when you are logged in.`

Ces observations sont consignées dans `docs/observations_site.md` et `requirements/user_stories.json`. Les erreurs de formulaire, les produits connectés, le panier, le checkout et les comptes à comportement spécial n'ont pas pu être soumis interactivement dans cet environnement; les assertions correspondantes sont des oracles à confirmer par la suite Selenium.

## 3. Exigences — User Stories

Les User Stories suivantes et leurs critères Given/When/Then constituent la base du jeu de test. Les attendus authentifiés sont des exigences à vérifier par Selenium; seuls les résultats détaillés dans `docs/observations_site.md` sont revendiqués comme observés en direct.

### US1 — Authentification

**ID : US1**  
**En tant que client, je veux me connecter avec mes identifiants afin d'accéder au catalogue et à mon panier.**

| Critère | Given | When | Then |
| --- | --- | --- | --- |
| US1-AC01 | Un compte `standard_user` actif et le mot de passe `secret_sauce` | Je soumets le formulaire de connexion | Je suis authentifié et le catalogue des produits est affiché. |
| US1-AC02 | Un nom d'utilisateur ou un mot de passe absent | Je soumets le formulaire | La connexion est refusée, je reste sur l'écran de connexion et un message explicite indique le premier champ obligatoire manquant. |
| US1-AC03 | Des identifiants inconnus ou un mot de passe incorrect | Je soumets le formulaire | La connexion est refusée et le message d'erreur de correspondance des identifiants est affiché. |
| US1-AC04 | Le compte `locked_out_user` et le mot de passe `secret_sauce` | Je tente de me connecter | L'accès est refusé et un message indique que le compte est verrouillé. |

**Contraintes :** site public `https://www.saucedemo.com/`; comptes de démonstration utilisant le mot de passe commun `secret_sauce`; locateurs Selenium privilégiant `data-test`.  
**Règles métier :** aucun état de session après authentification invalide; username et password obligatoires; un compte verrouillé ne peut pas ouvrir le catalogue.

### US2 — Catalogue produits

**ID : US2**  
**En tant que client connecté, je veux parcourir, trier et consulter les produits afin de choisir un article en connaissance de cause.**

| Critère | Given | When | Then |
| --- | --- | --- | --- |
| US2-AC01 | Une session standard authentifiée | J'ouvre la page du catalogue | Les produits présentent leur nom, leur prix et un accès à leur détail. |
| US2-AC02 | Le catalogue affiché | Je sélectionne le tri par nom croissant ou décroissant | Les produits sont ordonnés respectivement de A à Z ou de Z à A. |
| US2-AC03 | Le catalogue affiché | Je sélectionne le tri par prix croissant ou décroissant | Les produits sont ordonnés du moins cher au plus cher ou du plus cher au moins cher. |
| US2-AC04 | Un produit du catalogue | Je sélectionne son nom ou son image puis reviens en arrière | La page détail correspond au produit choisi et le retour ramène au catalogue. |

**Contraintes :** le catalogue de démonstration comporte six produits; les prix sont comparés numériquement, pas lexicographiquement.  
**Règles métier :** le tri ne modifie ni le prix ni l'identité des produits; un détail ouvert depuis le catalogue doit correspondre au même produit.

### US3 — Panier

**ID : US3**  
**En tant que client connecté, je veux ajouter et supprimer des produits du panier afin de préparer ma commande.**

| Critère | Given | When | Then |
| --- | --- | --- | --- |
| US3-AC01 | Un panier vide et un produit disponible | J'ajoute ce produit | Le produit apparaît dans le panier et le badge reflète la quantité totale. |
| US3-AC02 | Un ou plusieurs produits dans le panier | Je supprime un produit | Le produit disparaît et le badge est décrémenté; il est absent lorsque le panier redevient vide. |
| US3-AC03 | Un panier alimenté | Je navigue entre catalogue et panier ou actualise la page | Le contenu reste cohérent pendant la session. |
| US3-AC04 | Un panier contenant zéro, un ou six produits distincts | J'ouvre le panier | L'état vide, l'article unique ou les six articles sont représentés sans erreur et avec le bon compteur. |

**Contraintes :** le catalogue expose six produits distincts; les bornes à couvrir sont 0, 1 et 6 articles; la persistance visée concerne la navigation et le refresh dans la session courante et doit être confirmée sur le site.  
**Règles métier :** ajout/suppression mettent à jour badge et liste de façon cohérente; la suppression du dernier article revient à l'état vide.

### US4 — Checkout

**ID : US4**  
**En tant que client ayant un panier non vide, je veux renseigner mes coordonnées et vérifier le récapitulatif afin de confirmer ma commande.**

| Critère | Given | When | Then |
| --- | --- | --- | --- |
| US4-AC01 | Un panier non vide et le formulaire de checkout étape 1 | Je soumets un formulaire où prénom, nom ou code postal manque | Je reste à l'étape 1 et un message identifie le premier champ obligatoire manquant. |
| US4-AC02 | Un panier non vide et les trois champs obligatoires renseignés | Je continue le checkout | L'étape 2 récapitule les mêmes articles et leurs quantités. |
| US4-AC03 | Le récapitulatif de commande | Je vérifie les montants | Le sous-total correspond aux articles, les taxes sont affichées et le total est égal au sous-total plus taxes. |
| US4-AC04 | Un récapitulatif correct | Je termine la commande | Une confirmation de commande est affichée et le flux arrive à l'état terminé. |

**Contraintes :** prénom, nom et code postal obligatoires; le calcul attendu est dérivé des montants affichés par l'application, sans taux de taxe présupposé dans le test.  
**Règles métier :** le checkout exige un panier non vide; le total doit être cohérent avec le sous-total et les taxes affichées; une commande terminée affiche une confirmation.

### US5 — Navigation et session

**ID : US5**  
**En tant que client, je veux utiliser le menu, réinitialiser l'état de l'application et fermer ma session afin de contrôler mon parcours.**

| Critère | Given | When | Then |
| --- | --- | --- | --- |
| US5-AC01 | Une session authentifiée | J'ouvre le menu latéral | Les actions de navigation et de session sont visibles et utilisables. |
| US5-AC02 | Une session authentifiée | Je me déconnecte | Je reviens à la connexion et une page protégée ne reste pas accessible sans nouvelle authentification. |
| US5-AC03 | Un panier non vide | Je sélectionne `Reset App State` | L'état du panier est réinitialisé selon le comportement attendu, à confirmer sur le site réel. |
| US5-AC04 | Aucune session authentifiée | J'accède directement à `/inventory.html`, `/cart.html` ou `/checkout-step-one.html` | Je suis renvoyé vers l'écran de connexion et l'accès protégé est signalé. |

**Contraintes :** les routes protégées doivent être testées sans authentification; le reset et le bouton retour nécessitent un navigateur.  
**Règles métier :** logout invalide l'accès aux pages protégées; le reset supprime l'état transitoire du panier sans créer de commande.

### Diagramme d'états

```mermaid
stateDiagram-v2
    [*] --> Deconnecte
    Deconnecte --> Connecte: authentification valide
    Connecte --> PanierNonVide: ajout d'un article
    PanierNonVide --> Connecte: suppression du dernier article
    PanierNonVide --> CheckoutEtape1: checkout
    CheckoutEtape1 --> CheckoutEtape2: formulaire valide
    CheckoutEtape1 --> PanierNonVide: annuler
    CheckoutEtape2 --> PanierNonVide: annuler
    CheckoutEtape2 --> Termine: terminer la commande
    Termine --> Deconnecte: logout / nouvelle session
```

## 4. Architecture

L'architecture complète, les responsabilités, flux et diagramme de dépendances Mermaid figurent dans [`architecture.md`](architecture.md). Les composants principaux sont :

1. `requirements/` comme source d'exigences;
2. `generator/` pour les prompts versionnés, adaptateurs LLM et mode mock;
3. `validator/` pour le schéma, les invariants, l'export et la couverture;
4. `automation/pages/` et `automation/utils/` pour le POM, le driver et les helpers;
5. `automation/tests/` pour les quatre suites pytest;
6. `analysis/` pour les agrégats, le classement heuristique et la matrice;
7. `main.py` pour les commandes `generate`, `validate`, `run`, `analyze` et `all`.

## 5. Prompt engineering et génération

`generator/prompts.py` contient les prompts utilisés. Ils demandent à un rôle d'ingénieur QA ISTQB :

- le contexte d'une seule User Story, ses critères, contraintes et règles;
- un tableau JSON strict, sans Markdown, avec IDs `TC-USn-NNN` et les champs obligatoires;
- 8 à 12 cas par User Story couvrant positif/négatif, partitions d'équivalence, valeurs limites, tables de décision, transitions d'états et devinettes d'erreur;
- une sortie `draft` avec `review_notes` vide;
- deux exemples few-shot d'illustration, sans copie à l'identique;
- une instruction de réparation en cas de JSON invalide, pour **trois appels maximum** (première génération incluse).

Itération et leçons : le format a été séparé en génération par User Story, puis validé côté code plutôt que de faire confiance au texte du modèle. La chaîne de retry est testée avec un client factice qui renvoie d'abord un JSON invalide; le test confirme la réparation et la limite de trois tentatives. En exécution réelle, le fournisseur par défaut est `mock`, donc aucune génération distante ni clé API n'a été utilisée. Le jeu mock est déterministe et sert à éprouver le pipeline; il ne prétend pas être une réponse LLM externe.

## 6. Cas générés, revue et validation

Bilan réel de `reports/validation_summary.json` :

| Mesure | Résultat |
| --- | ---: |
| Cas bruts générés en mode mock | 52 |
| Cas validés par schéma et invariants | 52 |
| Cas rejetés | 0 |
| Cas corrigés par retry LLM | 0 |
| Critères d'acceptation couverts | 20 / 20 |
| Cas positifs / négatifs | 34 / 18 |
| Techniques présentes | 5 / 5 |

Le validateur contrôle le schéma JSON, les champs, le format et l'unicité des IDs, les doublons sémantiques, la correspondance critère ↔ User Story, la couverture de chaque critère, un mix positif/négatif et la présence de chacune des cinq techniques de conception. Les exports sont `testcases/validated/testcases.json` et `.csv`; la matrice exigences/couverture est `reports/coverage_matrix.csv`.

La checklist `testcases/review_checklist.md` consigne une revue statique des objectifs, données et liens d'acceptation. Les attentes qui nécessitent le site connecté restent explicitement marquées « À exécuter »; cette revue ne se substitue pas à une validation navigateur.

## 7. Automatisation Selenium et suites

Le code comprend 64 fonctions de test UI décorées avec `@pytest.mark.tc(...)`, 52 IDs de test distincts et **73 items UI collectés** après paramétrisation. Les Page Objects couvrent connexion, catalogue, panier, checkout et menu. Les interactions utilisent des attentes explicites `WebDriverWait`, des attributs `data-test` avec replis limités, et aucune attente fixe `time.sleep`. Un hook pytest prend une capture sous `reports/screenshots/` en cas d'échec (aucune capture ne peut être produite lorsque le navigateur n'a pas démarré).

- **functional** : 53 items sélectionnés, dont le test de `performance_glitch_user` également marqué performance;
- **cross_browser** : 9 items (3 parcours × Chrome/Firefox/Edge), skip si le navigateur est absent;
- **responsive** : 4 viewports (375×667, 768×1024, 1366×768, 1920×1080), contrôle menu, visibilité et débordement horizontal;
- **performance_robustness** : 8 items (Navigation Timing, `performance_glitch_user`, 10 connexions, double-clic, refresh checkout, retour navigateur, accès direct, refresh de session).

Les sélections par marqueur se chevauchent pour certains tests; les comptes par suite ne doivent pas être additionnés comme des items uniques.

## 8. Résultats d'exécution réels

Commande exécutée depuis l'environnement virtuel neuf : `python main.py all`.

| Résultat pytest | Nombre | Interprétation |
| --- | ---: | --- |
| Tests collectés | 124 | 51 unitaires + 73 UI |
| Passés | 51 | Tests unitaires de génération, validation, helpers, analyse et CLI |
| Échoués | 0 | Aucun échec dans le run complet |
| Skippés | 73 | Pré-requis navigateur absent pour chaque test UI |

Les **51 tests unitaires réellement exécutés ont réussi**. Le taux de réussite calculé par l'analyse est de 100 % sur les seuls tests exécutés; ce chiffre ne mesure pas la qualité de l'application. Les **73 tests UI n'ont pas testé SauceDemo** : ils sont tous skippés avec la raison `Navigateur ... absent du PATH`. Le taux de réussite E2E est donc non calculable, et non 100 %.

L'analyse générée (`reports/analysis.json`) classe 9 tests cross-browser, 53 tests de sélection fonctionnelle, 4 responsive et 8 performance/robustesse comme prérequis indisponibles. Elle détecte **0 anomalie applicative dans le run** parce qu'aucune UI n'a échoué; le test de cohérence des images `problem_user` reste skippé et ne constitue pas une anomalie observée. La matrice résultat `reports/traceability_matrix.csv` relie les tests sélectionnés aux scripts et marque les exécutions comme `skipped`.

Rapports produits : `reports/test-report.html` (pytest-html), `reports/test-results.json` (pytest-json-report), `reports/analysis.json`, `reports/anomalies.md`, `reports/coverage_matrix.csv` et `reports/traceability_matrix.csv`.

## 9. Sécurité, limites et risques

- Aucune clé d'API n'est stockée ou commitée. `.env` est ignoré et les valeurs de clés API dans `.env.example` sont vides.
- Les identifiants SauceDemo sont les comptes publics de démonstration fournis par l'application, pas des identifiants de production.
- Absence de navigateurs installés et filtrage réseau du terminal vers le site : les parcours authentifiés ne peuvent pas être validés dans cet environnement.
- Les attentes de login, tri, panier, calculs de checkout, reset, session et comportement de `problem_user`/`performance_glitch_user` doivent être confirmées en exécutant les suites sur Chrome, Firefox ou Edge.
- La classification d'anomalies est heuristique; l'analyse ne remplace pas la revue QA et les résultats skippés ne prouvent pas le comportement attendu.
- Les tests performance utilisent un seuil configurable (`PAGE_LOAD_THRESHOLD_MS`, 10 000 ms par défaut); il doit être ajusté à l'environnement mesuré.

## 10. Conclusion et suite recommandée

Le pipeline de génération mock, validation, POM, tests pytest, reporting et traçabilité est opérationnel et vérifié par des tests unitaires. Les critères fonctionnels sont représentés par des cas validés statiquement et par des scripts prêts à exécuter. La principale limite de cette livraison est explicite : aucun navigateur n'étant installé, l'exécution E2E réelle n'a pas eu lieu.

Pour finaliser l'étude expérimentale, installer Chrome/Firefox/Edge ou configurer `SELENIUM_REMOTE_URL`, lancer les quatre suites, examiner les résultats des comptes spéciaux, confirmer les oracles dans la checklist et régénérer le rapport. Les comptes `problem_user` et `performance_glitch_user` méritent une attention particulière, mais aucune anomalie n'est revendiquée avant cette vérification.
