from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import get_user_model
import json
import random
from django.http import JsonResponse
from .forms import TaskForm,ProfileForm
from .models import CustomUser,Task,Project,Profile,Task_upadate
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from django.core.mail import send_mail
import uuid
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.hashers import make_password
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)

User = get_user_model()

# Create your views here.
def index(request):
    todo_tasks=Task.objects.filter(developer=request.user,status='to-do')
    inprogresss=Task.objects.filter(developer=request.user,status='in-progress')
    done=Task.objects.filter(developer=request.user,status='done')
    
    context={
        'todo_tasks':todo_tasks,
        'inprogresss':inprogresss,
        'done':done,
        
    }
    return render(request,'core/index.html',context)

def task_detail(request, id):
    task=get_object_or_404(Task, id=id, developer=request.user)
    context = {
        'task': task
    }
    return render(request, 'core/taskcard.html', context)

def task_list(request):
    tasks = Task.objects.filter(developer=request.user,status='to-do').order_by('id')
    return render(request, 'core/taskcard.html', {'tasks': tasks})


# =====================================================================================

def log_in(request):

    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']

        user_obj = CustomUser.objects.filter(email=email).first()

        if not user_obj:
            messages.error(request, "Email does not exist")
            return redirect('login')

        user = authenticate(request, username=user_obj.username, password=password)

        if user is None:
            messages.error(request, "Password invalid")
            return redirect('login')

        login(request, user)
        

        # Redirect after login
        if user.role == 'Project_Manager':
            return redirect('dash')

        elif user.role == 'Developer':
            return redirect('home')

        return redirect('index')

    return render(request, "core/login.html")

def register(request):
    if request.method=='POST':
        username=request.POST.get('user_name')
        email=request.POST.get('email')
        password=request.POST.get('password')
        password2=request.POST.get('password2')
        role = request.POST.get('role')

        if password!=password2:
            messages.error(request,"password doesnt match")
            return redirect("register")
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request,"email already register")
            return redirect('register')
        CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role
        )
        print(role)
        messages.success(request,"Account created sucessfully")
        return redirect('login') 
    return render(request,'core/register.html')


def logout(request):
    messages.success(request,"You are logout ")
    return redirect('login')


# def forget_password(request):
#     if request.method=='POST':
#         email = request.POST.get('email')
#         try:
#             user = User.objects.get(email=email)
#             new_password=

#             user.set_password(new_password)
#             user.save()

#             send_mail(
#                 'Your New Password',
#                 f'Your new password is: {new_password}',
#                 'your_email@gmail.com',
#                 [email],
#                 fail_silently=False,
#             )
        

#             messages.success(request, "New password sent to your email.")
#             return redirect('login')

#         except User.DoesNotExist:
#             messages.error(request, "Email not found")
#     return render(request,'core/forget_password.html')


PASSWORD_RESET_TOKENS = {} 

def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get('email')

        try:
            # ✅ First get the user
            user = CustomUser.objects.get(email=email)

            # ✅ Generate a unique token
            token = str(uuid.uuid4())
            PASSWORD_RESET_TOKENS[token] = {
                'email': email,
                'expires': timezone.now() + timedelta(minutes=10)
            }

            # ✅ Build reset link
            reset_link = request.build_absolute_uri(f"/reset-password/{token}/")
            # ✅ Now define your HTML message
            
            html_message = f'''
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #eee; border-radius: 10px; background-color: #f9f9f9;">
                    <div style="text-align: center; margin-bottom: 20px;">
                        <h2 style="color: #0d6efd;">Password Reset Request</h2>
                    </div>
                    <div style="background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                        <p>Hello {user.username},</p>
                        <p>We received a request to reset your password. Click the button below to create a new password:</p>
                        <div style="text-align: center; margin: 20px 0;">
                            <a href="{reset_link}" style="background-color: #0d6efd; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">Reset Password</a>
                        </div>
                        <p>If you didn't request this, you can safely ignore this email. The link will expire in 24 hours.</p>
                        <hr style="border-top: 1px solid #eee; margin: 20px 0;">
                        <p style="color: #666; font-size: 12px; text-align: center;">
                            This is an automated message, please do not reply.
                        </p>
                    </div>
                </div>
            '''

            # ✅ Send email
            send_mail(
                'Reset Your Password',
                f'Click this link to reset your password: {reset_link}',
                'your_email@gmail.com',
                [email],
                fail_silently=False,
                html_message=html_message,
            )

            messages.success(request, "Reset link sent to your email!")
            return redirect('forgot_password')

        except CustomUser.DoesNotExist:
            messages.error(request, "Email not found")
            return redirect('forgot_password')

    return render(request, 'auth/forget.html')



