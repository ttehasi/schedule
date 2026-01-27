from django.db import models

# Create your models here.
class Replacement(models.Model):
    organization = models.ForeignKey(
        'core.Organization', 
        on_delete=models.CASCADE, 
        related_name='replacements',
        verbose_name='Организация'
    )
    
    date = models.DateField(verbose_name='Дата замены')
    
    REPLACEMENT_TYPE_CHOICES = (
        ('teacher', 'Замена преподавателя'),
        ('classroom', 'Замена аудитории'),
        ('time', 'Изменение времени'),
        ('cancellation', 'Отмена занятия'),
        ('addition', 'Добавление занятия'),
    )
    
    replacement_type = models.CharField(
        max_length=20, 
        choices=REPLACEMENT_TYPE_CHOICES,
        default='teacher',
        verbose_name='Тип замены'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        'core.User', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='created_replacements',
        verbose_name='Кем создана'
    )
    
    comment = models.TextField(blank=True, verbose_name='Комментарий/Причина')
    is_published = models.BooleanField(default=True, verbose_name='Опубликовано')
    

    lessons = models.ManyToManyField(
        'schedule.ScheduledLesson', 
        related_name='replacements',
        verbose_name='Занятия'
    )

    new_teacher = models.ForeignKey(
        'core.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        limit_choices_to={'role': 'teacher'},
        related_name='replacement_for',
        verbose_name='Новый преподаватель'
    )
    
    new_classroom = models.ForeignKey(
        'classrooms.Classroom', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='replacement_for',
        verbose_name='Новая аудитория'
    )
    
    new_start_time = models.TimeField(null=True, blank=True, verbose_name='Новое время начала')
    new_end_time = models.TimeField(null=True, blank=True, verbose_name='Новое время окончания')
    
    class Meta:
        verbose_name = 'Замена/Изменение'
        verbose_name_plural = 'Замены/Изменения'
        ordering = ['-date', '-created_at']
    
    def str(self):
        return f"{self.get_replacement_type_display()} на {self.date}"
    
    def apply_to_lessons(self):

        for lesson in self.lessons.all():
            if self.replacement_type == 'teacher' and self.new_teacher:
                lesson.teacher = self.new_teacher
            elif self.replacement_type == 'classroom' and self.new_classroom:
                lesson.classroom = self.new_classroom
            elif self.replacement_type == 'time' and self.new_start_time:
                lesson.start_time = self.new_start_time
                lesson.end_time = self.new_end_time
            elif self.replacement_type == 'cancellation':
                lesson.is_cancelled = True
                lesson.cancellation_reason = self.comment
            
            lesson.save()
    
    def revert_lessons(self):

        for lesson in self.lessons.all():
            if self.replacement_type == 'cancellation':
                lesson.is_cancelled = False
                lesson.cancellation_reason = ''
                lesson.save()