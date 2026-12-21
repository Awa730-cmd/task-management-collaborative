from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Comment, Membership, Task, TaskList


class Lot3CollaborationTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="Password123!")
        self.member = User.objects.create_user(
            username="member", email="member@example.com", password="Password123!"
        )
        self.outsider = User.objects.create_user(username="outsider", password="Password123!")

        self.task_list = TaskList.objects.create(name="Projet", owner=self.owner)
        self.task = Task.objects.create(
            task_list=self.task_list,
            title="Tâche 1",
            created_by=self.owner,
            assignee=self.owner,
        )

    def test_non_member_gets_404_on_detail_task_and_delete(self):
        self.client.force_login(self.outsider)
        for url in [
            reverse("list_detail", args=[self.task_list.pk]),
            reverse("task_detail", args=[self.task_list.pk, self.task.pk]),
            reverse("list_delete", args=[self.task_list.pk]),
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 404)

    def test_owner_can_add_member_by_email_without_duplicates(self):
        self.client.force_login(self.owner)
        url = reverse("list_detail", args=[self.task_list.pk])

        res1 = self.client.post(url, {"action": "add_member", "identifier": "member@example.com"})
        self.assertEqual(res1.status_code, 302)
        self.assertTrue(Membership.objects.filter(task_list=self.task_list, user=self.member).exists())

        res2 = self.client.post(url, {"action": "add_member", "identifier": "member"})
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(Membership.objects.filter(task_list=self.task_list, user=self.member).count(), 1)

    def test_remove_member_unassigns_tasks_and_keeps_comments(self):
        Membership.objects.create(task_list=self.task_list, user=self.member)
        self.task.assignee = self.member
        self.task.save()
        Comment.objects.create(task=self.task, author=self.member, body="Note utile")

        self.client.force_login(self.owner)
        url = reverse("list_detail", args=[self.task_list.pk])
        res = self.client.post(url, {"action": "remove_member", "user_id": self.member.pk})
        self.assertEqual(res.status_code, 302)

        self.task.refresh_from_db()
        self.assertIsNone(self.task.assignee)
        self.assertEqual(Comment.objects.filter(task=self.task, author=self.member).count(), 1)
        self.assertFalse(Membership.objects.filter(task_list=self.task_list, user=self.member).exists())

    def test_comment_rejects_whitespace_and_accepts_valid_text(self):
        self.client.force_login(self.owner)
        url = reverse("task_detail", args=[self.task_list.pk, self.task.pk])

        res_empty = self.client.post(url, {"action": "add_comment", "body": "   \n  "})
        self.assertEqual(res_empty.status_code, 200)
        self.assertEqual(Comment.objects.filter(task=self.task).count(), 0)

        res_ok = self.client.post(url, {"action": "add_comment", "body": "Validé"})
        self.assertEqual(res_ok.status_code, 302)
        self.assertEqual(Comment.objects.filter(task=self.task).count(), 1)

    def test_delete_requires_owner_and_post(self):
        url = reverse("list_delete", args=[self.task_list.pk])

        self.client.force_login(self.member)
        Membership.objects.create(task_list=self.task_list, user=self.member)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url).status_code, 403)

        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(url).status_code, 200)
        res_del = self.client.post(url)
        self.assertEqual(res_del.status_code, 302)
        self.assertFalse(TaskList.objects.filter(pk=self.task_list.pk).exists())