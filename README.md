# Taskspace — Application Web de Listes de Tâches Collaboratives

Application web collaborative de gestion de listes de tâches développée en **Python / Django** à partir de la base pédagogique `task_management_starter`, organisée et livrée en **3 lots / sprints** conformes à `SPECIFICATION.md`[cite: 21, 22, 23, 24, 25, 26].

## Périmètre et Fonctionnalités

- **Authentification & gabarits (`base.html`, `registration/login.html`, `registration/signup.html`)** : inscription avec unicité de l'e-mail, connexion, déconnexion en `POST`, redirection automatique vers `LOGIN_URL` et conservation du thème `static/css/style.css`[cite: 22, 24].
- **Modèle de données relationnel** : `User` (auth Django), `TaskList`, `Membership` (contrainte d'unicité `task_list` + `user`, inscription automatique du propriétaire), `Task` (`TODO`, `IN_PROGRESS`, `DONE`, horodatage automatique de `completed_at` au passage en *Terminée* et réinitialisation à la réouverture) et `Comment`[cite: 21, 22, 24, 25].
- **Tableau de bord dynamique (`/`)** : cartes des listes accessibles (`card-grid`) avec avancement (`X sur Y` ou `0 sur 0`), nombre de membres et file personnelle des tâches assignées[cite: 25].
- **Gestion des listes & des tâches (`/lists/new/`, `/lists/<id>/`, `/lists/<id>/tasks/<id>/`)** : création/édition de listes (édition réservée au propriétaire), création/édition de tâches, restriction du champ `assignee` aux membres actuels de la liste[cite: 25].
- **Collaboration & cycle de vie (Lot 3)** :
  - Ajout de membres par nom d'utilisateur ou e-mail (avec validation anti-doublon) et retrait de membre (révocation d'accès, désattribution des tâches, conservation des commentaires)[cite: 8, 23].
  - Fils de commentaires chronologiques sur les tâches avec validation anti-espaces vides[cite: 14, 23].
  - Suppression de liste en deux étapes (`GET` de confirmation sur `templates/tasks/list_confirm_delete.html`, `POST` protégé par CSRF, réservée au propriétaire)[cite: 16, 17, 23].
  - Contrôles d'accès stricts côté serveur (`404` / `403` sans divulguer l'existence des listes privées) et requêtes optimisées (`select_related`)[cite: 26].

## Hors périmètre (conforme à `SPECIFICATION.md`)

Messagerie d'équipe, pièces jointes, notifications, suivi du temps, tâches récurrentes et tableaux Kanban en glisser-déposer[cite: 26].

## Installation et Démarrage

```powershell
# 1. Créer et activer l'environnement virtuel
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Appliquer les migrations et vérifier le projet
python manage.py migrate
python manage.py check

# 4. Lancer le serveur de développement
python manage.py runserver


Comptes de Test (Environnement Local)
Rôle                                 Nom d'utilisateur      Mot de passe

Propriétaire / Admin de liste         nahawa_faye           Sprint2#Dakar2026! 

Membre collaborateur                  membre_test            ProjetTest#2026