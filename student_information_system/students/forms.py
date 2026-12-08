from django import forms

from .models import Student, Teacher


class StudentForm(forms.ModelForm):
    """ModelForm for creating and updating Student records."""

    class Meta:
        model = Student
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'email',
            'course',
            'year_level',
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'First name'}),
            'middle_name': forms.TextInput(attrs={'placeholder': 'Middle name (optional)'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'student@example.com'}),
            'year_level': forms.NumberInput(attrs={'min': 1, 'max': 4}),
        }

    def clean_first_name(self):
        return self.cleaned_data['first_name'].strip()

    def clean_middle_name(self):
        return self.cleaned_data['middle_name'].strip()

    def clean_last_name(self):
        return self.cleaned_data['last_name'].strip()

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()

    def clean_year_level(self):
        year_level = self.cleaned_data['year_level']

        if year_level < 1 or year_level > 4:
            raise forms.ValidationError(
                'Year level must be between 1 and 4.'
            )

        return year_level


class TeacherForm(forms.ModelForm):
    """ModelForm for creating and updating Teacher records."""

    class Meta:
        model = Teacher
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'email',
            'department',
            'position',
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'First name'}),
            'middle_name': forms.TextInput(attrs={'placeholder': 'Middle name (optional)'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'teacher@example.com'}),
            'department': forms.TextInput(attrs={'placeholder': 'e.g. College of Computer Studies'}),
            'position': forms.TextInput(attrs={'placeholder': 'e.g. Instructor'}),
        }

    def clean_first_name(self):
        return self.cleaned_data['first_name'].strip()

    def clean_middle_name(self):
        return self.cleaned_data['middle_name'].strip()

    def clean_last_name(self):
        return self.cleaned_data['last_name'].strip()

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()

    def clean_department(self):
        return self.cleaned_data['department'].strip()

    def clean_position(self):
        return self.cleaned_data['position'].strip()
