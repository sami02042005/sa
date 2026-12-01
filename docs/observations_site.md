# Observations du site réel — SauceDemo

**Date : 1 décembre 2026**  
**URL :** <https://www.saucedemo.com/>  
**Méthode :** consultation de la page publique et de routes HTTP protégées avec un navigateur de lecture. Le sandbox n'a ni Chrome, ni Firefox, ni Edge; la connexion directe au site depuis le terminal est filtrée. Aucun parcours authentifié n'est donc présenté comme exécuté.

## Observations effectivement reproduites

| URL consultée | Résultat observé |
| --- | --- |
| `/` | La page « Swag Labs » liste `standard_user`, `locked_out_user`, `problem_user`, `performance_glitch_user`, `error_user`, `visual_user`, et indique `secret_sauce` comme mot de passe commun. |
| `/inventory.html` sans session | Retour à l'écran de connexion, erreur exacte : `Epic sadface: You can only access '/inventory.html' when you are logged in.` |
| `/cart.html` sans session | Retour à l'écran de connexion, erreur exacte : `Epic sadface: You can only access '/cart.html' when you are logged in.` |
| `/checkout-step-one.html` sans session | Retour à l'écran de connexion, erreur exacte : `Epic sadface: You can only access '/checkout-step-one.html' when you are logged in.` |

## Limites d'observation

Les soumissions de formulaire, le catalogue authentifié, les erreurs de login, les montants de checkout, le reset, la persistance du panier et les vues responsive nécessitent une interaction navigateur. Les tests les couvrent, mais ils seront **skippés proprement** si aucun navigateur n'est installé et leurs attentes restent à confirmer lors d'une exécution Selenium sur le site. Les comptes de démonstration et plusieurs messages d'erreur sont indiqués dans la page d'accueil; les messages interactifs ne sont pas revendiqués ici comme observés directement.

Le test d'accès direct constitue la seule vérification E2E réelle réalisable dans cet environnement au jour du rapport. Les suites Selenium seront réellement lancées et leurs statuts (pass, fail, skip) rapportés sans remplacer les skips par des succès simulés.
