from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from users.models import StudentProfile, TeacherProfile


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        """Создает и возвращает пользователя с phone и password"""
        if not email:
            raise ValueError('The Email field must be set')
        
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Создает и возвращает суперпользователя"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)

# Create your models here.
class Organization(models.Model):
    """Образовательное учреждение (школа, вуз)"""
    name = models.CharField(max_length=255, unique=True, verbose_name='Название')
    short_name = models.CharField(max_length=50, blank=True, verbose_name='Короткое название')
    address = models.TextField(blank=True, verbose_name='Адрес')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    email = models.EmailField(blank=True, verbose_name='Email')
    website = models.URLField(blank=True, verbose_name='Сайт')
    
    # Настройки расписания
    first_lesson_time = models.TimeField(default='09:00', verbose_name='Время первого занятия')
    lesson_duration = models.PositiveIntegerField(default=40, verbose_name='Длительность занятия (мин)')
    break_duration = models.PositiveIntegerField(default=15, verbose_name='Длительность перерыва (мин)')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Организация'
        verbose_name_plural = 'Организации'
        ordering = ['name']
    
    def str(self):
        return self.name
    
    
class User(AbstractUser):
    """Кастомная модель пользователя"""
    organization = models.ForeignKey(
        Organization, 
        on_delete=models.SET_NULL, 
        related_name='users',
        verbose_name='Организация',
        null=True,
        blank=True,
    )
    
    ROLE_CHOICES = (
        ('student', ' Студент/Ученик'),
        ('teacher', ' Преподаватель'),
        ('admin', ' Администратор'),
    )
    
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='student',
        verbose_name='Роль'
    )
    email = models.EmailField(verbose_name='Email', unique=True)
    birth_date = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='Аватар')
    
    username = None
        
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    objects = UserManager()
    
    # Методы для удобного доступа к профилям
    @property
    def student_profile(self):
        try:
            return self.student
        except StudentProfile.DoesNotExist:
            return None
    
    @property
    def teacher_profile(self):
        try:
            return self.teacher
        except TeacherProfile.DoesNotExist:
            return None
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['last_name', 'first_name']
    
    def str(self):
        full_name = self.get_full_name() or self.username
        return f"{full_name} ({self.get_role_display()})"
    
    def get_role_display(self):
        return dict(self.ROLE_CHOICES).get(self.role, self.role)