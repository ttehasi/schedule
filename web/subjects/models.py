from django.db import models

# Create your models here.
class Subject(models.Model):
    """Учебный предмет/дисциплина"""
    organization = models.ForeignKey(
        'core.Organization', 
        on_delete=models.CASCADE, 
        related_name='subjects',
        verbose_name='Организация'
    )
    
    name = models.CharField(max_length=200, verbose_name='Название')
    short_name = models.CharField(max_length=50, blank=True, verbose_name='Короткое название')
    code = models.CharField(max_length=50, blank=True, verbose_name='Код дисциплины')
    description = models.TextField(blank=True, verbose_name='Описание')
    
    # Связь ManyToMany с преподавателями через промежуточную модель
    teachers = models.ManyToManyField(
        'core.User', 
        through='SubjectTeacher',
        through_fields=('subject', 'teacher'),
        related_name='subjects_taught',
        verbose_name='Преподаватели'
    )
    
    credits = models.PositiveSmallIntegerField(default=0, verbose_name='Зачетные единицы')
    total_hours = models.PositiveIntegerField(default=0, verbose_name='Общее количество часов')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Предмет'
        verbose_name_plural = 'Предметы'
        unique_together = ('organization', 'name')
        ordering = ['name']
    
    def str(self):
        return f"{self.name} ({self.organization})"



class SubjectTeacher(models.Model):
    """Промежуточная модель: кто какой предмет ведет"""
    subject = models.ForeignKey(
        Subject, 
        on_delete=models.CASCADE,
        related_name='subject_teachers',
        verbose_name='Предмет'
    )
    
    teacher = models.ForeignKey(
        'core.User', 
        on_delete=models.CASCADE,
        related_name='teacher_subjects',
        limit_choices_to={'role': 'teacher'},
        verbose_name='Преподаватель'
    )
    
    is_main = models.BooleanField(default=True, verbose_name='Основной преподаватель')
    teaching_hours = models.PositiveSmallIntegerField(default=0, verbose_name='Часов в неделю')
    date_assigned = models.DateField(auto_now_add=True, verbose_name='Дата назначения')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    
    class Meta:
        verbose_name = 'Преподаватель предмета'
        verbose_name_plural = 'Преподаватели предметов'
        unique_together = ('subject', 'teacher')
        ordering = ['subject', '-is_main', 'teacher__last_name']
    
    def str(self):
        status = "основной" if self.is_main else "ассистент"
        return f"{self.teacher.get_full_name()} - {self.subject.name} ({status})"