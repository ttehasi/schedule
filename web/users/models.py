from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
class StudentProfile(models.Model):
    """Профиль студента/ученика"""
    user = models.OneToOneField(
        'core.User', 
        on_delete=models.CASCADE, 
        related_name='student',
        limit_choices_to={'role': 'student'},
        verbose_name='Пользователь'
    )
    
    student_id = models.CharField(
        max_length=50, 
        unique=True,
        verbose_name='Студенческий билет/Зачетка'
    )
    
    YEAR_CHOICES = [(i, f'{i} курс/класс') for i in range(1, 12)]
    year = models.PositiveSmallIntegerField(
        choices=YEAR_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(11)],
        verbose_name='Курс/Класс'
    )
    
    enrollment_date = models.DateField(
        default=timezone.localtime(timezone.now()),
        verbose_name='Дата зачисления'
    )
    
    graduation_date = models.DateField(
        null=True, 
        blank=True,
        verbose_name='Дата выпуска'
    )
    
    is_active = models.BooleanField(default=True, verbose_name='Активный')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Профиль студента'
        verbose_name_plural = 'Профили студентов'
        ordering = ['user__last_name', 'user__first_name']
    
    def str(self):
        return f"{self.user.get_full_name()} ({self.student_id})"



class TeacherProfile(models.Model):
    """Профиль преподавателя"""
    user = models.OneToOneField(
        'core.User',
        on_delete=models.CASCADE,
        related_name='teacher',
        limit_choices_to={'role': 'teacher'},
        verbose_name='Пользователь'
    )
    
    department = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Кафедра/Отдел'
    )
    
    ACADEMIC_DEGREE_CHOICES = (
        ('none', 'Без степени'),
        ('candidate', 'Кандидат наук'),
        ('doctor', 'Доктор наук'),
        ('phd', 'PhD'),
        ('assistant', 'Ассистент'),
        ('docent', 'Доцент'),
        ('professor', 'Профессор'),
    )
    
    academic_degree = models.CharField(
        max_length=50,
        choices=ACADEMIC_DEGREE_CHOICES,
        default='none',
        verbose_name='Ученая степень/Звание'
    )
    
    position = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Должность'
    )
    
    office = models.CharField(
        max_length=50, 
        blank=True, 
        verbose_name='Кабинет/Офис'
    )
    
    work_experience = models.PositiveIntegerField(
        default=0, 
        verbose_name='Стаж (лет)'
    )
    
    bio = models.TextField(blank=True, verbose_name='Биография')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Профиль преподавателя'
        verbose_name_plural = 'Профили преподавателей'
        ordering = ['user__last_name', 'user__first_name']
    
    def str(self):
        degree = self.get_academic_degree_display()
        return f"{self.user.get_full_name()} ({degree}, {self.department})"