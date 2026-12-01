"""Jeu déterministe hors-ligne servant à éprouver la chaîne de génération."""

from __future__ import annotations

from typing import Any


# Ces scénarios sont rédigés comme exemples contrôlés, pas comme une prétendue
# sortie d'un fournisseur LLM ni comme des résultats d'exécution Selenium.
_SCENARIOS: dict[str, list[dict[str, Any]]] = {
    "US1": [
        ("Connexion standard valide", "positif", "Partition d'équivalence", "US1-AC01", {"username": "standard_user", "password": "secret_sauce"}, "Le catalogue est affiché et l'URL se termine par /inventory.html."),
        ("Mot de passe incorrect", "négatif", "Partition d'équivalence", "US1-AC03", {"username": "standard_user", "password": "incorrect"}, "La connexion est refusée et le message indique que les identifiants ne correspondent pas."),
        ("Nom d'utilisateur absent", "négatif", "Analyse des valeurs limites", "US1-AC02", {"username": "", "password": "secret_sauce"}, "La connexion est refusée; le message signale que le nom d'utilisateur est requis."),
        ("Mot de passe absent", "négatif", "Analyse des valeurs limites", "US1-AC02", {"username": "standard_user", "password": ""}, "La connexion est refusée; le message signale que le mot de passe est requis."),
        ("Compte verrouillé", "négatif", "Table de décision", "US1-AC04", {"username": "locked_out_user", "password": "secret_sauce"}, "La connexion est refusée et un message signale que le compte est verrouillé."),
        ("Nom inconnu avec mot de passe valide", "négatif", "Partition d'équivalence", "US1-AC03", {"username": "utilisateur_inconnu", "password": "secret_sauce"}, "La connexion est refusée avec le message d'identifiants non reconnus."),
        ("Casse du nom d'utilisateur", "négatif", "Devinette d'erreur", "US1-AC03", {"username": "STANDARD_USER", "password": "secret_sauce"}, "La connexion n'ouvre pas le catalogue et affiche une erreur d'identifiants."),
        ("Espaces autour du nom d'utilisateur", "négatif", "Devinette d'erreur", "US1-AC03", {"username": " standard_user ", "password": "secret_sauce"}, "La connexion est refusée; aucun utilisateur inattendu n'est authentifié."),
        ("Session absente après échec", "négatif", "Transition d'états", "US1-AC03", {"username": "standard_user", "password": "incorrect"}, "Après l'échec, l'utilisateur reste déconnecté et une route protégée n'est pas accessible."),
        ("Utilisateur de démonstration problem_user", "positif", "Table de décision", "US1-AC01", {"username": "problem_user", "password": "secret_sauce"}, "L'authentification réussit; le catalogue est affiché."),
        ("Connexion performance_glitch_user", "positif", "Partition d'équivalence", "US1-AC01", {"username": "performance_glitch_user", "password": "secret_sauce"}, "L'authentification finit par afficher le catalogue dans un délai étendu."),
    ],
    "US2": [
        ("Affichage des six produits", "positif", "Partition d'équivalence", "US2-AC01", {}, "Six fiches de produit sont visibles avec nom et prix."),
        ("Tri des noms A-Z", "positif", "Table de décision", "US2-AC02", {"sort": "az"}, "Les noms affichés sont en ordre alphabétique croissant."),
        ("Tri des noms Z-A", "positif", "Table de décision", "US2-AC02", {"sort": "za"}, "Les noms affichés sont en ordre alphabétique décroissant."),
        ("Tri des prix croissant", "positif", "Table de décision", "US2-AC03", {"sort": "price_asc"}, "Les prix affichés sont en ordre numérique croissant."),
        ("Tri des prix décroissant", "positif", "Table de décision", "US2-AC03", {"sort": "price_desc"}, "Les prix affichés sont en ordre numérique décroissant."),
        ("Ouverture du détail d'un produit", "positif", "Transition d'états", "US2-AC04", {"product": "Sauce Labs Backpack"}, "La page de détail présente le produit sélectionné et son prix."),
        ("Retour du détail vers le catalogue", "positif", "Transition d'états", "US2-AC04", {"product": "Sauce Labs Backpack"}, "Le retour navigateur réaffiche le catalogue."),
        ("Conservation des produits après tri", "positif", "Devinette d'erreur", "US2-AC02", {"sort": "price_asc"}, "Le tri change l'ordre sans ajouter ni supprimer de produit."),
        ("Prix comparés numériquement", "positif", "Analyse des valeurs limites", "US2-AC03", {"sort": "price_asc"}, "Le premier prix est inférieur ou égal au suivant pour toute la liste."),
        ("Sélection du nom et de l'image", "positif", "Partition d'équivalence", "US2-AC04", {"product": "Sauce Labs Bike Light"}, "Le nom et l'image ouvrent le même détail produit."),
        ("Cohérence des images pour problem_user", "négatif", "Devinette d'erreur", "US2-AC01", {"username": "problem_user", "password": "secret_sauce"}, "Les images visibles sont associées à des produits cohérents; toute image répétée ou incorrecte est signalée comme anomalie."),
    ],
    "US3": [
        ("Ajout d'un article", "positif", "Partition d'équivalence", "US3-AC01", {"items": 1}, "L'article apparaît dans le panier et le badge vaut 1."),
        ("Panier à la limite haute de six articles", "positif", "Analyse des valeurs limites", "US3-AC04", {"items": 6}, "Les six produits distincts sont présents et le badge vaut 6."),
        ("Suppression du dernier article", "positif", "Analyse des valeurs limites", "US3-AC02", {"items": 1}, "Le panier est vide et le badge est masqué ou vaut zéro selon l'interface."),
        ("Suppression d'un article parmi plusieurs", "positif", "Table de décision", "US3-AC02", {"items": 2}, "Un seul article est supprimé et le compteur diminue de un."),
        ("État initial panier vide", "positif", "Analyse des valeurs limites", "US3-AC04", {"items": 0}, "Aucun article ni badge positif n'est affiché."),
        ("Persistance lors de la navigation", "positif", "Transition d'états", "US3-AC03", {"items": 1}, "Le contenu reste identique après un aller-retour catalogue/panier."),
        ("Persistance après actualisation", "positif", "Transition d'états", "US3-AC03", {"items": 1}, "Le contenu reste cohérent après rechargement dans la session."),
        ("Ajout rapide répété du même produit", "négatif", "Devinette d'erreur", "US3-AC01", {"items": 1, "action": "double_click", "product": "Sauce Labs Backpack"}, "Le produit n'est pas compté plusieurs fois par une action unique d'ajout."),
        ("Panier vide et continuité d'achat", "positif", "Transition d'états", "US3-AC04", {"items": 0}, "Le panier vide n'affiche aucun article et permet de revenir au catalogue."),
        ("Ajout depuis le détail produit", "positif", "Transition d'états", "US3-AC01", {"product": "Sauce Labs Backpack"}, "L'article est ajouté une fois et le badge reflète le nouveau contenu."),
    ],
    "US4": [
        ("Prénom manquant", "négatif", "Analyse des valeurs limites", "US4-AC01", {"first_name": "", "last_name": "Test", "postal_code": "1000"}, "Le checkout reste à l'étape 1 et signale le prénom obligatoire."),
        ("Nom manquant", "négatif", "Analyse des valeurs limites", "US4-AC01", {"first_name": "QA", "last_name": "", "postal_code": "1000"}, "Le checkout reste à l'étape 1 et signale le nom obligatoire."),
        ("Code postal manquant", "négatif", "Analyse des valeurs limites", "US4-AC01", {"first_name": "QA", "last_name": "Test", "postal_code": ""}, "Le checkout reste à l'étape 1 et signale le code postal obligatoire."),
        ("Trois champs absents", "négatif", "Table de décision", "US4-AC01", {"first_name": "", "last_name": "", "postal_code": ""}, "La validation empêche la progression et identifie un champ requis."),
        ("Formulaire valide", "positif", "Partition d'équivalence", "US4-AC02", {"first_name": "QA", "last_name": "Test", "postal_code": "1000"}, "L'étape 2 s'ouvre avec les articles du panier."),
        ("Articles identiques entre panier et récapitulatif", "positif", "Transition d'états", "US4-AC02", {"items": 2, "first_name": "QA", "last_name": "Test", "postal_code": "1000"}, "Les noms et quantités du récapitulatif correspondent au panier."),
        ("Sous-total égal à la somme des lignes", "positif", "Table de décision", "US4-AC03", {"items": 2, "first_name": "QA", "last_name": "Test", "postal_code": "1000"}, "Le sous-total affiché correspond à la somme des prix des lignes."),
        ("Total cohérent avec taxes affichées", "positif", "Devinette d'erreur", "US4-AC03", {"items": 2, "first_name": "QA", "last_name": "Test", "postal_code": "1000"}, "Le total affiché est égal au sous-total plus les taxes affichées, à l'arrondi monétaire près."),
        ("Confirmation de commande", "positif", "Transition d'états", "US4-AC04", {"first_name": "QA", "last_name": "Test", "postal_code": "1000"}, "Le message de confirmation de commande est affiché."),
        ("Annulation avant confirmation", "positif", "Transition d'états", "US4-AC02", {"action": "cancel"}, "L'utilisateur revient au panier sans commande terminée."),
    ],
    "US5": [
        ("Ouverture du menu latéral", "positif", "Transition d'états", "US5-AC01", {}, "Le menu latéral s'ouvre et ses commandes sont visibles."),
        ("Navigation All Items", "positif", "Transition d'états", "US5-AC01", {}, "La commande All Items ramène au catalogue."),
        ("Déconnexion", "positif", "Transition d'états", "US5-AC02", {}, "L'écran de connexion est affiché et la session est fermée."),
        ("Accès direct au catalogue sans session", "négatif", "Transition d'états", "US5-AC04", {"url": "/inventory.html"}, "La page renvoie vers la connexion avec le message d'accès protégé observé."),
        ("Accès direct au panier sans session", "négatif", "Transition d'états", "US5-AC04", {"url": "/cart.html"}, "La page renvoie vers la connexion et signale l'accès protégé."),
        ("Accès direct au checkout sans session", "négatif", "Transition d'états", "US5-AC04", {"url": "/checkout-step-one.html"}, "La page renvoie vers la connexion et signale l'accès protégé."),
        ("Reset App State avec panier rempli", "positif", "Transition d'états", "US5-AC03", {"items": 1}, "Le panier est vidé après la commande Reset App State."),
        ("Reset App State conserve la session", "positif", "Table de décision", "US5-AC03", {"items": 1}, "L'utilisateur reste authentifié et peut revenir au catalogue."),
        ("Retour navigateur après logout", "négatif", "Transition d'états", "US5-AC02", {}, "Une page protégée n'est pas accessible après déconnexion."),
        ("Session après actualisation", "positif", "Transition d'états", "US5-AC02", {"username": "standard_user", "password": "secret_sauce"}, "La session authentifiée et la page courante restent cohérentes après actualisation."),
    ],
}


def cases_for_story(story: dict[str, Any]) -> list[dict[str, Any]]:
    """Construit 8 à 12 cas déterministes avec le format commun du générateur mock."""
    story_id = story["id"]
    scenarios = _SCENARIOS.get(story_id)
    if scenarios is None:
        raise ValueError(f"Aucun scénario mock n'est défini pour {story_id}")

    cases: list[dict[str, Any]] = []
    for number, (objective, case_type, technique, criterion, data, expected) in enumerate(scenarios, 1):
        cases.append(
            {
                "id": f"TC-{story_id}-{number:03d}",
                "user_story": story_id,
                "objective": objective,
                "preconditions": ["Le site SauceDemo est disponible.", "Le navigateur démarre dans un état propre."],
                "test_data": data,
                "steps": [
                    "Ouvrir la page ou le parcours concerné.",
                    f"Exécuter le scénario : {objective.lower()}.",
                    "Vérifier le résultat attendu et l'état de la session.",
                ],
                "expected_result": expected,
                "type": case_type,
                "design_technique": technique,
                "acceptance_criterion": criterion,
                "suite": "functional",
                "priority": "P1" if case_type == "négatif" else "P2",
                "status": "draft",
                "review_notes": "",
            }
        )
    return cases
