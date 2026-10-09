# mokanta_app/models.py
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.signals import user_logged_in
from django.db import models
from django.dispatch import receiver
from django.utils import timezone


class User(AbstractUser):
    """
    Custom user. AbstractUser already gives us:
        username, password (stored hashed), email, first_name, last_name, ...
    We add:
        date_registered  -> set automatically when the row is created
        last_login_date  -> updated on every successful login (see signal below)
    """
    email = models.EmailField(unique=True)
    date_registered = models.DateTimeField(default=timezone.now)
    last_login_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.username


class PlayerPageLock(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    token = models.UUIDField()
    heartbeat_at = models.DateTimeField()


@receiver(user_logged_in)
def update_last_login_date(sender, user, request, **kwargs):
    """Runs every time login(request, user) succeeds."""
    user.last_login_date = timezone.now()
    user.save(update_fields=["last_login_date"])