from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь сайта: покупатель, мастер, менеджер или администратор.

    Роль определяется группой (покупатель — без группы), а не отдельным полем.
    """

    phone = models.CharField("Телефон", max_length=20, blank=True)