from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from ecole.models import Absence, CoursEmploi, Eleve, Enseignant, Matiere, Note, Parent
from ecole.utils import (
    ROLE_ELEVE,
    ROLE_ENSEIGNANT,
    ROLE_PARENT,
    creer_groupes_roles,
    creer_utilisateur_avec_role,
)


class Command(BaseCommand):
    help = "Crée des données de démonstration pour Scolaria."

    def handle(self, *args, **options):
        creer_groupes_roles()
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={"is_staff": True, "is_superuser": True, "first_name": "Admin", "last_name": "Scolaria"},
        )
        if created:
            admin.set_password("admin123")
            admin.save()

        math, _ = Matiere.objects.get_or_create(nom="Mathématiques", defaults={"coefficient": 2})
        francais, _ = Matiere.objects.get_or_create(nom="Français", defaults={"coefficient": 1})
        histoire, _ = Matiere.objects.get_or_create(nom="Histoire", defaults={"coefficient": 1})

        if not Enseignant.objects.exists():
            user, _, _ = creer_utilisateur_avec_role("prof", "Amina", "Benali", ROLE_ENSEIGNANT)
            enseignant = Enseignant.objects.create(utilisateur=user, prenom="Amina", nom="Benali", telephone="0600000001")
            enseignant.matieres.set([math, francais])
        else:
            enseignant = Enseignant.objects.first()
            user = enseignant.utilisateur
        user.set_password("prof123")
        user.save()

        if not Eleve.objects.exists():
            user, _, _ = creer_utilisateur_avec_role("eleve", "Youssef", "Amrani", ROLE_ELEVE)
            eleve = Eleve.objects.create(
                utilisateur=user,
                prenom="Youssef",
                nom="Amrani",
                date_naissance="2010-04-12",
                classe="3AC",
            )
        else:
            eleve = Eleve.objects.first()
            user = eleve.utilisateur
        user.set_password("eleve123")
        user.save()

        if not Parent.objects.exists():
            user, _, _ = creer_utilisateur_avec_role("parent", "Nadia", "Amrani", ROLE_PARENT)
            parent = Parent.objects.create(utilisateur=user, prenom="Nadia", nom="Amrani", telephone="0600000002", enfant=eleve)
        else:
            parent = Parent.objects.first()
            user = parent.utilisateur
        user.set_password("parent123")
        user.save()

        Note.objects.get_or_create(eleve=eleve, matiere=math, enseignant=enseignant, valeur=8.5)
        Note.objects.get_or_create(eleve=eleve, matiere=francais, enseignant=enseignant, valeur=13)
        Note.objects.get_or_create(eleve=eleve, matiere=histoire, enseignant=enseignant, valeur=11)

        for index in range(6):
            Absence.objects.get_or_create(
                eleve=eleve,
                date=timezone.localdate() - timedelta(days=index + 1),
                defaults={"justifiee": index % 2 == 0, "motif": "Démonstration"},
            )

        debut = timezone.now().replace(hour=9, minute=0, second=0, microsecond=0)
        CoursEmploi.objects.get_or_create(
            titre="Cours de mathématiques",
            matiere=math,
            enseignant=enseignant,
            classe=eleve.classe,
            debut=debut,
            fin=debut + timedelta(hours=2),
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Données créées. Admin: admin/admin123 | Prof: "
                f"{enseignant.utilisateur.username}/prof123 | Élève: "
                f"{eleve.utilisateur.username}/eleve123 | Parent: {parent.utilisateur.username}/parent123"
            )
        )
