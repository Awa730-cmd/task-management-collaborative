from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SignUpForm, TaskForm, TaskListForm
from .models import Task, TaskList


def get_authorized_list(user, list_id):
    return get_object_or_404(
        TaskList.objects.filter(memberships__user=user).select_related("owner"),
        pk=list_id,
    )


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard_view(request):
    lists_qs = (
        TaskList.objects.filter(memberships__user=request.user)
        .select_related("owner")
        .annotate(
            member_count=Count("memberships", distinct=True),
            total_tasks=Count("tasks", distinct=True),
            done_tasks=Count(
                "tasks", filter=Q(tasks__status=Task.Status.DONE), distinct=True
            ),
        )
        .order_by("-updated_at")
    )

    task_lists = []
    for item in lists_qs:
        total = item.total_tasks
        done = item.done_tasks
        task_lists.append(
            {
                "obj": item,
                "member_count": item.member_count,
                "done_tasks": done,
                "total_tasks": total,
                "progress_label": f"{done} sur {total}" if total > 0 else "0 sur 0",
            }
        )

    assigned_tasks = (
        Task.objects.filter(
            assignee=request.user, task_list__memberships__user=request.user
        )
        .select_related("task_list", "assignee")
        .order_by("due_at", "-updated_at")
    )

    return render(
        request,
        "tasks/dashboard.html",
        {
            "task_lists": task_lists,
            "assigned_tasks": assigned_tasks,
        },
    )


@login_required
def list_create_view(request):
    if request.method == "POST":
        form = TaskListForm(request.POST)
        if form.is_valid():
            task_list = form.save(commit=False)
            task_list.owner = request.user
            task_list.save()
            return redirect("list_detail", list_id=task_list.pk)
    else:
        form = TaskListForm()
    return render(request, "tasks/list_form.html", {"form": form})


@login_required
def list_detail_view(request, list_id):
    task_list = get_authorized_list(request.user, list_id)
    is_owner = task_list.owner_id == request.user.id

    edit_form = TaskListForm(instance=task_list) if is_owner else None
    task_form = TaskForm(task_list=task_list)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "edit_list":
            if not is_owner:
                return redirect("list_detail", list_id=task_list.pk)
            edit_form = TaskListForm(request.POST, instance=task_list)
            if edit_form.is_valid():
                edit_form.save()
                return redirect("list_detail", list_id=task_list.pk)
        elif action == "create_task":
            task_form = TaskForm(request.POST, task_list=task_list)
            if task_form.is_valid():
                new_task = task_form.save(commit=False)
                new_task.task_list = task_list
                new_task.created_by = request.user
                new_task.save()
                return redirect("list_detail", list_id=task_list.pk)

    tasks = task_list.tasks.select_related("assignee").order_by("created_at")
    memberships = task_list.memberships.select_related("user").order_by("joined_at")

    total_tasks = tasks.count()
    done_tasks = tasks.filter(status=Task.Status.DONE).count()
    progress_label = f"{done_tasks} sur {total_tasks}" if total_tasks > 0 else "0 sur 0"

    return render(
        request,
        "tasks/list_detail.html",
        {
            "task_list": task_list,
            "is_owner": is_owner,
            "edit_form": edit_form,
            "task_form": task_form,
            "tasks": tasks,
            "memberships": memberships,
            "progress_label": progress_label,
        },
    )


@login_required
def task_detail_view(request, list_id, task_id):
    task_list = get_authorized_list(request.user, list_id)
    task = get_object_or_404(
        Task.objects.select_related("task_list", "assignee", "created_by"),
        pk=task_id,
        task_list=task_list,
    )

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task, task_list=task_list)
        if form.is_valid():
            form.save()
            return redirect("task_detail", list_id=task_list.pk, task_id=task.pk)
    else:
        form = TaskForm(instance=task, task_list=task_list)

    comments = task.comments.select_related("author").all()

    return render(
        request,
        "tasks/task_detail.html",
        {
            "task_list": task_list,
            "task": task,
            "form": form,
            "comments": comments,
        },
    )