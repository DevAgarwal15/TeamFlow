from django.test import TestCase
from django.core.exceptions import ValidationError

from apps.organizations.models import Organization
from apps.accounts.models import User
from apps.projects.models import Project, ProjectMembership
from apps.tasks.models import Task, TaskAssignment


class TaskIntegrityTest(TestCase):

    def setUp(self):
        self.org = Organization.objects.create(
            name="Org A", email="a@test.com"
        )

        self.user1 = User.objects.create_user(
            username="user1",
            email="user1@test.com",
            password="test123",
            organization=self.org
        )

        self.user2 = User.objects.create_user(
            username="user2",
            email="user2@test.com",
            password="test123",
            organization=self.org
        )

        self.project = Project.objects.create(
            organization=self.org,
            name="Project A",
            primary_manager=self.user1
        )

        ProjectMembership.objects.create(
            project=self.project,
            user=self.user1
        )

        self.task = Task.objects.create(
            project=self.project,
            title="Test Task",
            primary_owner=self.user1
        )

    def test_assignee_must_be_project_member(self):
        assignment = TaskAssignment(
            task=self.task,
            user=self.user2
        )

        with self.assertRaises(ValidationError):
            assignment.full_clean()

    def test_primary_owner_must_be_task_assignee(self):
        # Assign the task to user2, not user1.
        TaskAssignment.objects.create(
            task=self.task,
            user=self.user2
        )

        with self.assertRaises(ValidationError):
            self.task.full_clean()