from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Farmacist

@receiver(post_save, sender=User)
def create_farmacist_profile(sender, instance, created, **kwargs):
    # Auto-create a Farmacist profile for staff users on User creation.
    if created and instance.is_staff and not hasattr(instance, 'farmacist'):
        Farmacist.objects.create(user=instance)
        # `activ` left as default (False). Manager can activate the pharmacist as needed.
