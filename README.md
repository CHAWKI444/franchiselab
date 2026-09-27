# Tashafi — Système de réservation hospitalière avec Odoo 17

Site public bilingue (anglais et arabe) et prise de rendez-vous pour une clinique, construit comme un ensemble de modules Odoo 17 Community. Le visiteur consulte les pages du site, réserve un créneau, écrit au cabinet ou discute avec le chatbot. Chaque demande utile est enregistrée dans Odoo : rendez-vous, e-mail de confirmation, piste CRM.

Ce dépôt contient les modules personnalisés (`tashafi_odoo`) et le script de démarrage Windows (`run_tashafi.ps1`). Le code source d’Odoo 17 n’est pas inclus : il s’installe à côté de ces modules.

## Ce que le projet couvre

- Site vitrine responsive, mobile d’abord, avec menus, pages légales, SEO et formulaire de contact.
- Réservation publique sur le calendrier Community. L’application Enterprise Appointments n’est pas requise.
- E-mail de confirmation en anglais ou en arabe, et création d’une piste CRM selon le type de visite.
- Chatbot bilingue, base de connaissances interne, et fournisseurs d’IA configurables.
- Live chat Odoo, avec repli optionnel vers tawk.to.
- Compte visiteur : inscription, connexion et déconnexion.

## Modules

| Module | Rôle | Dépendances Odoo |
|---|---|---|
| `tashafi_website` | Thème, pages, navigation, SEO, authentification visiteur, formulaire de contact | `website`, `website_blog`, `website_crm`, `website_livechat`, `auth_signup` |
| `tashafi_booking` | Formulaire de rendez-vous, types de visite, calendrier, e-mail, piste CRM | `crm`, `calendar`, `mail`, `tashafi_website` |
| `tashafi_chatbot` | Conversations, base de connaissances, escalade, notation | `website`, `crm`, `mail`, `tashafi_website` |
| `tashafi_livechat` | Live chat aux couleurs Tashafi, piste CRM, repli tawk.to | `im_livechat`, `website_livechat`, `crm`, `tashafi_website` |

Versions des modules : `17.0.1.1.0`. Licence : LGPL-3.

## Parcours public

| URL | Page |
|---|---|
| `/` | Accueil |
| `/about` | À propos, avec les membres d’équipe publiés |
| `/services` | Services publiés |
| `/approach` | Déroulement de la visite |
| `/insights` | Articles du blog Odoo publiés |
| `/book-consultation` | Formulaire de rendez-vous. `/book_consultation` pointe vers la même page |
| `/booking` | Redirection permanente (301) vers `/book-consultation` |
| `/book-consultation/thanks` | Confirmation après une réservation acceptée |
| `/contact` | Formulaire de contact, qui crée une piste CRM |
| `/privacy`, `/terms` | Confidentialité et conditions |
| `/login`, `/signup`, `/logout` | Espace visiteur |
| `/chatbot` | Interface du chatbot |

Le menu principal est : Home, About, Services, Your visit, Insights, Book, Contact.

## Réservation

Le formulaire demande le nom, l’e-mail, le téléphone, le type de consultation, la date, l’heure et des notes. Un champ leurre ignore les envois automatisés sans rien enregistrer.

Trois types sont livrés, chacun pour 30 minutes :

| Type | Piste CRM |
|---|---|
| General consultation | Oui |
| Specialist visit | Oui. La spécialité se précise dans les notes |
| Follow-up visit | Non |

L’heure saisie est interprétée dans le fuseau du visiteur, sinon `Asia/Riyadh`, puis stockée en UTC. À la confirmation, Odoo crée l’événement de calendrier, envoie l’e-mail (modèle anglais ou arabe selon la langue du site) et, si le type le prévoit, une piste CRM.

Un lien Google Calendar peut être proposé en complément. La valeur par défaut est dans `tashafi_odoo/tashafi_booking/defaults.py`. Elle se remplace sans modifier le code :

**Paramètres → Technique → Paramètres système**, clé `tashafi_booking.google_calendar_embed_url`.

Les types de visite se gèrent dans le backend Odoo, modèle `tashafi.appointment.type`.

## Chatbot

Le widget public parle à ces routes JSON : `/chatbot/init`, `/chatbot/message`, `/chatbot/history`, `/chatbot/escalate`, `/chatbot/rate`.

- La langue est détectée (anglais ou arabe).
- Les réponses s’appuient d’abord sur la base de connaissances interne.
- Un fournisseur externe est optionnel : OpenAI, Anthropic ou Mistral. La clé API se saisit dans la configuration du chatbot et n’est pas écrite dans ce dépôt.
- Le visiteur peut être orienté vers la réservation, le formulaire de contact ou le live chat.
- Chaque session est conservée (`tashafi.chatbot.session`) et peut être liée à une piste CRM.
- Les anciens droits qui laissaient le public lire toutes les conversations sont retirés à l’installation.

## Live chat

`tashafi_livechat` reprend le live chat Odoo, applique l’identité visuelle Tashafi, crée une piste CRM à partir de la conversation et peut basculer vers tawk.to si aucun opérateur Odoo n’est disponible.

## Langues

L’anglais est la langue par défaut des pages et des libellés. L’arabe (`ar_001`) et la mise en page de droite à gauche sont prévus.

