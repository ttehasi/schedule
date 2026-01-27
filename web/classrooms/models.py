from django.db import models

# Create your models here.
class Classroom(models.Model):
    """Учебная аудитория/кабинет"""
    organization = models.ForeignKey(
        'core.Organization', 
        on_delete=models.CASCADE, 
        related_name='classrooms',
        verbose_name='Организация'
    )
    
    name = models.CharField(max_length=50, verbose_name='Название')
    building = models.CharField(max_length=50, blank=True, verbose_name='Корпус')
    floor = models.SmallIntegerField(null=True, blank=True, verbose_name='Этаж')
    capacity = models.PositiveIntegerField(null=True, blank=True, verbose_name='Вместимость')
    equipment = models.JSONField(default=dict, blank=True, verbose_name='Оборудование')
    is_online = models.BooleanField(default=False, verbose_name='Онлайн-аудитория')
    online_link = models.URLField(blank=True, verbose_name='Ссылка для онлайн-занятия')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Аудитория'
        verbose_name_plural = 'Аудитории'
        unique_together = ('organization', 'name')
        ordering = ['building', 'name']
    
    def str(self):
        building_info = f" ({self.building})" if self.building else ""
        return f"{self.name}{building_info} ({self.organization})"