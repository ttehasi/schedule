from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
class UserGroup(models.Model):
    """Учебная группа (класс в школе, группа в вузе)"""
    organization = models.ForeignKey(
        'core.Organization', 
        on_delete=models.CASCADE, 
        related_name='user_groups',
        verbose_name='Организация'
    )
    
    name = models.CharField(max_length=100, verbose_name='Название группы')
    
    GROUP_TYPE_CHOICES = (
        ('school_class', 'Школьный класс'),
        ('university_group', 'Университетская группа'),
        ('course', 'Курс (поток)'),
        ('section', 'Кружок/Секция'),
    )
    
    group_type = models.CharField(
        max_length=50, 
        choices=GROUP_TYPE_CHOICES, 
        default='university_group',
        verbose_name='Тип группы'
    )
    
    year = models.PositiveSmallIntegerField(
        null=True, 
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(11)],
        verbose_name='Курс/Класс'
    )
    
    curator = models.ForeignKey(
        'core.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='curated_groups',
        limit_choices_to={'role__in': ['teacher', 'curator']},
        verbose_name='Куратор'
    )
    
    monitor = models.ForeignKey(
        'core.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='monitored_groups',
        limit_choices_to={'role': 'student'},
        verbose_name='Староста'
    )
    
    description = models.TextField(blank=True, verbose_name='Описание')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Связь с StudentProfile (студенты в группе)
    students = models.ManyToManyField(
        'users.StudentProfile',
        through='GroupEnrollment',
        related_name='enrolled_groups',
        verbose_name='Студенты'
    )
    
    class Meta:
        verbose_name = 'Учебная группа'
        verbose_name_plural = 'Учебные группы'
        unique_together = ('organization', 'name')
        ordering = ['year', 'name']
    
    def str(self):
        return f"{self.name} ({self.organization})"
    
    def get_student_count(self):
        return self.students.count()
    get_student_count.short_description = 'Кол-во студентов'



class GroupEnrollment(models.Model):
    """Промежуточная модель для зачисления студентов в группы"""
    student = models.ForeignKey(
        'users.StudentProfile', 
        on_delete=models.CASCADE,
        verbose_name='Студент'
    )
    
    group = models.ForeignKey(
        UserGroup, 
        on_delete=models.CASCADE,
        verbose_name='Группа'
    )
    
    enrolled_date = models.DateField(
        default=timezone.localtime(timezone.now()),
        verbose_name='Дата зачисления в группу'
    )
    
    is_active = models.BooleanField(default=True, verbose_name='Активно')
    
    class Meta:
        verbose_name = 'Зачисление в группу'
        verbose_name_plural = 'Зачисления в группы'
        unique_together = ('student', 'group')
        ordering = ['-enrolled_date']
    
    def str(self):
        return f"{self.student} → {self.group}"