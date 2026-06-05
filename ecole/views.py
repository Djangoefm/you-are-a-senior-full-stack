from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView

from .forms import AbsenceForm, EleveForm, EnseignantForm, MatiereForm, NoteForm, ParentForm
from .models import Absence, CoursEmploi, Eleve, Enseignant, Matiere, Note, Parent
from .pdf import generer_pdf_simple


def est_admin(user):
    return user.is_superuser or user.is_staff or user.groups.filter(name="Admin").exists()


def est_enseignant(user):
    return user.groups.filter(name="Teacher").exists()


def est_eleve(user):
    return hasattr(user, "eleve")


def est_parent(user):
    return hasattr(user, "parent")


class RoleRequiredMixin(UserPassesTestMixin):
    roles_autorises = ()

    def test_func(self):
        user = self.request.user
        if est_admin(user):
            return True
        return any(
            [
                "teacher" in self.roles_autorises and est_enseignant(user),
                "student" in self.roles_autorises and est_eleve(user),
                "parent" in self.roles_autorises and est_parent(user),
            ]
        )


class AdminRequiredMixin(RoleRequiredMixin):
    roles_autorises = ()


class TeacherRequiredMixin(RoleRequiredMixin):
    roles_autorises = ("teacher",)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "ecole/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        eleves = Eleve.objects.all()
        moyennes = [eleve.calculer_moyenne() for eleve in eleves]
        context.update(
            {
                "total_eleves": eleves.count(),
                "total_enseignants": Enseignant.objects.count(),
                "moyenne_generale": round(sum(moyennes) / len(moyennes), 2) if moyennes else 0,
                "eleves_a_risque": [eleve for eleve in eleves if eleve.est_a_risque()],
            }
        )
        if est_eleve(self.request.user):
            context["mon_eleve"] = self.request.user.eleve
        if est_parent(self.request.user):
            context["mon_eleve"] = self.request.user.parent.enfant
        return context


class CredentialMessageMixin:
    def form_valid(self, form):
        response = super().form_valid(form)
        credentials = getattr(form, "credentials", None)
        if credentials:
            messages.success(
                self.request,
                f"Compte créé. Identifiant: {credentials['username']} | Mot de passe: {credentials['password']}",
            )
        return response


class ProfileDeleteMixin:
    def form_valid(self, form):
        user = self.object.utilisateur
        response = super().form_valid(form)
        user.delete()
        return response


class EleveListView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    model = Eleve
    template_name = "ecole/eleve_list.html"
    context_object_name = "eleves"
    roles_autorises = ("teacher", "student", "parent")

    def get_queryset(self):
        if est_eleve(self.request.user):
            return Eleve.objects.filter(pk=self.request.user.eleve.pk)
        if est_parent(self.request.user):
            return Eleve.objects.filter(pk=self.request.user.parent.enfant.pk)
        return Eleve.objects.all()


class EleveCreateView(LoginRequiredMixin, CredentialMessageMixin, AdminRequiredMixin, CreateView):
    model = Eleve
    form_class = EleveForm
    template_name = "ecole/form.html"


class EleveUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Eleve
    form_class = EleveForm
    template_name = "ecole/form.html"


class EleveDeleteView(LoginRequiredMixin, ProfileDeleteMixin, AdminRequiredMixin, DeleteView):
    model = Eleve
    template_name = "ecole/confirm_delete.html"
    success_url = reverse_lazy("eleve_list")


class EnseignantListView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    model = Enseignant
    template_name = "ecole/enseignant_list.html"
    context_object_name = "enseignants"
    roles_autorises = ("teacher",)


class EnseignantCreateView(LoginRequiredMixin, CredentialMessageMixin, AdminRequiredMixin, CreateView):
    model = Enseignant
    form_class = EnseignantForm
    template_name = "ecole/form.html"


class EnseignantUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Enseignant
    form_class = EnseignantForm
    template_name = "ecole/form.html"


class EnseignantDeleteView(LoginRequiredMixin, ProfileDeleteMixin, AdminRequiredMixin, DeleteView):
    model = Enseignant
    template_name = "ecole/confirm_delete.html"
    success_url = reverse_lazy("enseignant_list")


class ParentListView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = Parent
    template_name = "ecole/parent_list.html"
    context_object_name = "parents"


class ParentCreateView(LoginRequiredMixin, CredentialMessageMixin, AdminRequiredMixin, CreateView):
    model = Parent
    form_class = ParentForm
    template_name = "ecole/form.html"


class ParentUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Parent
    form_class = ParentForm
    template_name = "ecole/form.html"


