from django.urls import path

from . import views

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("eleves/", views.EleveListView.as_view(), name="eleve_list"),
    path("eleves/ajouter/", views.EleveCreateView.as_view(), name="eleve_create"),
    path("eleves/<int:pk>/modifier/", views.EleveUpdateView.as_view(), name="eleve_update"),
    path("eleves/<int:pk>/supprimer/", views.EleveDeleteView.as_view(), name="eleve_delete"),
    path("eleves/<int:pk>/bulletin/", views.bulletin_pdf, name="bulletin_pdf"),
    path("enseignants/", views.EnseignantListView.as_view(), name="enseignant_list"),
    path("enseignants/ajouter/", views.EnseignantCreateView.as_view(), name="enseignant_create"),
    path("enseignants/<int:pk>/modifier/", views.EnseignantUpdateView.as_view(), name="enseignant_update"),
    path("enseignants/<int:pk>/supprimer/", views.EnseignantDeleteView.as_view(), name="enseignant_delete"),
    path("parents/", views.ParentListView.as_view(), name="parent_list"),
    path("parents/ajouter/", views.ParentCreateView.as_view(), name="parent_create"),
    path("parents/<int:pk>/modifier/", views.ParentUpdateView.as_view(), name="parent_update"),
    path("parents/<int:pk>/supprimer/", views.ParentDeleteView.as_view(), name="parent_delete"),
    path("matieres/", views.MatiereListView.as_view(), name="matiere_list"),
    path("matieres/ajouter/", views.MatiereCreateView.as_view(), name="matiere_create"),
    path("matieres/<int:pk>/modifier/", views.MatiereUpdateView.as_view(), name="matiere_update"),
    path("matieres/<int:pk>/supprimer/", views.MatiereDeleteView.as_view(), name="matiere_delete"),
    path("notes/", views.NoteListView.as_view(), name="note_list"),
    path("notes/ajouter/", views.NoteCreateView.as_view(), name="note_create"),
    path("notes/<int:pk>/modifier/", views.NoteUpdateView.as_view(), name="note_update"),
    path("notes/<int:pk>/supprimer/", views.NoteDeleteView.as_view(), name="note_delete"),
    path("absences/", views.AbsenceListView.as_view(), name="absence_list"),
    path("absences/ajouter/", views.AbsenceCreateView.as_view(), name="absence_create"),
    path("absences/<int:pk>/modifier/", views.AbsenceUpdateView.as_view(), name="absence_update"),
    path("absences/<int:pk>/supprimer/", views.AbsenceDeleteView.as_view(), name="absence_delete"),
    path("emploi-du-temps/", views.EmploiDuTempsView.as_view(), name="emploi_du_temps"),
    path("emploi-du-temps/events/", views.events_emploi_du_temps, name="events_emploi_du_temps"),
]
