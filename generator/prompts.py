"""Prompts versionnés pour générer et réparer des cas de test ISTQB."""

from __future__ import annotations

import json
from typing import Any


FEW_SHOT_EXAMPLES = [
    {
        "id": "TC-US1-EXAMPLE-001",
        "user_story": "US1",
        "objective": "Refuser un mot de passe invalide",
        "preconditions": ["L'utilisateur est déconnecté."],
        "test_data": {"username": "standard_user", "password": "incorrect"},
        "steps": ["Saisir le nom d'utilisateur.", "Saisir le mot de passe invalide.", "Soumettre le formulaire."],
        "expected_result": "La connexion est refusée; aucun catalogue authentifié n'est affiché.",
        "type": "négatif",
        "design_technique": "Partition d'équivalence",
        "acceptance_criterion": "US1-AC03",
        "suite": "functional",
        "priority": "P1",
        "status": "draft",
        "review_notes": "",
    },
    {
        "id": "TC-US3-EXAMPLE-002",
        "user_story": "US3",
        "objective": "Vérifier la borne supérieure du nombre de produits distincts",
        "preconditions": ["L'utilisateur est authentifié et le panier est vide."],
        "test_data": {"items": 6},
        "steps": ["Ajouter chacun des six produits distincts.", "Ouvrir le panier."],
        "expected_result": "Les six produits sont visibles et le compteur correspond à six.",
        "type": "positif",
        "design_technique": "Analyse des valeurs limites",
        "acceptance_criterion": "US3-AC04",
        "suite": "functional",
        "priority": "P2",
        "status": "draft",
        "review_notes": "",
    },
]


def build_generation_prompt(story: dict[str, Any]) -> str:
    """Assemble un prompt centré sur une seule User Story et ses critères."""
    story_payload = {
        key: story[key]
        for key in ("id", "titre", "user_story", "acceptance_criteria", "constraints", "business_rules")
        if key in story
    }
    schema_fields = [
        "id (TC-USn-NNN)", "user_story", "objective", "preconditions (liste)",
        "test_data (objet JSON)", "steps (liste de chaînes)", "expected_result",
        "type (positif|négatif)",
        "design_technique (Partition d'équivalence|Analyse des valeurs limites|Table de décision|Transition d'états|Devinette d'erreur)",
        "acceptance_criterion", "suite (functional|cross_browser|responsive|performance)",
        "priority (P1|P2|P3)", "status (draft)", "review_notes (chaîne vide)",
    ]
    return f"""Tu es ingénieur QA senior certifié ISTQB. Génère des cas de test Selenium indépendants et traçables pour la seule User Story fournie.

CONTEXTE
- Application: SauceDemo / Swag Labs, e-commerce de démonstration.
- Langue des objectifs, étapes et résultats: français.
- Respecte exactement les règles métier et les contraintes ci-dessous; n'invente pas de comportement non établi.
- Génère entre 8 et 12 cas, en couvrant tous les critères d'acceptation.

CONCEPTION DE TEST À COUVRIR
- Scénarios positifs et négatifs, partitions d'équivalence, valeurs limites (dont les bornes précisées), tables de décision/combinaisons, transitions d'états et devinettes d'erreur.
- Varie les données et évite les doublons sémantiques.
- Chaque cas doit pouvoir être automatisé, avec des étapes observables et un résultat attendu vérifiable.

FORMAT STRICT
- Réponds uniquement par un tableau JSON valide (aucun Markdown, commentaire ou texte avant/après).
- Chaque objet contient exactement les champs : {', '.join(schema_fields)}.
- Les IDs suivent TC-{story_payload['id']}-001, TC-{story_payload['id']}-002, etc.; ils sont uniques.
- `acceptance_criterion` doit être l'un des IDs fournis pour cette User Story.
- status vaut `draft`; review_notes vaut une chaîne vide.
- Utilise uniquement les valeurs de design_technique et de suite indiquées dans le format.

EXEMPLES FEW-SHOT (illustratifs; adapte-les à l'US, ne les recopie pas à l'identique)
{json.dumps(FEW_SHOT_EXAMPLES, ensure_ascii=False, indent=2)}

USER STORY ET EXIGENCES
{json.dumps(story_payload, ensure_ascii=False, indent=2)}
"""


def build_repair_prompt(original_prompt: str, invalid_output: str, error: str) -> str:
    """Demande une correction ciblée d'une sortie JSON invalide."""
    return f"""La réponse précédente n'est pas un JSON conforme. Corrige-la en respectant le prompt initial.

ERREUR DE VALIDATION
{error}

SORTIE À CORRIGER
{invalid_output}

PROMPT INITIAL
{original_prompt}

Réponds uniquement par le tableau JSON corrigé, sans Markdown ni explication."""
