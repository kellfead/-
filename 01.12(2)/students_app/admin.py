from django.contrib import admin
from .models import Specialty, Student, StudyGroup


class StudentInline(admin.TabularInline):
    model = Student
    extra = 0
    fields = ('student_card', 'last_name', 'first_name', 'age', 'average_grade', 'status')


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'groups_count')
    search_fields = ('code', 'name', 'department')
    ordering = ('code',)

    @admin.display(description='Кол-во групп')
    def groups_count(self, obj):
        return obj.groups.count()


@admin.register(StudyGroup)
class StudyGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialty', 'course', 'admission_year', 'curator', 'students_count')
    list_filter = ('course', 'specialty', 'admission_year')
    search_fields = ('name', 'curator', 'specialty__name')
    inlines = [StudentInline]

    @admin.display(description='Студентов')
    def students_count(self, obj):
        return obj.students.count()


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'student_card',
        'full_name',
        'group',
        'age',
        'average_grade',
        'is_budget',
        'status',
    )
    list_filter = ('status', 'is_budget', 'group__course', 'group')
    search_fields = ('student_card', 'last_name', 'first_name', 'middle_name', 'email')
    list_editable = ('status', 'average_grade')
    list_per_page = 20
