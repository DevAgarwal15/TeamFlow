from django.test import TestCase
from django.core.exceptions import ValidationError

from apps.organizations.models import Organization
from apps.accounts.models import User
from apps.teams.models import Team, TeamMembership


class TeamMembershipTest(TestCase):

    def setUp(self):
        self.org1 = Organization.objects.create(
            name="Org A", email="a@test.com"
        )
        self.org2 = Organization.objects.create(
            name="Org B", email="b@test.com"
        )

        self.user = User.objects.create_user(
            username="user1",
            password="test123",
            organization=self.org1
        )

        self.team = Team.objects.create(
            organization=self.org2,
            name="Team B"
        )

    def test_user_cannot_join_another_organization_team(self):
        membership = TeamMembership(
            team=self.team,
            user=self.user
        )

        with self.assertRaises(ValidationError):
            membership.full_clean()