from django.db import IntegrityError, models, router, transaction
from django.utils import timezone


class Student(models.Model):
    """A student record stored in the PostgreSQL database."""

    COURSE_CHOICES = [
        ('BSIT', 'BS Information Technology'),
        ('BSCS', 'BS Computer Science'),
        ('BSBA', 'BS Business Administration'),
        ('BEED', 'Bachelor of Elementary Education'),
        ('BTLED', 'Bachelor of Technology and Livelihood Education'),
        ('BSA', 'BS Accountancy'),
    ]

    student_id = models.CharField(max_length=20, unique=True, editable=False)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, default='')
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    course = models.CharField(max_length=100, choices=COURSE_CHOICES)
    year_level = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ['student_id']

    def save(self, *args, **kwargs):
        if not (self._state.adding and not self.student_id):
            super().save(*args, **kwargs)
            return

        using = kwargs.get('using') or router.db_for_write(
            type(self), instance=self
        )
        for attempt in range(5):
            self.student_id = self._next_student_id(using)
            try:
                with transaction.atomic(using=using):
                    super().save(*args, **kwargs)
                return
            except IntegrityError:
                self.pk = None
                self._state.adding = True
                if attempt == 4:
                    raise

    @classmethod
    def _next_student_id(cls, using):
        year = timezone.localdate().year
        prefix = f'{year}-'
        numbers = []
        for student_id in (
            cls.objects.using(using)
            .filter(student_id__startswith=prefix)
            .values_list('student_id', flat=True)
        ):
            suffix = student_id[len(prefix):]
            if suffix.isdigit():
                numbers.append(int(suffix))
        return f'{year}-{max(numbers, default=0) + 1:03d}'

    def __str__(self):
        return f'{self.student_id} - {self.full_name}'

    @property
    def full_name(self):
        return ' '.join(
            name for name in (self.first_name, self.middle_name, self.last_name)
            if name
        )


class Teacher(models.Model):
    """A teacher record stored in the PostgreSQL database."""

    employee_id = models.CharField(max_length=20, unique=True, editable=False)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, default='')
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    department = models.CharField(max_length=100)
    position = models.CharField(max_length=100)

    class Meta:
        ordering = ['last_name', 'first_name']

    def save(self, *args, **kwargs):
        if not (self._state.adding and not self.employee_id):
            super().save(*args, **kwargs)
            return

        using = kwargs.get('using') or router.db_for_write(
            type(self), instance=self
        )
        for attempt in range(5):
            self.employee_id = self._next_employee_id(using)
            try:
                with transaction.atomic(using=using):
                    super().save(*args, **kwargs)
                return
            except IntegrityError:
                self.pk = None
                self._state.adding = True
                if attempt == 4:
                    raise

    @classmethod
    def _next_employee_id(cls, using):
        prefix = 'EMP-'
        numbers = []
        for employee_id in (
            cls.objects.using(using)
            .filter(employee_id__startswith=prefix)
            .values_list('employee_id', flat=True)
        ):
            suffix = employee_id[len(prefix):]
            if suffix.isdigit():
                numbers.append(int(suffix))
        return f'{prefix}{max(numbers, default=0) + 1:03d}'

    def __str__(self):
        return f'{self.employee_id} - {self.full_name}'

    @property
    def full_name(self):
        return ' '.join(
            name for name in (self.first_name, self.middle_name, self.last_name)
            if name
        )
