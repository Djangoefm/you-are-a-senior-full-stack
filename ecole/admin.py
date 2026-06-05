from django.contrib import admin

from .models import Absence, CoursEmploi, Eleve, Enseignant, Matiere, Note, Parent

admin.site.register([Eleve, Enseignant, Parent, Matiere, Note, Absence, CoursEmploi])
