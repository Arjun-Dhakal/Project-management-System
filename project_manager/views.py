from django.shortcuts import render,redirect,get_object_or_404
from main.models import UserActivity
from .forms import Taskform,ProjectForm
from main.models import Task,Project,Task_upadate
from django.views.generic import ListView,CreateView,UpdateView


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



def add_task(request):
    if request.method=='POST':
        form=Taskform(request.POST)
        if form.is_valid():
            form.save()
            return redirect('tasklist')
    form=Taskform()
    context={
        'form':form
    }
    return render(request,'admin/taskform.html',context)

def update_task(request, id):
    task = get_object_or_404(Task, id=id)
    form =Taskform(request.POST or None, instance=task)
    if form.is_valid():
        form.save()
        return redirect('tasklist')

    context = {
        'form': form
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
    task_updates=Task_upadate.objects.all()
    return render(request, 'admin/activity_log.html', {
        'task_updates':task_updates
    })
