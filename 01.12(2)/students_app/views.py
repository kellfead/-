from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Avg, Count, Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import StudentForm
from .models import Specialty, Student, StudyGroup


class DashboardView(TemplateView):
    template_name = 'students_app/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_students'] = Student.objects.count()
        context['total_groups'] = StudyGroup.objects.count()
        context['total_specialties'] = Specialty.objects.count()
        context['avg_grade'] = Student.objects.aggregate(avg=Avg('average_grade'))['avg']
        context['budget_count'] = Student.objects.filter(is_budget=True).count()
        context['top_students'] = Student.objects.select_related('group', 'group__specialty').order_by('-average_grade')[:5]
        context['groups_summary'] = StudyGroup.objects.select_related('specialty').annotate(
            student_count=Count('students'),
            group_avg=Avg('students__average_grade'),
        )
        return context


class StudentListView(ListView):
    model = Student
    template_name = 'students_app/student_list.html'
    context_object_name = 'students'
    paginate_by = 10

    def get_queryset(self):
        queryset = Student.objects.select_related('group', 'group__specialty').all()

        query = self.request.GET.get('q', '').strip()
        group_id = self.request.GET.get('group', '').strip()
        specialty_id = self.request.GET.get('specialty', '').strip()
        status = self.request.GET.get('status', '').strip()
        budget = self.request.GET.get('budget', '').strip()
        adults_only = self.request.GET.get('adults', '').strip()

        if query:
            queryset = queryset.filter(
                Q(last_name__icontains=query)
                | Q(first_name__icontains=query)
                | Q(middle_name__icontains=query)
                | Q(student_card__icontains=query)
                | Q(email__icontains=query)
            )
        if group_id.isdigit():
            queryset = queryset.filter(group_id=int(group_id))
        if specialty_id.isdigit():
            queryset = queryset.filter(group__specialty_id=int(specialty_id))
        if status in dict(Student.STATUS_CHOICES):
            queryset = queryset.filter(status=status)
        if budget == '1':
            queryset = queryset.filter(is_budget=True)
        elif budget == '0':
            queryset = queryset.filter(is_budget=False)
        if adults_only == '1':
            queryset = queryset.filter(age__gt=18)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['groups'] = StudyGroup.objects.select_related('specialty').all()
        context['specialties'] = Specialty.objects.all()
        context['statuses'] = Student.STATUS_CHOICES
        context['filters'] = {
            'q': self.request.GET.get('q', ''),
            'group': self.request.GET.get('group', ''),
            'specialty': self.request.GET.get('specialty', ''),
            'status': self.request.GET.get('status', ''),
            'budget': self.request.GET.get('budget', ''),
            'adults': self.request.GET.get('adults', ''),
        }
        return context


class StudentDetailView(DetailView):
    model = Student
    template_name = 'students_app/student_detail.html'
    context_object_name = 'student'

    def get_queryset(self):
        return Student.objects.select_related('group', 'group__specialty')


class StudentCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Student
    form_class = StudentForm
    template_name = 'students_app/student_form.html'
    success_url = reverse_lazy('student_list')
    permission_required = 'students_app.add_student'

    def form_valid(self, form):
        messages.success(self.request, f'Студент {form.instance.full_name} успешно добавлен.')
        return super().form_valid(form)


class StudentUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Student
    form_class = StudentForm
    template_name = 'students_app/student_form.html'
    permission_required = 'students_app.change_student'

    def get_success_url(self):
        return reverse_lazy('student_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f'Данные студента {form.instance.full_name} обновлены.')
        return super().form_valid(form)


class StudentDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Student
    template_name = 'students_app/student_confirm_delete.html'
    success_url = reverse_lazy('student_list')
    permission_required = 'students_app.delete_student'

    def form_valid(self, form):
        messages.warning(self.request, f'Запись студента {self.object.full_name} удалена.')
        return super().form_valid(form)


class GroupListView(ListView):
    model = StudyGroup
    template_name = 'students_app/group_list.html'
    context_object_name = 'groups'

    def get_queryset(self):
        return StudyGroup.objects.select_related('specialty').annotate(
            student_count=Count('students'),
            avg_grade=Avg('students__average_grade'),
        )
