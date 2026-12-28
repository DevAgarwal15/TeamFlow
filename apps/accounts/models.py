from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        PRIMARY_ADMIN = 'PRIMARY_ADMIN', 'Primary Admin'
        ADMIN = 'ADMIN', 'Admin'
        EMPLOYEE = 'EMPLOYEE', 'Employee'

    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.PROTECT,
        related_name='users',
        null=True,
        blank=True
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYEE
    )

    email = models.EmailField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['organization', 'email'],
                name='unique_email_per_organization'
            )
        ]

    def __str__(self):
        return self.username