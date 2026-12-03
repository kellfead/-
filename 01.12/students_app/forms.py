from django import forms
from .models import Student, StudyGroup


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'student_card',
            'last_name',
            'first_name',
            'middle_name',
            'age',
            'email',
            'group',
            'average_grade',
            'is_budget',
            'status',
        ]
        widgets = {
            'student_card': forms.TextInput(attrs={'placeholder': 'Например: ИС-2401'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Иванов'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'Иван'}),
            'middle_name': forms.TextInput(attrs={'placeholder': 'Иванович'}),
            'age': forms.NumberInput(attrs={'min': 15, 'max': 80}),
            'email': forms.EmailInput(attrs={'placeholder': 'student@college.ru'}),
            'average_grade': forms.NumberInput(attrs={'step': '0.01', 'min': '2.00', 'max': '5.00'}),
        }

    def clean_student_card(self):
        card = self.cleaned_data['student_card'].strip().upper()
        return card

    def clean_last_name(self):
        value = self.cleaned_data['last_name'].strip()
        if not value.replace('-', '').isalpha():
            raise forms.ValidationError('Фамилия должна содержать только буквы и дефис.')
        return value.capitalize()

    def clean_first_name(self):
        value = self.cleaned_data['first_name'].strip()
        if not value.replace('-', '').isalpha():
            raise forms.ValidationError('Имя должно содержать только буквы и дефис.')
        return value.capitalize()


class StudyGroupForm(forms.ModelForm):
    class Meta:
        model = StudyGroup
        fields = ['name', 'course', 'admission_year', 'curator', 'specialty']
