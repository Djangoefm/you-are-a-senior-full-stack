from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Matiere(models.Model):
    nom = models.CharField(max_length=120)
    coefficient = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["nom"]
        verbose_name = "matière"

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse("matiere_list")


class Enseignant(models.Model):
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE)
    prenom = models.CharField(max_length=80)
    nom = models.CharField(max_length=80)
    telephone = models.CharField(max_length=30, blank=True)
    matieres = models.ManyToManyField(Matiere, blank=True)

    class Meta:
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def get_absolute_url(self):
        return reverse("enseignant_list")


class Eleve(models.Model):
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE)
    prenom = models.CharField(max_length=80)
    nom = models.CharField(max_length=80)
    date_naissance = models.DateField()
    classe = models.CharField(max_length=60)

    class Meta:
        ordering = ["classe", "nom", "prenom"]

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def get_absolute_url(self):
        return reverse("eleve_list")

    def calculer_moyenne(self):
        notes = self.notes.all()
        if not notes.exists():
            return 0
        total = sum(note.valeur * note.matiere.coefficient for note in notes)
        coefficients = sum(note.matiere.coefficient for note in notes)
        return round(total / coefficients, 2) if coefficients else 0

    def total_absences(self):
        return self.absences.count()

    def est_a_risque(self):
        return self.calculer_moyenne() < 10 or self.total_absences() > 5

    def statut_prediction(self):
        return "À risque" if self.est_a_risque() else "Bon"

    def matieres_faibles(self):
        faibles = []
        for matiere in Matiere.objects.all():
            notes = self.notes.filter(matiere=matiere)
            if notes.exists():
                moyenne = sum(n.valeur for n in notes) / notes.count()
                if moyenne < 10:
                    faibles.append(matiere.nom)
        return faibles


class Parent(models.Model):
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE)
    prenom = models.CharField(max_length=80)
    nom = models.CharField(max_length=80)
    telephone = models.CharField(max_length=30, blank=True)
    enfant = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="parents")

    class Meta:
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def get_absolute_url(self):
        return reverse("parent_list")


class Note(models.Model):
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="notes")
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)
    enseignant = models.ForeignKey(Enseignant, on_delete=models.SET_NULL, null=True, blank=True)
    valeur = models.DecimalField(max_digits=4, decimal_places=2)
    date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "eleve"]

    def __str__(self):
        return f"{self.eleve} - {self.matiere}: {self.valeur}/20"

    def get_absolute_url(self):
        return reverse("note_list")


class Absence(models.Model):
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="absences")
    date = models.DateField()
    justifiee = models.BooleanField(default=False)
    motif = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-date", "eleve"]

    def __str__(self):
        etat = "justifiée" if self.justifiee else "non justifiée"
        return f"{self.eleve} - {self.date} ({etat})"

    def get_absolute_url(self):
        return reverse("absence_list")


class CoursEmploi(models.Model):
    titre = models.CharField(max_length=120)
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)
    enseignant = models.ForeignKey(Enseignant, on_delete=models.SET_NULL, null=True, blank=True)
    classe = models.CharField(max_length=60)
    debut = models.DateTimeField()
    fin = models.DateTimeField()

    class Meta:
        ordering = ["debut"]
        verbose_name = "cours d'emploi du temps"

    def __str__(self):
        return f"{self.titre} - {self.classe}"
