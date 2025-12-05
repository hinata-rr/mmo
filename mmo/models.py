from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.core.mail import send_mail
from django.conf import settings
from ckeditor_uploader.fields import RichTextUploadingField

class EmailConfirmation(models.Model):
    """Модель для хранения кодов подтверждения"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    class Meta:
        verbose_name = _('Подтверждение email')
        verbose_name_plural = _('Подтверждения email')

class Category(models.Model):
    """Модель для категорий"""
    CATEGORY_CHOICES = [
        ('TA', _('Танки')),
        ('HI', _('Хилы')),
        ('DD', _('ДД')),
        ('TO', _('Торговцы')),
        ('GI', _('Гилдмастеры')),
        ('KW', _('Квестгиверы')),
        ('KU', _('Кузнецы')),
        ('KO', _('Кожевники')),
        ('ZE', _('Зельевары')),
        ('MA', _('Мастера заклинаний'))
    ]

    name = models.CharField(
        max_length=2,
        choices=CATEGORY_CHOICES,
        unique=True,
        verbose_name=_('Категория')
    )

    class Meta:
        verbose_name = _('Категория')
        verbose_name_plural = _('Категории')

    def __str__(self):
        return self.get_name_display()


class Advertisement(models.Model):
    """Модель для объявлений"""
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('Автор'),
        related_name='advertisements'
    )
    title = models.CharField(max_length=200, verbose_name=_('Заголовок'))
    content = RichTextUploadingField(verbose_name=_('Содержание'))
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        verbose_name=_('Категория')
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Дата создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Дата обновления'))

    class Meta:
        verbose_name = _('Объявление')
        verbose_name_plural = _('Объявления')
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Response(models.Model):
    """Модель для откликовк"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('accepted', 'Принят'),
        ('rejected', 'Отклонен'),
    ]

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('Автор отклика'),
        related_name='responses'
    )
    advertisement = models.ForeignKey(
        Advertisement,
        on_delete=models.CASCADE,
        verbose_name=_('Объявление'),
        related_name='responses'
    )
    content = models.TextField(verbose_name=_('Содержание'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Дата создания'))
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_('Статус')
    )

    class Meta:
        verbose_name = _('Отклик')
        verbose_name_plural = _('Отклики')
        ordering = ['-created_at']
        unique_together = ['author', 'advertisement']

    def __str__(self):
        return f'Отклик от {self.author} на "{self.advertisement.title}"'


class Newsletter(models.Model):
    """Модель для новостных рассылок"""
    title = models.CharField(max_length=200, verbose_name=_('Заголовок'))
    content = models.TextField(verbose_name=_('Содержание'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Дата создания'))
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Дата отправки'))
    is_sent = models.BooleanField(default=False, verbose_name=_('Отправлено'))

    class Meta:
        verbose_name = _('Рассылка')
        verbose_name_plural = _('Рассылки')
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def send_newsletter(self):
        """Метод для отправки рассылки всем пользователям"""
        from django.contrib.auth import get_user_model
        User = get_user_model()

        recipients = User.objects.filter(is_active=True).values_list('email', flat=True)
        recipients = [email for email in recipients if email]  # Фильтруем пустые email

        if recipients:
            send_mail(
                subject=self.title,
                message=self.content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                fail_silently=False,
            )

            self.is_sent = True
            self.sent_at = timezone.now()
            self.save()