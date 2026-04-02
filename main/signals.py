from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from django.utils import timezone
from .models import UserActivity

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    UserActivity.objects.create(
        user=user,
        login_time=timezone.now(),
        activity='Logged In',
        page_name='Login',
        page_url=request.build_absolute_uri()
    )

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    # Update last login activity
    last_activity = UserActivity.objects.filter(user=user, logout_time__isnull=True).last()
    if last_activity:
        last_activity.logout_time = timezone.now()
        last_activity.activity = 'Logged Out'
        last_activity.save()