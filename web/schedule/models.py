from django.db import models

# Create your models here.
class WeekTemplate(models.Model):
    """Шаблон типовой учебной недели"""
    organization = models.ForeignKey(
        'core.Organization', 
        on_delete=models.CASCADE, 
        related_name='week_templates',
        verbose_name='Организация'
    )
    
    name = models.CharField(max_length=100, verbose_name='Название шаблона')
    user_group = models.ForeignKey(
        'groups.UserGroup', 
        on_delete=models.CASCADE, 
        related_name='week_templates',
        verbose_name='Учебная группа'
    )
    
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    valid_from = models.DateField(null=True, blank=True, verbose_name='Действует с')
    valid_until = models.DateField(null=True, blank=True, verbose_name='Действует до')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Шаблон недели'
        verbose_name_plural = 'Шаблоны недель'
        ordering = ['user_group', '-is_active', 'name']
    
    def str(self):
        return f"{self.name} для {self.user_group}"



class Lesson(models.Model):
    """Занятие в шаблоне недели"""
    week_template = models.ForeignKey(
        WeekTemplate, 
        on_delete=models.CASCADE, 
        related_name='lessons',
        verbose_name='Шаблон недели'
    )
    
    DAYS_OF_WEEK = (
        (1, 'Понедельник'),
        (2, 'Вторник'),
        (3, 'Среда'),
        (4, 'Четверг'),
        (5, 'Пятница'),
        (6, 'Суббота'),
        (7, 'Воскресенье'),
    )
    
    day_of_week = models.PositiveSmallIntegerField(
        choices=DAYS_OF_WEEK,
        verbose_name='День недели'
    )
    
    start_time = models.TimeField(verbose_name='Время начала')
    end_time = models.TimeField(verbose_name='Время окончания')
    
    subject = models.ForeignKey(
        'subjects.Subject', 
        on_delete=models.CASCADE, 
        related_name='template_lessons',
        verbose_name='Предмет'
    )
    
    teacher = models.ForeignKey(
        'core.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        limit_choices_to={'role': 'teacher'},
        verbose_name='Преподаватель'
    )
    
    classroom = models.ForeignKey(
        'classrooms.Classroom', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name='Аудитория'
    )
    
    order_number = models.PositiveSmallIntegerField(
        default=1,
        verbose_name='Порядковый номер'
    )
    
    LESSON_TYPE_CHOICES = (
        ('lecture', 'Лекция'),
        ('practice', 'Практика'),
        ('lab', 'Лабораторная работа'),
        ('seminar', 'Семинар'),
        ('exam', 'Экзамен'),
        ('test', 'Зачет'),
        ('consultation', 'Консультация'),
    )
    
    lesson_type = models.CharField(
        max_length=20, 
        choices=LESSON_TYPE_CHOICES, 
        default='lecture',
        verbose_name='Тип занятия'
    )
    
    repeat_every = models.PositiveSmallIntegerField(
        default=1,
        verbose_name='Повторять каждые (недель)'
    )
    
    start_repeat = models.DateField(
        null=True, 
        blank=True,
        verbose_name='Начать повторение с'
    )
    
    notes = models.TextField(blank=True, verbose_name='Примечания')
    
    class Meta:
        verbose_name = 'Занятие (шаблон)'
        verbose_name_plural = 'Занятия (шаблоны)'
        ordering = ['week_template', 'day_of_week', 'start_time']
    
    def str(self):
        day = self.get_day_of_week_display()
        return f"{self.subject.name} - {day} {self.start_time}"
    
class ScheduledLesson(models.Model):
    organization = models.ForeignKey(
        'core.Organization', 
        on_delete=models.CASCADE, 
        related_name='scheduled_lessons',
        verbose_name='Организация'
    )
    
    date = models.DateField(verbose_name='Дата проведения')
    
    base_lesson = models.ForeignKey(
        Lesson, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='schedule_instances',
        verbose_name='Базовое занятие (из шаблона)'
    )
    
    user_group = models.ForeignKey(
        'groups.UserGroup', 
        on_delete=models.CASCADE, 
        related_name='scheduled_lessons',
        verbose_name='Учебная группа'
    )
    
    start_time = models.TimeField(verbose_name='Время начала')
    end_time = models.TimeField(verbose_name='Время окончания')
    
    subject = models.ForeignKey(
        'subjects.Subject', 
        on_delete=models.CASCADE, 
        related_name='scheduled_lessons',
        verbose_name='Предмет'
    )
    
    teacher = models.ForeignKey(
        'core.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        limit_choices_to={'role': 'teacher'},
        verbose_name='Преподаватель'
    )
    
    classroom = models.ForeignKey(
        'classrooms.Classroom', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name='Аудитория'
    )
    
    lesson_type = models.CharField(
        max_length=20, 
        choices=Lesson.LESSON_TYPE_CHOICES, 
        default='lecture',
        verbose_name='Тип занятия'
    )
    
    is_cancelled = models.BooleanField(default=False, verbose_name='Отменено')
    cancellation_reason = models.TextField(blank=True, verbose_name='Причина отмены')
    
    homework = models.TextField(blank=True, verbose_name='Домашнее задание')
    homework_deadline = models.DateTimeField(
        null=True, 
        blank=True,
        verbose_name='Срок сдачи ДЗ'
    )
    
    materials = models.JSONField(
        default=list, 
        blank=True,
        verbose_name='Материалы занятия'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Запланированное занятие'
        verbose_name_plural = 'Запланированные занятия'
        ordering = ['date', 'start_time']
        unique_together = ('date', 'user_group', 'start_time')
        indexes = [
            models.Index(fields=['date', 'user_group']),
            models.Index(fields=['date', 'teacher']),
            models.Index(fields=['is_cancelled']),
        ]
    
    def str(self):
        status = " (ОТМЕНЕНО)" if self.is_cancelled else ""
        return f"{self.subject.name} для {self.user_group} на {self.date} {self.start_time}{status}"
    
    @property
    def is_past(self):

        from django.utils import timezone
        lesson_datetime = timezone.make_aware(
            timezone.datetime.combine(self.date, self.start_time)
        )
        return lesson_datetime < timezone.localtime(timezone.now())