def reset_password(request, token):
    data = PASSWORD_RESET_TOKENS.get(token)

    # ❌ Token not found
    if not data:
        return render(request, 'auth/error.html', {'msg': 'Invalid reset link'})

    # ❌ Token expired
    if data['expires'] < timezone.now():
        del PASSWORD_RESET_TOKENS[token]
        return render(request, 'auth/error.html', {'msg': 'Link expired'})

    # ✅ Get user
    user = CustomUser.objects.get(email=data['email'])

    if request.method == "POST":
        print("RESET VIEW HIT")
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')
        print("PASSWORD:", password)
        print("CONFIRM:", confirm) 

        # ❌ Password mismatch
        if password != confirm:
            messages.error(request, "Passwords do not match")
            return render(request, 'auth/reset_form.html')

        # ✅ Update password
        user.set_password(password)
        user.save()
        # ✅ Delete token after use
        del PASSWORD_RESET_TOKENS[token]

        messages.success(request, "Password reset successful!")
        return redirect('login')

    return render(request, 'auth/reset_form.html')

# class CustomPasswordResetView(PasswordResetView):
#     templates='auth/forget.html'
#     success_url = '/password-reset/done/'

# class CustomPasswordResetDoneView(PasswordResetDoneView):
#     templates='auth/reset_sent.html'

# class CustomPasswordrResetConformView(PasswordResetConfirmView):
#     templates='auth/reset_form.html'
#     sucess_url='/reset-complet/'

# class CustomPasswordResetCompleteView(PasswordResetCompleteView):
#     templates='auth/reset_done.html'


# ===============================================================================================
def update_task_status(request, task_id):
    if request.method == "POST":
        data = json.loads(request.body)
        status = data.get("status")
        task = get_object_or_404(Task, id=task_id)
        task.status = status
        task.save()

        return JsonResponse({"success": True})


# def task_list(request):
#     task=Task.objects.all()
#     context={
#         'task':task
#     }
#     return render(request,'dashboard.html',context)

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

def assign_task(request):
    task = Task.objects.create(...)

    channel_layer = get_channel_layer()

    async_to_sync(channel_layer.group_send)(
        f"user_{task.developer.id}",
        {
            "type": "send_notification",
            "message": f"New task assigned: {task.title}",
        }
    )

def home(request):
    task=Task.objects.filter(developer=request.user,status='to-do')
    todo_count=Task.objects.filter(developer=request.user,status='to-do').count()
    progress_count=Task.objects.filter(developer=request.user,status='in-progress').count()
    done_count=Task.objects.filter(developer=request.user,status='done').count()
    done_task=Task.objects.filter(developer=request.user,status='done')
    project=Project.objects.all()
    context={
        'task':task,
        'todo_count':todo_count,
        'progress_count':progress_count,
        'done_count':done_count,
        'project':project,
        'done_task':done_task
    }
    return render(request,'core/home.html',context)

def task(request):
    todo_tasks=Task.objects.filter(developer=request.user,status='to-do')
    inprogresss=Task.objects.filter(developer=request.user,status='in-progress')
    done=Task.objects.filter(developer=request.user,status='done')
    context={
        'todo_tasks':todo_tasks,
        'inprogresss':inprogresss,
        'done':done
    }
    return render (request,'core/task.html',context)

def calendar(request):
    return render(request,'core/calendar.html')



def activity(request):
    inprogress=Task.objects.filter(developer=request.user,status='in-progress')
    context={
        'inprogress':inprogress
    }
    return render(request,'core/user_activity.html',context)



def profile(request):
    return render(request,"core/profile.html")

def upadate_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method=='POST':
        form=ProfileForm(request.POST,request.FILES,instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
            form = ProfileForm(instance=profile)
    context = {
        'form': form,
        'user': request.user,
        'profile': profile,
        
    }
    return render(request,'core/update_profile.html',context)

    
def task_detail_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    updates = task.task_upadate_set.all().order_by('-created_at') # get all updates for this task

    if request.method == 'POST':
        # status = request.POST.get('status')
        description = request.POST.get('description')
        comment = request.POST.get('comment')
        file = request.FILES.get('file')

        # Save the update
        Task_upadate.objects.create(
            task=task,
            user=request.user,
            description=description,
            comment=comment,
            file=file,
           
        )

        # Optional: update task status
        # task.status = status
        task.save()

        return redirect('task_detail', task_id=task.id)  # reload page after saving

    context = {
        'task': task,
        'updates': updates
    }
    return render(request, 'core/taskcard.html', context)

