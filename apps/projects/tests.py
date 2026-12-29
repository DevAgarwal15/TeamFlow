from django.test import TestCase
from django.core.exceptions import ValidationError

from apps.organizations.models import Organization
from apps.accounts.models import User
from apps.teams.models import Team, TeamMembership
from apps.projects.models import Project, ProjectMembership, ProjectTeam


class ProjectIntegrityTest(TestCase):

    def setUp(self):
        self.org1 = Organization.objects.create(
            name="Org A", email="a@test.com"
        )
        self.org2 = Organization.objects.create(
            name="Org B", email="b@test.com"
        )

        self.user1 = User.objects.create_user(
            username="user1", password="test123",
            organization=self.org1
        )
        self.user2 = User.objects.create_user(
            username="user2", password="test123",
            organization=self.org2
        )

        self.project = Project.objects.create(
            organization=self.org1,
            name="Project A",
            primary_manager=self.user1
        )

        self.team = Team.objects.create(
            organization=self.org2,
            name="Team B"
        )

    def test_project_manager_must_belong_to_same_organization(self):
        project = Project(
            organization=self.org1,
            name="Invalid Project",
            primary_manager=self.user2
        )

        with self.assertRaises(ValidationError):
            project.full_clean()

    def test_user_cannot_join_another_organization_project(self):
        membership = ProjectMembership(
            project=self.project,
            user=self.user2
        )

        with self.assertRaises(ValidationError):
            membership.full_clean()

    def test_project_and_team_must_share_organization(self):
        project_team = ProjectTeam(
            project=self.project,
            team=self.team,
            team_lead=self.user1
        )

        with self.assertRaises(ValidationError):
            project_team.full_clean()

    def test_team_lead_must_belong_to_team(self):
        team = Team.objects.create(
            organization=self.org1,
            name="Team A"
        )

        ProjectMembership.objects.create(
            project=self.project,
            user=self.user1
        )

        project_team = ProjectTeam(
            project=self.project,
            team=team,
            team_lead=self.user1
        )

        with self.assertRaises(ValidationError):
            project_team.full_clean()