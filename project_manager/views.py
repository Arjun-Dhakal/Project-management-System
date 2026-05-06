from django.shortcuts import render,redirect,get_object_or_404
from main.models import UserActivity
from .forms import Taskform,ProjectForm
from main.models import CustomUser,Task,Project,Task_update,TaskAssignee
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model
from django.views.generic import ListView,CreateView,UpdateView

User = get_user_model()
def dash(request):
    task_count=Task.objects.count()
    todo_count=Task.objects.filter(status='to-do').count()
    inprogress_count=Task.objects.filter(status='inprogress').count()
    done_count=Task.objects.filter(status='done').count()
    
    context={
        'task_count':task_count,
        'todo_count':todo_count,
        'inprogress_count':inprogress_count,
        'done_count':done_count
    }
    return render(request,"admin/dashboard.html",context)

def task_list(request):
    task_list=Task.objects.all()
    return render(request,"admin/tasklist.html",{'task_list':task_list})


def create_task(request):
    # Get all users for assignee selection
    users = User.objects.all()

    if request.method == 'POST':
        form = Taskform(request.POST, request.FILES)

        if form.is_valid():
            # Save the task instance
            task = form.save(commit=False)
            
            # Optional: set developer if needed (example: current user)
            # task.developer = request.user
            task.save()

            # Handle multiple assignees
            selected_users = request.POST.getlist('assignees')
            for user_id in selected_users:
                TaskAssignee.objects.get_or_create(
                    task=task,
                    user_id=user_id,
                    defaults={'assigned_by': request.user}
                )

            return redirect('tasklist')  # Redirect to your task list page

    else:
        form = Taskform()

    context = {
        'form': form,
        'users': users,
        'selected_users': []  # empty for create
    }
    return render(request, 'admin/taskform.html', context)

def update_task(request, id):
    task = get_object_or_404(Task, id=id)
    users = User.objects.all()

    form = Taskform(request.POST or None, request.FILES or None, instance=task)

    # 🔥 pre-selected users
    selected_users = [a.user for a in task.task_assignees.all()]

    if request.method == 'POST' and form.is_valid():
        task = form.save()

        selected_ids = request.POST.getlist('assignees')

        # ❌ remove unselected users
        TaskAssignee.objects.filter(task=task).exclude(user__id__in=selected_ids).delete()

        # ✅ add new users
        for user_id in selected_ids:
            TaskAssignee.objects.get_or_create(
                task=task,
                user_id=user_id,
                defaults={'assigned_by': request.user}
            )

        return redirect('tasklist')

    context = {
        'form': form,
        'users': users,
        'selected_users': selected_users
    }
    return render(request, 'admin/taskform.html', context)

def delete_task(request,id):
    task=get_object_or_404(Task,id=id)
    task.delete()
    return redirect('tasklist')

def project(request):
    projects=Project.objects.all()
    return render(request,'admin/project.html',{'projects':projects})

def add_project(request):
    if request.method=='POST':
        form=ProjectForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('project')
    form=ProjectForm()
    context={
        'form':form
    }
    return render(request,'admin/add_project.html',context)

def delete_project(request,id):
    project=get_object_or_404(Project,id=id)
    project.delete()
    return redirect('project')

def upadate_project(request,id):
    project=get_object_or_404(Project,id=id)
    form=ProjectForm(request.POST or None,instance=project)
    if form.is_valid():
        form.save()
        return redirect('project')
    context={
        'form':form
    }

    return render(request,'admin/add_project.html',context)
    

def activity_log(request):
    logs = UserActivity.objects.select_related('user').all().order_by('-last_seen')
    return render(request, 'admin/User_Activity.html', {'logs': logs})

def usertaskupdate(request):
    task_updates=Task_update.objects.all()
    return render(request, 'admin/activity_log.html', {
        'task_updates':task_updates
    })


def assign_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if request.method == "POST":
        selected_users = request.POST.getlist('users')

        # 🔥 Remove old assignments
        TaskAssignee.objects.filter(task=task).exclude(user__id__in=selected_users).delete()

        # 🔥 Add new assignments
        for user_id in selected_users:
            TaskAssignee.objects.get_or_create(
                task=task,
                user_id=user_id,
                defaults={'assigned_by': request.user}
            )

    return redirect('task_list')