class ParentDeleteView(LoginRequiredMixin, ProfileDeleteMixin, AdminRequiredMixin, DeleteView):
    model = Parent
    template_name = "ecole/confirm_delete.html"
    success_url = reverse_lazy("parent_list")


class MatiereListView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    model = Matiere
    template_name = "ecole/matiere_list.html"
    context_object_name = "matieres"
    roles_autorises = ("teacher", "student", "parent")


class MatiereCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = Matiere
    form_class = MatiereForm
    template_name = "ecole/form.html"


class MatiereUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Matiere
    form_class = MatiereForm
    template_name = "ecole/form.html"


class MatiereDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = Matiere
    template_name = "ecole/confirm_delete.html"
    success_url = reverse_lazy("matiere_list")


class NoteListView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    model = Note
    template_name = "ecole/note_list.html"
    context_object_name = "notes"
    roles_autorises = ("teacher", "student", "parent")

    def get_queryset(self):
        qs = Note.objects.select_related("eleve", "matiere", "enseignant")
        if est_eleve(self.request.user):
            return qs.filter(eleve=self.request.user.eleve)
        if est_parent(self.request.user):
            return qs.filter(eleve=self.request.user.parent.enfant)
        return qs


class NoteCreateView(LoginRequiredMixin, TeacherRequiredMixin, CreateView):
    model = Note
    form_class = NoteForm
    template_name = "ecole/form.html"

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if est_enseignant(self.request.user) and not est_admin(self.request.user):
            form.fields["enseignant"].initial = self.request.user.enseignant
            form.fields["enseignant"].disabled = True
        return form


class NoteUpdateView(LoginRequiredMixin, TeacherRequiredMixin, UpdateView):
    model = Note
    form_class = NoteForm
    template_name = "ecole/form.html"


class NoteDeleteView(LoginRequiredMixin, TeacherRequiredMixin, DeleteView):
    model = Note
    template_name = "ecole/confirm_delete.html"
    success_url = reverse_lazy("note_list")


class AbsenceListView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    model = Absence
    template_name = "ecole/absence_list.html"
    context_object_name = "absences"
    roles_autorises = ("teacher", "student", "parent")

    def get_queryset(self):
        qs = Absence.objects.select_related("eleve")
        if est_eleve(self.request.user):
            return qs.filter(eleve=self.request.user.eleve)
        if est_parent(self.request.user):
            return qs.filter(eleve=self.request.user.parent.enfant)
        return qs


class AbsenceCreateView(LoginRequiredMixin, TeacherRequiredMixin, CreateView):
    model = Absence
    form_class = AbsenceForm
    template_name = "ecole/form.html"


class AbsenceUpdateView(LoginRequiredMixin, TeacherRequiredMixin, UpdateView):
    model = Absence
    form_class = AbsenceForm
    template_name = "ecole/form.html"


class AbsenceDeleteView(LoginRequiredMixin, TeacherRequiredMixin, DeleteView):
    model = Absence
    template_name = "ecole/confirm_delete.html"
    success_url = reverse_lazy("absence_list")


class EmploiDuTempsView(LoginRequiredMixin, TemplateView):
    template_name = "ecole/emploi_du_temps.html"


def events_emploi_du_temps(request):
    if not request.user.is_authenticated:
        return JsonResponse([], safe=False)
    events = [
        {
            "title": f"{cours.titre} - {cours.classe}",
            "start": cours.debut.isoformat(),
            "end": cours.fin.isoformat(),
        }
        for cours in CoursEmploi.objects.all()
    ]
    return JsonResponse(events, safe=False)


def bulletin_pdf(request, pk):
    eleve = get_object_or_404(Eleve, pk=pk)
    autorise = est_admin(request.user) or est_enseignant(request.user)
    autorise = autorise or (est_eleve(request.user) and request.user.eleve == eleve)
    autorise = autorise or (est_parent(request.user) and request.user.parent.enfant == eleve)
    if not autorise:
        return render(request, "403.html", status=403)

    notes = list(eleve.notes.select_related("matiere"))
    absences = list(eleve.absences.all())
    moyenne = eleve.calculer_moyenne()
    matieres_faibles = eleve.matieres_faibles()
    html = render_to_string(
        "ecole/bulletin_pdf.html",
        {
            "eleve": eleve,
            "notes": notes,
            "absences": absences,
            "moyenne": moyenne,
            "matieres_faibles": matieres_faibles,
        },
        request=request,
    )
    try:
        from weasyprint import HTML

        pdf = HTML(string=html, base_url=request.build_absolute_uri("/")).write_pdf()
    except (ImportError, OSError):
        pdf = generer_pdf_simple(eleve, notes, absences, moyenne, matieres_faibles)
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="bulletin-{eleve.pk}.pdf"'
    return response
