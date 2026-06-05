import secrets
import string

from django.contrib.auth.models import Group, User
from django.utils.text import slugify


ROLE_ADMIN = "Admin"
ROLE_ENSEIGNANT = "Teacher"
ROLE_ELEVE = "Student"
ROLE_PARENT = "Parent"


def creer_groupes_roles():
    for nom in [ROLE_ADMIN, ROLE_ENSEIGNANT, ROLE_ELEVE, ROLE_PARENT]:
        Group.objects.get_or_create(name=nom)


def generer_mot_de_passe(longueur=10):
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(longueur))


def generer_nom_utilisateur(prefixe, prenom, nom):
    base = slugify(f"{prefixe}-{prenom}-{nom}") or prefixe
    candidat = base
    compteur = 1
    while User.objects.filter(username=candidat).exists():
        compteur += 1
        candidat = f"{base}-{compteur}"
    return candidat


def creer_utilisateur_avec_role(prefixe, prenom, nom, role):
    creer_groupes_roles()
    username = generer_nom_utilisateur(prefixe, prenom, nom)
    password = generer_mot_de_passe()
    user = User.objects.create_user(
        username=username,
        password=password,
        first_name=prenom,
        last_name=nom,
    )
    user.groups.add(Group.objects.get(name=role))
    return user, username, password
