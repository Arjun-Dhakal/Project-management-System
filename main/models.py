from django.db import models
from django_ckeditor_5.fields import CKEditor5Field
from django.utils import timezone
from django.conf import settings
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICE=[
        ('Admin','Admin'),
        ('Developer','Developer'),
        ('Project_Manager','Project_Manager')
    ]
    role=models.CharField(max_length=250,choices=ROLE_CHOICE)

    def __str__(self):
        return f"{self.username} ({self.role})"
      
# class UserSection(models.Model):
#     user=models.ForeignKey(CustomUser,on_delete=models.CASCADE)
#     login_time=models.DateTimeField()
#     logout_time=models.DateTimeField(null=True,blank=True)
#     last_seen=models.DateTimeField(null=True,blank=True)
#     session_duration=models.DurationField(null=True,blank=True)

#     def __str__(self):
#         return f"{self.user} | {self.login_time}"


class UserActivity(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='activities')
    login_time = models.DateTimeField(null=True, blank=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    last_seen = models.DateTimeField(null=True, blank=True)
    session_duration = models.DurationField(null=True, blank=True)
    activity = models.CharField(max_length=255, blank=True)  # e.g., "Logged In", "Visited Page"
    page_name = models.CharField(max_length=255, blank=True,null=True)
    page_url = models.URLField(max_length=500, blank=True)

    def save(self, *args, **kwargs):
        if self.logout_time and self.login_time:
            self.session_duration = self.logout_time - self.login_time
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.activity} - {self.page_name}"

    

class Project(models.Model):
    name=models.CharField(blank=True)
    description = CKEditor5Field('Text', config_name='default', null=True, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
   
class Task(models.Model):
    STATUS_CHOICES = [
        ('to-do','TO-DO'),
        ('inprogress','In-progress'),
        ('done','Done')
    ]
    project=models.ForeignKey("Project", on_delete=models.CASCADE,null=True)
    title=models.CharField(max_length=250)
    description =CKEditor5Field( config_name='default',null=True,blank=True)
    status=models.CharField(max_length=250,choices=STATUS_CHOICES)
    developer=models.ForeignKey("CustomUser",on_delete=models.CASCADE)
    resource_link = models.URLField(blank=True, null=True)
    pdf_file = models.FileField(upload_to='pdfs/',blank=True, null=True)
    due_date=models.DateField(default=timezone.now)
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tasks')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    def __str__(self):
        return self.title
    

    def save(self, *args, **kwargs):
        # Automatically set completed_at when status is 'done'
        if self.status == 'done' and not self.completed_at:
            self.completed_at = timezone.now()
        # Optional: reset completed_at if task is moved back
        elif self.status != 'done' and self.completed_at:
            self.completed_at = None
        super().save(*args, **kwargs)
    
class Notification(models.Model):
    user=models.ForeignKey('CustomUser',on_delete=models.CASCADE)
    message=models.CharField(max_length=250)
    is_read=models.BooleanField(default=False)
    craeated_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message

class Profile(models.Model):
    user=models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    name=models.CharField(max_length=250)
    bio=models.CharField(max_length=250)
    dob=models.DateField(null=True)
    profile_pic=models.ImageField(upload_to="profile_pic/")

    def __str__(self):
        return self.name

class Task_update(models.Model):
    task=models.ForeignKey(Task,on_delete=models.CASCADE)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE) 
    comment=CKEditor5Field('Text', config_name='default',null=True,blank=True)
    description = CKEditor5Field(config_name='default',null=True,blank=True)
    file = models.FileField(upload_to='task_files/', null=True, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.comment

class TaskAssignee(models.Model):
    """
    Intermediate model to support multiple assignees with extra info
    """
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='task_assignees'
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='task_assignees'
    )
    
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='task_assignments_created'
    )
    
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['task', 'user'],
                name='unique_task_user'
            )
        ]
        verbose_name = 'Task Assignee'
        verbose_name_plural = 'Task Assignees'

    def __str__(self):
        name = self.user.get_full_name() or self.user.username
        return f"{self.task.title} - {name}"