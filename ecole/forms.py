from django import forms

from .models import Absence, Eleve, Enseignant, Matiere, Note, Parent
from .utils import ROLE_ELEVE, ROLE_ENSEIGNANT, ROLE_PARENT, creer_utilisateur_avec_role


class EleveForm(forms.ModelForm):
    class Meta:
        model = Eleve
        fields = ["prenom", "nom", "date_naissance", "classe"]
        widgets = {"date_naissance": forms.DateInput(attrs={"type": "date"})}

    def save(self, commit=True):
        if self.instance.pk:
            return super().save(commit)
        user, username, password = creer_utilisateur_avec_role(
            "eleve", self.cleaned_data["prenom"], self.cleaned_data["nom"], ROLE_ELEVE
        )
        self.instance.utilisateur = user
        self.credentials = {"username": username, "password": password}
        return super().save(commit)


class EnseignantForm(forms.ModelForm):
    class Meta:
        model = Enseignant
        fields = ["prenom", "nom", "telephone", "matieres"]
        widgets = {"matieres": forms.CheckboxSelectMultiple}

    def save(self, commit=True):
        if self.instance.pk:
            return super().save(commit)
        user, username, password = creer_utilisateur_avec_role(
            "prof", self.cleaned_data["prenom"], self.cleaned_data["nom"], ROLE_ENSEIGNANT
        )
        self.instance.utilisateur = user
        self.credentials = {"username": username, "password": password}
        return super().save(commit)


class ParentForm(forms.ModelForm):
    class Meta:
        model = Parent
        fields = ["prenom", "nom", "telephone", "enfant"]

    def save(self, commit=True):
        if self.instance.pk:
            return super().save(commit)
        user, username, password = creer_utilisateur_avec_role(
            "parent", self.cleaned_data["prenom"], self.cleaned_data["nom"], ROLE_PARENT
        )
        self.instance.utilisateur = user
        self.credentials = {"username": username, "password": password}
        return super().save(commit)


class MatiereForm(forms.ModelForm):
    class Meta:
        model = Matiere
        fields = ["nom", "coefficient"]


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ["eleve", "matiere", "enseignant", "valeur"]
        widgets = {"valeur": forms.NumberInput(attrs={"min": 0, "max": 20, "step": "0.25"})}


class AbsenceForm(forms.ModelForm):
    class Meta:
        model = Absence
        fields = ["eleve", "date", "justifiee", "motif"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}
