from decimal import Decimal
from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand
from students_app.models import Specialty, Student, StudyGroup


class Command(BaseCommand):
    help = 'Заполняет базу начальными данными: 3 специальности, 4 группы, 16 студентов и тестовые аккаунты.'

    def handle(self, *args, **options):
        spec_is, _ = Specialty.objects.get_or_create(
            code='09.02.07',
            defaults={
                'name': 'Информационные системы и программирование',
                'department': 'Отделение информационных технологий',
            },
        )
        spec_ib, _ = Specialty.objects.get_or_create(
            code='10.02.05',
            defaults={
                'name': 'Обеспечение информационной безопасности автоматизированных систем',
                'department': 'Отделение информационной безопасности',
            },
        )
        spec_ks, _ = Specialty.objects.get_or_create(
            code='09.02.06',
            defaults={
                'name': 'Сетевое и системное администрирование',
                'department': 'Отделение информационных технологий',
            },
        )

        g_is24, _ = StudyGroup.objects.get_or_create(
            name='ИС-24',
            defaults={
                'course': 2,
                'admission_year': 2024,
                'curator': 'Петрова Ольга Викторовна',
                'specialty': spec_is,
            },
        )
        g_is23, _ = StudyGroup.objects.get_or_create(
            name='ИС-23',
            defaults={
                'course': 3,
                'admission_year': 2023,
                'curator': 'Сидоров Андрей Николаевич',
                'specialty': spec_is,
            },
        )
        g_ib24, _ = StudyGroup.objects.get_or_create(
            name='ИБ-24',
            defaults={
                'course': 2,
                'admission_year': 2024,
                'curator': 'Козлова Наталья Сергеевна',
                'specialty': spec_ib,
            },
        )
        g_ks25, _ = StudyGroup.objects.get_or_create(
            name='КС-25',
            defaults={
                'course': 1,
                'admission_year': 2025,
                'curator': 'Волков Сергей Павлович',
                'specialty': spec_ks,
            },
        )

        students_seed = [
            ('ИС-2401', 'Иванов', 'Иван', 'Иванович', 19, 'ivanov.ii@college.ru', Decimal('4.60'), True, 'active', g_is24),
            ('ИС-2402', 'Смирнова', 'Анна', 'Сергеевна', 18, 'smirnova.as@college.ru', Decimal('4.90'), True, 'active', g_is24),
            ('ИС-2403', 'Соколова', 'Мария', 'Дмитриевна', 19, 'sokolova.md@college.ru', Decimal('4.95'), True, 'active', g_is24),
            ('ИС-2404', 'Бойко', 'Иван', 'Александрович', 18, 'boyko.ia@college.ru', Decimal('4.75'), True, 'active', g_is24),
            ('ИС-2405', 'Новиков', 'Максим', 'Олегович', 19, 'novikov.mo@college.ru', Decimal('3.85'), False, 'active', g_is24),
            ('ИС-2301', 'Кузнецов', 'Дмитрий', 'Алексеевич', 20, 'kuznetsov.da@college.ru', Decimal('4.20'), True, 'active', g_is23),
            ('ИС-2302', 'Васильева', 'Екатерина', 'Игоревна', 20, 'vasilieva.ei@college.ru', Decimal('4.80'), True, 'active', g_is23),
            ('ИС-2303', 'Морозов', 'Артём', 'Николаевич', 21, 'morozov.an@college.ru', Decimal('3.90'), False, 'academic', g_is23),
            ('ИС-2304', 'Федорова', 'Дарья', 'Андреевна', 20, 'fedorova.da@college.ru', Decimal('4.55'), True, 'active', g_is23),
            ('ИБ-2401', 'Лебедев', 'Кирилл', 'Романович', 18, 'lebedev.kr@college.ru', Decimal('4.40'), True, 'active', g_ib24),
            ('ИБ-2402', 'Ковалева', 'Алина', 'Викторовна', 19, 'kovaleva.av@college.ru', Decimal('4.70'), True, 'active', g_ib24),
            ('ИБ-2403', 'Громов', 'Денис', 'Станиславович', 19, 'gromov.ds@college.ru', Decimal('3.50'), False, 'active', g_ib24),
            ('ИБ-2404', 'Орлова', 'Полина', 'Евгеньевна', 18, 'orlova.pe@college.ru', Decimal('4.65'), True, 'active', g_ib24),
            ('КС-2501', 'Попова', 'Елена', 'Владимировна', 17, 'popova.ev@college.ru', Decimal('4.80'), True, 'active', g_ks25),
            ('КС-2502', 'Зайцев', 'Никита', 'Денисович', 16, 'zaytsev.nd@college.ru', Decimal('4.10'), True, 'active', g_ks25),
            ('КС-2503', 'Белов', 'Тимур', 'Русланович', 17, 'belov.tr@college.ru', Decimal('3.75'), False, 'active', g_ks25),
        ]

        created_count = 0
        for card, last, first, middle, age, email, grade, budget, status, group in students_seed:
            _, created = Student.objects.get_or_create(
                student_card=card,
                defaults={
                    'last_name': last,
                    'first_name': first,
                    'middle_name': middle,
                    'age': age,
                    'email': email,
                    'average_grade': grade,
                    'is_budget': budget,
                    'status': status,
                    'group': group,
                },
            )
            if created:
                created_count += 1

        # Пользователи и права доступа
        admin_user, created_admin = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@college.ru', 'is_staff': True, 'is_superuser': True},
        )
        if created_admin:
            admin_user.set_password('admin12345')
            admin_user.save()

        methodist_group, _ = Group.objects.get_or_create(name='Методисты деканата')
        perms = Permission.objects.filter(
            content_type__app_label='students_app',
            codename__in=['add_student', 'change_student', 'delete_student', 'view_student'],
        )
        methodist_group.permissions.set(perms)

        methodist_user, created_m = User.objects.get_or_create(
            username='methodist',
            defaults={'email': 'methodist@college.ru', 'is_staff': False},
        )
        if created_m:
            methodist_user.set_password('methodist123')
            methodist_user.save()
        methodist_user.groups.add(methodist_group)

        viewer_user, created_v = User.objects.get_or_create(
            username='viewer',
            defaults={'email': 'viewer@college.ru', 'is_staff': False},
        )
        if created_v:
            viewer_user.set_password('viewer123')
            viewer_user.save()

        self.stdout.write(
            self.style.SUCCESS(
                f'Готово! Добавлено новых студентов: {created_count}. Всего в базе: {Student.objects.count()}.'
            )
        )
