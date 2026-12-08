import os
from unittest import skipIf

from django.db import connection
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import StudentForm, TeacherForm
from .models import Student, Teacher


class StudentModelTests(TestCase):
    def test_string_representation_and_full_name(self):
        student = Student(
            student_id='2026-001',
            first_name='John',
            last_name='Santos',
            email='john@example.com',
            course='BSIT',
            year_level=3,
        )

        self.assertEqual(student.full_name, 'John Santos')
        self.assertEqual(str(student), '2026-001 - John Santos')

    def test_middle_name_is_included_only_when_provided(self):
        student = Student(
            student_id='2026-002',
            first_name='John',
            middle_name='Paul',
            last_name='Santos',
            email='john@example.com',
            course='BSIT',
        )
        self.assertEqual(student.full_name, 'John Paul Santos')

    def test_id_fields_are_not_form_inputs(self):
        self.assertNotIn('student_id', StudentForm().fields)
        self.assertNotIn('employee_id', TeacherForm().fields)


class StudentCRUDTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        Student.objects.all().delete()
        Teacher.objects.all().delete()
        cls.student = Student.objects.create(
            student_id='2026-001',
            first_name='John',
            last_name='Santos',
            email='john@example.com',
            course='BSIT',
            year_level=3,
        )

    def valid_payload(self, **overrides):
        data = {
            'first_name': 'Juan',
            'last_name': 'Dela Cruz',
            'email': 'juan@example.com',
            'course': 'BSIT',
            'year_level': 1,
        }
        data.update(overrides)
        return data

    def test_home_displays_dashboard_with_add_links(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')
        self.assertContains(response, reverse('student_create'))
        self.assertContains(response, reverse('teacher_create'))

    def test_root_url_displays_dashboard(self):
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Add Student')
        self.assertContains(response, 'Add Teacher')

    def test_about_page(self):
        response = self.client.get(reverse('about'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'About This Application')

    def test_student_list_displays_records(self):
        response = self.client.get(reverse('student_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Student Records')
        self.assertContains(response, '2026-001')
        self.assertContains(response, 'John Santos')

    def test_student_detail_page(self):
        response = self.client.get(
            reverse('student_detail', args=[self.student.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'john@example.com')

    def test_create_student(self):
        response = self.client.post(
            reverse('student_create'),
            self.valid_payload(),
        )

        self.assertRedirects(response, reverse('student_list'))
        student = Student.objects.get(first_name='Juan')
        self.assertRegex(
            student.student_id,
            rf'^{timezone.localdate().year}-\d{{3,}}$',
        )
        self.assertEqual(student.middle_name, '')

    def test_generated_student_id_avoids_existing_numbers(self):
        year = timezone.localdate().year
        Student.objects.create(
            student_id=f'{year}-900',
            first_name='Existing',
            last_name='Record',
            email='existing@example.com',
            course='BSIT',
            year_level=1,
        )
        response = self.client.post(
            reverse('student_create'),
            self.valid_payload(),
        )

        self.assertRedirects(response, reverse('student_list'))
        student = Student.objects.get(first_name='Juan')
        self.assertEqual(student.student_id, f'{year}-901')

    def test_create_student_rejects_invalid_year_level(self):
        response = self.client.post(
            reverse('student_create'),
            self.valid_payload(year_level=5),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Year level must be between 1 and 4.')
        self.assertFalse(Student.objects.filter(first_name='Juan').exists())

    def test_create_student_rejects_invalid_email(self):
        response = self.client.post(
            reverse('student_create'),
            self.valid_payload(email='not-an-email'),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter a valid email address.')
        self.assertFalse(Student.objects.filter(first_name='Juan').exists())

    def test_update_student(self):
        response = self.client.post(
            reverse('student_update', args=[self.student.pk]),
            self.valid_payload(
                first_name='John Paul',
                middle_name='',
                course='BSCS',
                year_level=4,
            ),
        )

        self.assertRedirects(
            response,
            reverse('student_detail', args=[self.student.pk]),
        )
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, 'John Paul')
        self.assertEqual(self.student.course, 'BSCS')
        self.assertEqual(self.student.year_level, 4)

    def test_update_student_keeps_own_id(self):
        student_id = self.student.student_id
        response = self.client.post(
            reverse('student_update', args=[self.student.pk]),
            self.valid_payload(),
        )

        self.assertRedirects(
            response,
            reverse('student_detail', args=[self.student.pk]),
        )
        self.student.refresh_from_db()
        self.assertEqual(self.student.student_id, student_id)

    def test_delete_confirmation_page(self):
        response = self.client.get(
            reverse('student_delete', args=[self.student.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Are you sure you want to delete')

    def test_delete_student(self):
        response = self.client.post(
            reverse('student_delete', args=[self.student.pk])
        )

        self.assertRedirects(response, reverse('student_list'))
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())

    def test_delete_requires_post(self):
        self.client.get(reverse('student_delete', args=[self.student.pk]))

        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

    def test_search_filters_records(self):
        Student.objects.create(
            student_id='2026-200',
            first_name='Maria',
            last_name='Clara',
            email='maria@example.com',
            course='BSCS',
            year_level=2,
        )

        response = self.client.get(reverse('student_list'), {'q': 'Maria'})

        self.assertContains(response, 'Maria Clara')
        self.assertNotContains(response, 'John Santos')

    def test_course_filter(self):
        Student.objects.create(
            student_id='2026-200',
            first_name='Maria',
            last_name='Clara',
            email='maria@example.com',
            course='BSCS',
            year_level=2,
        )

        response = self.client.get(
            reverse('student_list'), {'course': 'BSCS'}
        )

        self.assertContains(response, 'Maria Clara')
        self.assertNotContains(response, 'John Santos')

    def test_pagination(self):
        Student.objects.bulk_create([
            Student(
                student_id=f'2026-{number:03d}',
                first_name=f'Student{number}',
                last_name='Sample',
                email=f'student{number}@example.com',
                course='BSIT',
                year_level=1,
            )
            for number in range(100, 112)
        ])

        first_page = self.client.get(reverse('student_list'))
        second_page = self.client.get(reverse('student_list'), {'page': 2})

        self.assertEqual(first_page.context['page_obj'].paginator.num_pages, 2)
        self.assertEqual(len(first_page.context['students']), 10)
        self.assertEqual(second_page.context['page_obj'].number, 2)

    def test_csrf_protection_on_create(self):
        csrf_client = Client(enforce_csrf_checks=True)

        response = csrf_client.post(
            reverse('student_create'),
            self.valid_payload(),
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Student.objects.filter(first_name='Juan').exists())


class TeacherCRUDTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        Student.objects.all().delete()
        Teacher.objects.all().delete()
        cls.teacher = Teacher.objects.create(
            employee_id='EMP-001',
            first_name='Maria',
            last_name='Reyes',
            email='maria.reyes@example.com',
            department='College of Computer Studies',
            position='Instructor',
        )

    def valid_payload(self, **overrides):
        data = {
            'first_name': 'Jose',
            'last_name': 'Cruz',
            'email': 'jose.cruz@example.com',
            'department': 'College of Business Administration',
            'position': 'Assistant Professor',
        }
        data.update(overrides)
        return data

    def test_teacher_list_and_detail(self):
        list_response = self.client.get(reverse('teacher_list'))
        detail_response = self.client.get(
            reverse('teacher_detail', args=[self.teacher.pk])
        )

        self.assertContains(list_response, 'Teacher Records')
        self.assertContains(list_response, 'Maria Reyes')
        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, 'College of Computer Studies')

    def test_create_teacher(self):
        response = self.client.post(
            reverse('teacher_create'),
            self.valid_payload(middle_name='Rafael'),
        )

        self.assertRedirects(response, reverse('teacher_list'))
        teacher = Teacher.objects.get(first_name='Jose')
        self.assertRegex(teacher.employee_id, r'^EMP-\d{3,}$')
        self.assertEqual(teacher.full_name, 'Jose Rafael Cruz')

    def test_generated_employee_id_avoids_existing_numbers(self):
        Teacher.objects.create(
            employee_id='EMP-900',
            first_name='Existing',
            last_name='Record',
            email='existing.teacher@example.com',
            department='College of Computer Studies',
            position='Instructor',
        )
        response = self.client.post(
            reverse('teacher_create'),
            self.valid_payload(),
        )

        self.assertRedirects(response, reverse('teacher_list'))
        teacher = Teacher.objects.get(first_name='Jose')
        self.assertEqual(teacher.employee_id, 'EMP-901')

    def test_update_teacher(self):
        response = self.client.post(
            reverse('teacher_update', args=[self.teacher.pk]),
            self.valid_payload(
                position='Professor',
            ),
        )

        self.assertRedirects(
            response,
            reverse('teacher_detail', args=[self.teacher.pk]),
        )
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.position, 'Professor')

    def test_delete_teacher(self):
        response = self.client.post(
            reverse('teacher_delete', args=[self.teacher.pk])
        )

        self.assertRedirects(response, reverse('teacher_list'))
        self.assertFalse(Teacher.objects.filter(pk=self.teacher.pk).exists())


@skipIf(
    os.environ.get('DJANGO_DB', 'postgres').strip().lower() == 'sqlite',
    'PostgreSQL-specific check skipped when DJANGO_DB=sqlite.',
)
class PostgreSQLConnectionTests(TestCase):
    def test_database_vendor_is_postgresql(self):
        self.assertEqual(connection.vendor, 'postgresql')
