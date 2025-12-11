from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import ParolaTemporara
import secrets

@receiver(post_save, sender=User)
def trimite_parola_temporara(sender, instance, created, **kwargs):
    if created and not ParolaTemporara.objects.filter(user=instance).exists():
        random_pass = secrets.token_urlsafe(8)
        instance.set_password(random_pass)
        instance.save()

        ParolaTemporara.objects.create(user=instance, parola_generata=random_pass)

        send_mail(
            subject='Parola ta temporară - FarmacieApp',
            message=f'Bun venit, {instance.username}!\n\nParola ta temporară este: {random_pass}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[instance.email],
            fail_silently=False,
        )
