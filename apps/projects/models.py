from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class Project(models.Model):
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.PROTECT,
        related_name='projects'
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    primary_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='managed_projects'
    )
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def clean(self):
        if self.organization_id and self.primary_manager_id:
            if self.organization_id != self.primary_manager.organization_id:
                raise ValidationError({
                    'primary_manager':
                        'Project Manager must belong to the same organization.'
                })


class ProjectMembership(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='project_memberships'
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['project', 'user'],
                name='unique_project_membership'
            )
        ]

    def clean(self):
        if self.project_id and self.user_id:
            if self.project.organization_id != self.user.organization_id:
                raise ValidationError(
                    "User and Project must belong to the same organization."
                )


class ProjectTeam(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='project_teams'
    )
    team = models.ForeignKey(
        'teams.Team',
        on_delete=models.PROTECT,
        related_name='team_projects'
    )
    team_lead = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='led_project_teams'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['project', 'team'],
                name='unique_project_team'
            )
        ]

    def __str__(self):
        return f"{self.project} - {self.team}"

    def clean(self):
        if not (self.project_id and self.team_id and self.team_lead_id):
            return

        if self.project.organization_id != self.team.organization_id:
            raise ValidationError(
                "Project and Team must belong to the same organization."
            )

        if not self.team.memberships.filter(user_id=self.team_lead_id).exists():
            raise ValidationError(
                "Team Lead must be a member of the assigned Team."
            )

        if not self.project.memberships.filter(user_id=self.team_lead_id).exists():
            raise ValidationError(
                "Team Lead must be a member of the Project."
            )

    