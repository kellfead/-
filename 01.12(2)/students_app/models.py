from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


class Specialty(models.Model):
    code = models.CharField(
        'Код специальности',
        max_length=20,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^\d{2}\.\d{2}\.\d{2}$',
                message='Код специальности должен быть в формате XX.XX.XX (например, 09.02.07).',
            )
        ],
    )
    name = models.CharField('Название специальности', max_length=200)
    department = models.CharField('Отделение / кафедра', max_length=150)

    class Meta:
        verbose_name = 'Специальность'
        verbose_name_plural = 'Специальности'
        ordering = ['code']

    def __str__(self) -> str:
        return f'{self.code} — {self.name}'


class StudyGroup(models.Model):
    name = models.CharField('Название группы', max_length=30, unique=True)
    course = models.PositiveSmallIntegerField(
        'Курс',
        validators=[MinValueValidator(1), MaxValueValidator(6)],
    )
    admission_year = models.PositiveIntegerField(
        'Год поступления',
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
    )
    curator = models.CharField('Куратор группы', max_length=150)
    specialty = models.ForeignKey(
        Specialty,
        on_delete=models.PROTECT,
        related_name='groups',
        verbose_name='Специальность',
    )

    class Meta:
        verbose_name = 'Учебная группа'
        verbose_name_plural = 'Учебные группы'
        ordering = ['name']

    def __str__(self) -> str:
        return f'{self.name} ({self.course} курс)'


class Student(models.Model):
    STATUS_ACTIVE = 'active'
    STATUS_ACADEMIC = 'academic'
    STATUS_EXPELLED = 'expelled'
    STATUS_GRADUATED = 'graduated'

    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Обучается'),
        (STATUS_ACADEMIC, 'Академический отпуск'),
        (STATUS_EXPELLED, 'Отчислен'),
        (STATUS_GRADUATED, 'Выпускник'),
    ]

    student_card = models.CharField(
        'Номер студ. билета',
        max_length=20,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^[А-ЯA-Z0-9\-]{4,20}$',
                message='Номер билета должен содержать от 4 до 20 заглавных букв, цифр или дефис.',
            )
        ],
    )
    last_name = models.CharField('Фамилия', max_length=100)
    first_name = models.CharField('Имя', max_length=100)
    middle_name = models.CharField('Отчество', max_length=100, blank=True)
    age = models.PositiveSmallIntegerField(
        'Возраст',
        validators=[
            MinValueValidator(15, message='Возраст студента не может быть меньше 15 лет.'),
            MaxValueValidator(80, message='Возраст студента не может превышать 80 лет.'),
        ],
    )
    email = models.EmailField('Электронная почта', unique=True)
    average_grade = models.DecimalField(
        'Средний балл',
        max_digits=3,
        decimal_places=2,
        validators=[
            MinValueValidator(2.00, message='Средний балл не может быть ниже 2.00.'),
            MaxValueValidator(5.00, message='Средний балл не может превышать 5.00.'),
        ],
    )
    is_budget = models.BooleanField('Бюджетная основа', default=True)
    status = models.CharField(
        'Статус обучения',
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
    )
    group = models.ForeignKey(
        StudyGroup,
        on_delete=models.CASCADE,
        related_name='students',
        verbose_name='Группа',
    )
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Студент'
        verbose_name_plural = 'Студенты'
        ordering = ['last_name', 'first_name']

    def clean(self) -> None:
        super().clean()
        if self.last_name and len(self.last_name.strip()) < 2:
            raise ValidationError({'last_name': 'Фамилия должна содержать минимум 2 символа.'})
        if self.first_name and len(self.first_name.strip()) < 2:
            raise ValidationError({'first_name': 'Имя должно содержать минимум 2 символа.'})
        if self.status == self.STATUS_EXPELLED and self.average_grade and self.average_grade >= 4.5:
            raise ValidationError(
                {'status': 'Нельзя установить статус «Отчислен» при среднем балле 4.50 и выше без приказа.'}
            )

    @property
    def full_name(self) -> str:
        parts = [self.last_name, self.first_name, self.middle_name]
        return ' '.join(p for p in parts if p)

    def __str__(self) -> str:
        return f'{self.full_name} ({self.group.name})'
