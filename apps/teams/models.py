from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError

class Team(models.Model):
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.PROTECT,
        related_name='teams'
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class TeamMembership(models.Model):
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='team_memberships'
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['team', 'user'],
                name='unique_team_membership'
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.team}"

    def clean(self):
        if self.team_id and self.user_id:
            if self.team.organization_id != self.user.organization_id:
                raise ValidationError(
                    "User and Team must belong to the same organization."
                )