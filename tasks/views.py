from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib.auth.models import User
from datetime import date
from .models import Task

# ------------------- Dashboard -------------------
@login_required
def dashboard(request):
    if request.user.is_superuser:
        tasks = Task.objects.all()
    else:
        tasks = Task.objects.filter(assigned_to=request.user)

    # Filters
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    if query:
        tasks = tasks.filter(title__icontains=query)
    if status_filter:
        tasks = tasks.filter(status=status_filter)

    # Pagination
    paginator = Paginator(tasks.order_by('-created_at'), 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Task counts
    todo_count = tasks.filter(status='To-Do').count()
    inprocess_count = tasks.filter(status='In-Process').count()
    done_count = tasks.filter(status='Done').count()

    context = {
        'tasks': page_obj,
        'query': query,
        'status_filter': status_filter,
        'todo_count': todo_count,
        'inprocess_count': inprocess_count,
        'done_count': done_count,
        'today': date.today(),
    }
    return render(request, 'tasks/dashboard.html', context)

# ------------------- Add Task -------------------
@login_required
def add_task(request):
    users = User.objects.all() if request.user.is_superuser else None

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        status = request.POST.get('status')
        priority = request.POST.get('priority')
        due_date = request.POST.get('due_date')

        if request.user.is_superuser:
            assigned_to_id = request.POST.get('assigned_to')
            assigned_user = User.objects.get(id=assigned_to_id)
        else:
            assigned_user = request.user

        if title and description and status and due_date and priority:
            Task.objects.create(
                title=title,
                description=description,
                status=status,
                priority=priority,
                due_date=due_date,
                assigned_to=assigned_user
            )
            return redirect('dashboard')

    context = {'users': users}
    return render(request, 'tasks/add_task.html', context)

# ------------------- Edit Task -------------------
@login_required
def edit_task(request, task_id):
    if request.user.is_superuser:
        task = get_object_or_404(Task, id=task_id)
    else:
        task = get_object_or_404(Task, id=task_id, assigned_to=request.user)

    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description')
        task.status = request.POST.get('status')
        task.priority = request.POST.get('priority')
        task.due_date = request.POST.get('due_date')
        task.save()
        return redirect('dashboard')

    return render(request, 'tasks/edit_task.html', {'task': task})

# ------------------- Delete Task -------------------
@login_required
def delete_task(request, task_id):
    if request.user.is_superuser:
        task = get_object_or_404(Task, id=task_id)
    else:
        task = get_object_or_404(Task, id=task_id, assigned_to=request.user)

    task.delete()
    return redirect('dashboard')
