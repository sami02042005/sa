# Automatisation intelligente des tests logiciels — SauceDemo

Projet universitaire (FSS, ISTQB, 1ère année ingénieur) : génération contrôlée de cas de test, validation/traçabilité, puis automatisation Selenium + pytest du parcours SauceDemo avec Page Object Model.

## Démarrage en 5 commandes

```bash
# 1. Créer et activer l'environnement Python
python -m venv .venv && source .venv/bin/activate
# 2. Installer les dépendances
python -m pip install -r requirements.txt
# 3. Préparer la configuration locale (le mode mock n'exige aucune clé)
cp .env.example .env
# 4. Générer, valider, exécuter les suites et analyser les résultats
python main.py all
# 5. Ouvrir le rapport HTML produit par pytest
python -c "import webbrowser; from pathlib import Path; webbrowser.open(Path('reports/test-report.html').resolve().as_uri())"
```

Sous Windows, activez l'environnement avec `.venv\\Scripts\\activate` et copiez le modèle avec `copy .env.example .env`.

## Commandes ciblées

```bash
python main.py generate
python main.py validate
python main.py run --suite functional
python main.py run --suite cross_browser
python main.py run --suite responsive
python main.py run --suite performance_robustness
python main.py run --suite all
python main.py analyze
```

Les marqueurs pytest directs sont également disponibles : `pytest -m functional`, `pytest -m cross_browser`, `pytest -m responsive`, `pytest -m performance`. Cette forme collecte tout l'arbre puis désélectionne les autres marqueurs; ce n'est ni un échec ni un skip. Pour éviter le compteur « deselected », privilégiez `python main.py run --suite ...`, qui cible directement le dossier de la suite. Pour tout exécuter, utilisez `python main.py run --suite all`. Les rapports sont produits dans `reports/`.

## Configuration LLM et secrets

Le mode `LLM_PROVIDER=mock` génère un jeu déterministe sans réseau et sans clé API. Les adaptateurs Gemini, Mistral, Groq et OpenAI lisent leurs secrets depuis `.env` (`GEMINI_API_KEY`, `MISTRAL_API_KEY`, `GROQ_API_KEY`, `OPENAI_API_KEY`). Ne collez aucune clé dans le code, les rapports ou Git. `.env` est ignoré; les valeurs de clés API dans `.env.example` sont vides.

## Navigateurs

Chrome, Firefox et Edge sont reconnus. Les cas cross-browser sont paramétrés sur les trois navigateurs et sont skippés avec une raison explicite si le navigateur n'est pas présent. Selenium Manager peut obtenir un driver si le navigateur lui-même est installé. `SELENIUM_REMOTE_URL` permet d'utiliser une grille distante.

## Livrables et limites

- User Stories et diagramme d'états : `requirements/user_stories.json`.
- Cas bruts et validés : `testcases/`; checklist de revue : `testcases/review_checklist.md`.
- Architecture, rapport et plan oral : `docs/`.
- Matrices et rapports : `reports/`.

Les tests Selenium visent le site public réel; ils ne simulent pas ses résultats. Si aucun navigateur n'est installé ou si le site est inaccessible, pytest rapporte les cas comme `skipped`/`failed` et les résultats sont analysés avec cette limite.
