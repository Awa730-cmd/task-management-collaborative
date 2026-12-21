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


class MemberAddForm(forms.Form):
    identifier = forms.CharField(
        label="Nom d'utilisateur ou e-mail",
        max_length=254,
        widget=forms.TextInput(
            attrs={"placeholder": "ex. fatou ou fatou@exemple.sn"}
        ),
    )

    def __init__(self, *args, task_list=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.task_list = task_list
        self.user_to_add = None

    def clean_identifier(self):
        value = (self.cleaned_data.get("identifier") or "").strip()
        if not value:
            raise forms.ValidationError(
                "Saisissez un nom d'utilisateur ou une adresse e-mail."
            )

        user = User.objects.filter(username__iexact=value).first()
        if user is None and "@" in value:
            user = User.objects.filter(email__iexact=value).first()

        if user is None:
            raise forms.ValidationError(
                "Aucun utilisateur existant ne correspond à cet identifiant."
            )

        if (
            self.task_list is not None
            and self.task_list.memberships.filter(user=user).exists()
        ):
            raise forms.ValidationError(
                "Cet utilisateur est déjà membre de la liste."
            )

        self.user_to_add = user
        return value


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Écrire un commentaire...",
                }
            )
        }

    def clean_body(self):
        body = (self.cleaned_data.get("body") or "").strip()
        if not body:
            raise forms.ValidationError("Le commentaire ne peut pas être vide.")
        return body