from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Response, EmailConfirmation


@receiver(post_save, sender=Response)
def send_response_notification(sender, instance, created, **kwargs):
    """
    Отправка email уведомления при создании нового отклика
    """
    if created:
        subject = f'Новый отклик на ваше объявление "{instance.advertisement.title}"'
        message = f'''
        Пользователь {instance.author.username} оставил отклик на ваше объявление:

        "{instance.content}"

        Объявление: {instance.advertisement.title}

        Чтобы просмотреть и ответить на отклик, перейдите в раздел "Мои отклики".

        Ссылка: http://127.0.0.1:8000/advertisements/responses/
        '''

        recipient_email = instance.advertisement.author.email

        if recipient_email:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient_email],
                fail_silently=False,
            )


@receiver(post_save, sender=Response)
def send_acceptance_notification(sender, instance, **kwargs):
    """
    Отправка email уведомления при принятии отклика
    """
    if instance.status == 'accepted':
        try:
            old_instance = Response.objects.get(pk=instance.pk)
            if old_instance.status != 'accepted':
                subject = f'Ваш отклик принят на объявление "{instance.advertisement.title}"'
                message = f'''
                Ваш отклик на объявление "{instance.advertisement.title}" был принят автором!

                Поздравляем! Теперь вы можете связаться с автором для дальнейшего обсуждения.

                Содержание вашего отклика:
                "{instance.content}"

                Объявление: {instance.advertisement.title}
                Автор: {instance.advertisement.author.username}
                '''

                recipient_email = instance.author.email

                if recipient_email:
                    send_mail(
                        subject=subject,
                        message=message,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[recipient_email],
                        fail_silently=False,
                    )
        except Response.DoesNotExist:
            pass


@receiver(post_save, sender=EmailConfirmation)
def send_confirmation_email(sender, instance, created, **kwargs):
    """
    Отправка кода подтверждения email при регистрации
    """
    if created and not instance.is_used:
        subject = 'Код подтверждения регистрации'
        message = f'''
        Здравствуйте, {instance.user.username}!

        Ваш код подтверждения для завершения регистрации:

        {instance.code}

        Введите этот 6-значный код на странице подтверждения.

        Если вы не регистрировались на нашем сайте, проигнорируйте это письмо.
        '''

        recipient_email = instance.user.email

        if recipient_email:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient_email],
                fail_silently=False,
            )