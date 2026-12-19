from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Comment, Task, TaskList


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Adresse e-mail")

    class Meta:
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").lower()
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return email


class TaskListForm(forms.ModelForm):
    class Meta:
        model = TaskList
        fields = ["name", "description"]


class TaskForm(forms.ModelForm):
    due_at = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        label="Échéance",
    )

    class Meta:
        model = Task
        fields = ["title", "description", "status", "assignee", "due_at"]

    def __init__(self, *args, **kwargs):
        task_list = kwargs.pop("task_list", None)
        super().__init__(*args, **kwargs)
        if task_list is not None and "assignee" in self.fields:
            self.fields["assignee"].queryset = (
                User.objects.filter(list_memberships__task_list=task_list)
                .distinct()
                .order_by("username")
            )


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]