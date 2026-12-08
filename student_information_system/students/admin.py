from django.contrib import admin

from .models import Student, Teacher


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'student_id',
        'first_name',
        'middle_name',
        'last_name',
        'course',
        'year_level',
        'email',
    )
    list_filter = ('course', 'year_level')
    search_fields = (
        'student_id',
        'first_name',
        'middle_name',
        'last_name',
        'email',
    )
    ordering = ('student_id',)


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = (
        'employee_id',
        'first_name',
        'middle_name',
        'last_name',
        'department',
        'position',
        'email',
    )
    list_filter = ('department',)
    search_fields = (
        'employee_id',
        'first_name',
        'middle_name',
        'last_name',
        'email',
    )
    ordering = ('last_name', 'first_name')
