from django.core.exceptions import PermissionDenied
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views import generic
from django.views.decorators.http import require_POST
from task_manager.forms import (
    TaskForm,
    WorkerCreationForm,
    TaskSearchForm,
    TaskTypeSearchForm,
    WorkerSearchForm,
    PositionSearchForm,
    WorkerUpdateForm,
)
from task_manager.models import Position, Task, TaskType, Worker, Tag


class TaskOwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        task = self.get_object()
        user = self.request.user
        return user.is_staff or task.assignees.filter(pk=user.pk).exists()


class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class WorkerOwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        return user.is_staff or user.pk == self.get_object().pk


@login_required
def index(request):
    context = {
        "num_tasks": Task.objects.count(),
        "num_uncompleted": Task.objects.filter(is_completed=False).count(),
        "num_workers": Worker.objects.count(),
        "num_positions": Position.objects.count(),
        "num_task_types": TaskType.objects.count(),
    }
    return render(request, "task_manager/index.html", context)


class TaskListView(LoginRequiredMixin, generic.ListView):
    model = Task
    paginate_by = 5

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = TaskSearchForm(
            initial={"name": self.request.GET.get("name", "")}
        )
        return context

    def get_queryset(self):
        queryset = Task.objects.select_related("task_type").prefetch_related(
            "tags"
        )
        form = TaskSearchForm(self.request.GET)
        if form.is_valid():
            queryset = (
                queryset.filter(name__icontains=form.cleaned_data["name"])
            )
        tag = self.request.GET.get("tag")
        if tag:
            queryset = queryset.filter(tags__name=tag)
        return queryset


class TaskDetailView(LoginRequiredMixin, generic.DetailView):
    model = Task


class TaskCreateView(LoginRequiredMixin, generic.CreateView):
    model = Task
    form_class = TaskForm
    success_url = reverse_lazy("task_manager:task-list")


class TaskUpdateView(
    LoginRequiredMixin, TaskOwnerRequiredMixin, generic.UpdateView
):
    model = Task
    form_class = TaskForm
    success_url = reverse_lazy("task_manager:task-list")


class TaskDeleteView(
    LoginRequiredMixin, TaskOwnerRequiredMixin, generic.DeleteView
):
    model = Task
    success_url = reverse_lazy("task_manager:task-list")


class WorkerListView(LoginRequiredMixin, generic.ListView):
    model = Worker
    paginate_by = 5

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = WorkerSearchForm(
            initial={"username": self.request.GET.get("username", "")}
        )
        return context

    def get_queryset(self):
        queryset = Worker.objects.select_related("position")
        form = WorkerSearchForm(self.request.GET)
        if form.is_valid():
            return queryset.filter(
                username__icontains=form.cleaned_data["username"]
            )
        return queryset


class WorkerDetailView(LoginRequiredMixin, generic.DetailView):
    model = Worker

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tasks = list(self.object.tasks.select_related("task_type"))
        context["completed_tasks"] = [t for t in tasks if t.is_completed]
        context["uncompleted_tasks"] = [t for t in tasks if not t.is_completed]
        return context


class WorkerCreationView(
    LoginRequiredMixin, StaffRequiredMixin, generic.CreateView
):
    model = Worker
    form_class = WorkerCreationForm
    success_url = reverse_lazy("task_manager:worker-list")


class WorkerUpdateView(
    LoginRequiredMixin, WorkerOwnerRequiredMixin, generic.UpdateView
):
    model = Worker
    form_class = WorkerUpdateForm
    success_url = reverse_lazy("task_manager:worker-list")


class PositionListView(LoginRequiredMixin, generic.ListView):
    model = Position
    paginate_by = 5

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = PositionSearchForm(
            initial={"name": self.request.GET.get("name", "")}
        )
        return context

    def get_queryset(self):
        queryset = Position.objects.all()
        form = PositionSearchForm(self.request.GET)
        if form.is_valid():
            return queryset.filter(name__icontains=form.cleaned_data["name"])
        return queryset


class TaskTypeListView(LoginRequiredMixin, generic.ListView):
    model = TaskType
    paginate_by = 5

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = TaskTypeSearchForm(
            initial={"name": self.request.GET.get("name", "")}
        )
        return context

    def get_queryset(self):
        queryset = TaskType.objects.all()
        form = TaskTypeSearchForm(self.request.GET)
        if form.is_valid():
            return queryset.filter(name__icontains=form.cleaned_data["name"])
        return queryset


class PositionCreateView(
    LoginRequiredMixin, StaffRequiredMixin, generic.CreateView
):
    model = Position
    fields = "__all__"
    success_url = reverse_lazy("task_manager:position-list")


class PositionUpdateView(
    LoginRequiredMixin, StaffRequiredMixin, generic.UpdateView
):
    model = Position
    fields = "__all__"
    success_url = reverse_lazy("task_manager:position-list")


class PositionDeleteView(
    LoginRequiredMixin, StaffRequiredMixin, generic.DeleteView
):
    model = Position
    success_url = reverse_lazy("task_manager:position-list")


class TaskTypeCreateView(
    LoginRequiredMixin, StaffRequiredMixin, generic.CreateView
):
    model = TaskType
    fields = "__all__"
    success_url = reverse_lazy("task_manager:task-type-list")


class TaskTypeUpdateView(
    LoginRequiredMixin, StaffRequiredMixin, generic.UpdateView
):
    model = TaskType
    fields = "__all__"
    success_url = reverse_lazy("task_manager:task-type-list")


class TaskTypeDeleteView(
    LoginRequiredMixin, StaffRequiredMixin, generic.DeleteView
):
    model = TaskType
    success_url = reverse_lazy("task_manager:task-type-list")


@login_required
@require_POST
def toggle_task_completed(request, pk):
    task = get_object_or_404(Task, pk=pk)
    user = request.user
    if not (user.is_staff or task.assignees.filter(pk=user.pk).exists()):
        raise PermissionDenied
    task.is_completed = not task.is_completed
    task.save(update_fields=["is_completed"])
    return HttpResponseRedirect(reverse("task_manager:task-detail", args=[pk]))

@login_required
@require_POST
def toggle_assign_to_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == "POST":
        if task.assignees.filter(pk=request.user.pk).exists():
            task.assignees.remove(request.user)
        else:
            task.assignees.add(request.user)
    return HttpResponseRedirect(reverse("task_manager:task-detail", args=[pk]))


class WorkerDeleteView(
    LoginRequiredMixin, WorkerOwnerRequiredMixin, generic.DeleteView
):
    model = Worker
    success_url = reverse_lazy("task_manager:worker-list")


class TagListView(LoginRequiredMixin, generic.ListView):
    model = Tag
    paginate_by = 5


class TagCreateView(
    LoginRequiredMixin, StaffRequiredMixin, generic.CreateView
):
    model = Tag
    fields = "__all__"
    success_url = reverse_lazy("task_manager:tag-list")


class TagUpdateView(
    LoginRequiredMixin, StaffRequiredMixin, generic.UpdateView
):
    model = Tag
    fields = "__all__"
    success_url = reverse_lazy("task_manager:tag-list")


class TagDeleteView(
    LoginRequiredMixin, StaffRequiredMixin, generic.DeleteView
):
    model = Tag
    success_url = reverse_lazy("task_manager:tag-list")


class RegisterView(generic.CreateView):
    model = Worker
    form_class = WorkerCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("task_manager:index")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("task_manager:index")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response
