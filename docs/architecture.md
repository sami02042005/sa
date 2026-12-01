# Architecture technique

## Objectif

Le dépôt sépare les exigences, la génération assistée par LLM, la validation des cas, l'exécution Selenium et l'analyse des rapports. Les données échangent entre modules sous forme de JSON versionné; les exports CSV sont destinés à la revue et à la traçabilité.

## Modules et responsabilités

| Module | Responsabilités | Entrées | Sorties |
| --- | --- | --- | --- |
| `requirements/` | User Stories, critères Given/When/Then, règles, contraintes et diagramme d'états | Spécification SauceDemo | `user_stories.json` |
| `generator/llm_client.py` | Interface commune Gemini / Mistral / Groq / OpenAI; mode `mock`; lecture des secrets depuis l'environnement | Prompt, fournisseur choisi par `.env` | Texte JSON du fournisseur |
| `generator/prompts.py` | Prompt ISTQB versionné, exemples few-shot, format strict, couverture de techniques, prompt de réparation | Une User Story complète | Prompt de génération/correction |
| `generator/generate_testcases.py` | Parcourt les User Stories, parse les réponses, tente au plus trois générations/corrections | User Stories + client LLM | `testcases/raw/*.json`, journal sans secret |
| `validator/schema.json` | Contrat de données JSON Schema 2020-12 | Cas bruts | Règles de structure |
| `validator/validate_testcases.py` | Champs et types, IDs, doublons, traçabilité, couverture, mix positif/négatif et techniques; statut `validated`; export JSON/CSV | Cas bruts et exigences | `testcases/validated/`, checklist de revue, résumé de validation |
| `validator/coverage_report.py` | Matrice exigences ↔ critères ↔ cas | Cas validés + User Stories | `reports/coverage_matrix.csv` |
| `automation/pages/` | Page Objects et interactions DOM, sélecteurs `data-test`, attentes Selenium explicites | WebDriver et page courante | Actions métier et valeurs lues |
| `automation/utils/` | Configuration, création du driver, chargement JSON, attente et calculs réutilisables | `.env`, cas validés | Objets/configuration de test |
| `automation/tests/` | Tests pytest fonctionnels, cross-browser, responsive et performance/robustness; marqueur `tc` | POM et données validées | Résultats pytest et captures d'échec |
| `analysis/analyze_results.py` | Regroupe résultats par suite/US/technique, classe les échecs et enrichit la matrice script/résultat | JSON pytest et cas validés | `reports/analysis.json`, anomalies et `traceability_matrix.csv` |
| `main.py` | CLI `generate`, `validate`, `run`, `analyze`, `all` | Arguments de commande | Orchestration et codes de sortie |

## Diagramme des dépendances

```mermaid
flowchart LR
    US[requirements/user_stories.json] --> P[generator/prompts.py]
    P --> L[generator/llm_client.py\nmock ou fournisseur LLM]
    L --> G[generator/generate_testcases.py]
    G --> RAW[testcases/raw/*.json]
    RAW --> V[validator/validate_testcases.py]
    S[validator/schema.json] --> V
    US --> V
    V --> VAL[testcases/validated/*.json + .csv]
    V --> CHECK[testcases/review_checklist.md]
    VAL --> COV[validator/coverage_report.py]
    COV --> CM[reports/coverage_matrix.csv]
    VAL --> D[automation/utils/data_loader.py]
    D --> T[automation/tests/*]
    T --> POM[automation/pages/*]
    POM --> SITE[https://www.saucedemo.com]
    T --> PYTEST[pytest-html + pytest-json-report]
    PYTEST --> JSON[reports/test-results.json]
    PYTEST --> HTML[reports/test-report.html]
    JSON --> A[analysis/analyze_results.py]
    VAL --> A
    CM --> A
    A --> OUT[analysis.json + anomalies + traceability_matrix.csv]
    CLI[main.py] --> G
    CLI --> V
    CLI --> T
    CLI --> A
```

## Flux de traitement

1. Une User Story, ses critères, ses contraintes et ses règles sont injectés dans un prompt distinct par fonctionnalité.
2. Le client LLM renvoie du JSON strict; le parseur répare au plus deux fois après la première tentative (trois appels maximum). En mode `mock`, 10 scénarios déterministes par User Story rendent la génération hors-ligne reproductible.
3. Le validateur contrôle le schéma et la couverture. Il n'écrit les fichiers validés que si le lot entier respecte les invariants; il annote les cas et crée une checklist distinguant revue statique et vérification réelle sur navigateur.
4. Les tests pytest chargent les données JSON, marquent chaque scénario par `@pytest.mark.tc("TC-USn-NNN")` et délèguent les interactions aux Page Objects.
5. pytest produit un rapport HTML et un JSON de résultats. L'analyse relie chaque test à son marqueur et à l'ID de test, calcule les agrégats et génère la matrice finale.

## Sécurité et exécution

- `.env` est ignoré par Git; seuls les noms de variables et des valeurs vides sont documentés dans `.env.example`.
- Le mode mock n'effectue aucun appel réseau LLM et ne nécessite pas de secret.
- Les mots de passe SauceDemo sont des identifiants publics de démonstration; ils sont configurables et ne sont pas des secrets de production.
- Les tests Selenium nécessitent un navigateur local ou une grille distante. Un navigateur absent donne un `skip` explicite, jamais un succès simulé.
- Les captures d'écran sont enregistrées dans `reports/screenshots/` uniquement en cas d'échec; elles peuvent contenir des données de page et ne sont pas versionnées.
