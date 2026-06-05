# SCOLARIA

SCOLARIA est un système de gestion scolaire en français construit avec Django et Bootstrap 5.

## Fonctionnalités

- Authentification Django avec rôles: Admin, Teacher, Student, Parent
- Création automatique des comptes élèves, enseignants et parents
- CRUD complet: élèves, enseignants, parents, matières, notes, absences
- Notes avec moyenne automatique par élève
- Absences avec détection des élèves à risque
- Bulletin PDF avec WeasyPrint
- Suggestion simple de soutien selon les matières faibles
- Emploi du temps avec FullCalendar.js
- Tableau de bord moderne Bootstrap

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Ouvrir ensuite:

```text
http://127.0.0.1:8000/
```

Compte de démonstration:

```text
Admin: admin / admin123
Enseignant: prof-amina-benali / prof123
Élève: eleve-youssef-amrani / eleve123
Parent: parent-nadia-amrani / parent123
```

## Notes importantes

- Les identifiants créés automatiquement sont affichés après la création d'un élève, enseignant ou parent.
- Les élèves voient uniquement leurs notes, absences et bulletin.
- Les parents voient uniquement les données de leur enfant.
- Les enseignants peuvent gérer les notes et les absences.
- Les administrateurs ont un accès complet.
- Le bulletin utilise WeasyPrint. Sur Windows, installez les dépendances GTK/Pango de WeasyPrint pour le rendu complet; un PDF minimal de secours est généré si ces bibliothèques natives sont absentes.