1. Dans Odoo : **Paramètres → Traductions → Langues**, installer Arabic / `ar_001`.
2. Sur le site : ajouter l’arabe aux langues du site web.
3. Les traductions livrées sont dans `tashafi_website/i18n/ar_001.po` et `tashafi_booking/i18n/ar_001.po`.

## Prérequis

- Odoo 17.0 Community
- Python 3.10 ou plus récent
- PostgreSQL 13 ou plus récent, à l’écoute sur `127.0.0.1:5432`
- Node.js et Sass, pour la compilation des assets SCSS
- Windows et PowerShell pour `run_tashafi.ps1`

Modules Odoo attendus en plus de ceux listés plus haut : `website`, `website_blog`, `website_crm`, `website_livechat`, `auth_signup`, `crm`, `calendar`, `mail`, `im_livechat`.

## Installation

Les chemins ci-dessous correspondent à une installation locale où Odoo et ce projet sont voisins. Adaptez-les si vos dossiers sont ailleurs.

1. Cloner ce dépôt. Odoo 17.0 s’installe à part. Le script utilise des chemins absolus : modifiez les trois variables en tête de `run_tashafi.ps1` si votre machine n’a pas la même arborescence.

   ```text
   C:\Users\chawk\chawki1444\odoo-17.0\odoo-bin
   C:\Users\chawk\chawki1444\odoo-17.0\debian\odoo.conf
   C:\Users\chawk\chawki1444\odoo-venv\Scripts\python.exe
   ```

2. Créer l’environnement Python et installer les dépendances d’Odoo :

   ```powershell
   python -m venv odoo-venv
   .\odoo-venv\Scripts\pip install -r odoo-17.0\requirements.txt
   ```

3. Dans `odoo.conf`, déclarer le dossier des modules personnalisés (`addons_path` doit contenir le chemin de `tashafi_odoo`) et les accès PostgreSQL (`db_host`, `db_port`, `db_user`, `db_password`).

4. Démarrer PostgreSQL, puis créer la base :

   ```powershell
   psql -U postgres -c "CREATE DATABASE tashafi_db;"
   ```

5. Lancer Odoo et mettre à jour les quatre modules :

   ```powershell
   .\run_tashafi.ps1
   ```

   Le script vérifie que PostgreSQL répond sur `127.0.0.1:5432`, puis exécute :

   ```text
   python odoo-bin -c odoo.conf -d tashafi_db -u tashafi_website,tashafi_booking,tashafi_chatbot,tashafi_livechat --without-demo=all --max-cron-threads=1
   ```

6. Ouvrir Odoo, aller dans **Applications**, retirer le filtre « Applications » si besoin, puis installer **Tashafi Website**. Les trois autres modules s’installent avec lui grâce aux dépendances, ou se mettent à jour au lancement du script.

Adresse locale habituelle : `http://localhost:8069`. Le site public de référence du projet est [https://www.tashafi.com](https://www.tashafi.com).

## Configuration après installation

| Réglage | Où |
|---|---|
| Langue arabe | Paramètres → Traductions, puis langues du site |
| Lien Google Calendar | Paramètre système `tashafi_booking.google_calendar_embed_url` |
| Types de rendez-vous | Backend, `tashafi.appointment.type` |
| Modèle d’e-mail | `tashafi_booking/data/mail_template.xml`, éditable dans Odoo |
| Clé et fournisseur du chatbot | Configuration du chatbot (groupe Administration) |
| Live chat et tawk.to | Données de `tashafi_livechat` et canaux Live Chat |
| Analytics et SEO | `tashafi_website/data/seo_data.xml` et la configuration du site |

Le fichier `odoo.conf` et les mots de passe de base ne font pas partie de ce dépôt. Ne les y ajoutez pas.

## Arborescence

```text
run_tashafi.ps1
tashafi_odoo/
  tashafi_website/     pages, thème SCSS, auth, SEO, vues backend
  tashafi_booking/     rendez-vous, e-mails, sécurité, tests
  tashafi_chatbot/     API, base de connaissances, widget
  tashafi_livechat/    live chat et tests
```

Chaque module suit la structure Odoo : `__manifest__.py`, `models`, `controllers`, `views`, `data`, `security`, `static`, et `tests` lorsqu’ils existent.

## Tests

Des tests Odoo sont fournis pour la réservation, la langue du chatbot et le live chat :

```text
tashafi_odoo/tashafi_booking/tests/test_appointment.py
tashafi_odoo/tashafi_chatbot/tests/test_language.py
tashafi_odoo/tashafi_livechat/tests/test_livechat.py
```

Depuis la racine d’Odoo, avec la base et le `addons_path` déjà configurés :

```powershell
.\odoo-venv\Scripts\python.exe .\odoo-17.0\odoo-bin -c .\odoo-17.0\debian\odoo.conf -d tashafi_db --test-enable --stop-after-init -u tashafi_booking,tashafi_chatbot,tashafi_livechat --without-demo=all
```

## Pile technique

- Odoo 17 Community (Python)
- PostgreSQL
- QWeb, SCSS et JavaScript côté site
- CRM, Calendrier et Mail d’Odoo
- OpenAI, Anthropic ou Mistral, uniquement si une clé est configurée dans Odoo

## Licence

Les modules de ce dépôt sont publiés sous **LGPL-3**, comme indiqué dans chaque manifeste. Odoo 17 Community reste soumis à sa propre licence.
