from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm, TeacherForm
from .models import Student, Teacher

PAGE_SIZE = 10


def home(request):
    """Show the dashboard and quick links to student and teacher records."""
    return render(request, 'students/dashboard.html', {
        'student_count': Student.objects.count(),
        'teacher_count': Teacher.objects.count(),
    })


def about(request):
    return render(request, 'students/about.html')


# ---------------------------------------------------------------------------
# Student CRUD
# ---------------------------------------------------------------------------
def student_list(request):
    """Read: display students with search, course filter, and pagination."""
    students = Student.objects.all()
    query = request.GET.get('q', '').strip()
    selected_course = request.GET.get('course', '').strip()

    if query:
        students = students.filter(
            Q(student_id__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )

    if selected_course:
        students = students.filter(course=selected_course)

    paginator = Paginator(students, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'students/student_list.html', {
        'page_obj': page_obj,
        'students': page_obj.object_list,
        'query': query,
        'selected_course': selected_course,
        'course_choices': Student.COURSE_CHOICES,
        'total_count': paginator.count,
    })


def student_create(request):
    """Create: add a new student through a validated ModelForm."""
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(
                request,
                f'Student {student.full_name} was added successfully.'
            )
            return redirect('student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm()

    return render(request, 'students/student_form.html', {
        'form': form,
        'title': 'Add Student',
    })


def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    return render(request, 'students/student_detail.html', {'student': student})


def student_update(request, pk):
    """Update: modify an existing student record."""
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'Student {student.full_name} was updated successfully.'
            )
            return redirect('student_detail', pk=student.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm(instance=student)

    return render(request, 'students/student_form.html', {
        'form': form,
        'title': 'Update Student',
        'student': student,
    })


def student_delete(request, pk):
    """Delete: confirm through GET, remove through POST."""
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        name = student.full_name
        student.delete()
        messages.success(request, f'Student {name} was deleted successfully.')
        return redirect('student_list')

    return render(
        request,
        'students/student_confirm_delete.html',
        {'student': student},
    )


# ---------------------------------------------------------------------------
# Teacher CRUD
# ---------------------------------------------------------------------------
def teacher_list(request):
    teachers = Teacher.objects.all()
    query = request.GET.get('q', '').strip()
    selected_department = request.GET.get('department', '').strip()

    if query:
        teachers = teachers.filter(
            Q(employee_id__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )

    if selected_department:
        teachers = teachers.filter(department=selected_department)

    departments = (
        Teacher.objects.values_list('department', flat=True)
        .distinct()
        .order_by('department')
    )

    paginator = Paginator(teachers, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'students/teacher_list.html', {
        'page_obj': page_obj,
        'teachers': page_obj.object_list,
        'query': query,
        'selected_department': selected_department,
        'departments': departments,
        'total_count': paginator.count,
    })


def teacher_create(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            teacher = form.save()
            messages.success(
                request,
                f'Teacher {teacher.full_name} was added successfully.'
            )
            return redirect('teacher_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = TeacherForm()

    return render(request, 'students/teacher_form.html', {
        'form': form,
        'title': 'Add Teacher',
    })


def teacher_detail(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    return render(request, 'students/teacher_detail.html', {'teacher': teacher})


def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)

    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'Teacher {teacher.full_name} was updated successfully.'
            )
            return redirect('teacher_detail', pk=teacher.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = TeacherForm(instance=teacher)

    return render(request, 'students/teacher_form.html', {
        'form': form,
        'title': 'Update Teacher',
        'teacher': teacher,
    })


def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)

    if request.method == 'POST':
        name = teacher.full_name
        teacher.delete()
        messages.success(request, f'Teacher {name} was deleted successfully.')
        return redirect('teacher_list')

    return render(
        request,
        'students/teacher_confirm_delete.html',
        {'teacher': teacher},
    )
