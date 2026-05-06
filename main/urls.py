from django.urls import path
from .views import *


urlpatterns = [
    path('index/',index,name="index"),
    path('register/',register,name='register'),
    path('login/',log_in,name='login'),
    path('task_list/',task_list,name='task_list'),
    # path('tasks/<int:id>/',task_detail, name='task_detail'),
    path('update-task-status/<int:task_id>/',update_task_status, name='update_task_status'),
    path('logout/',logout,name='logout'),
    path('home/',home,name='home'),
    path('task/',task,name='task'),
    path('calendar/',calendar,name='calendar'),
    path('activity/',activity,name='activity'),
    path('profile/',profile,name="profile"),
    path('profile_update',upadate_profile,name="update_profile"),
    path('task/<int:task_id>/', task_detail_view, name='task_detail'),
    # path("forget_passowrd",forget_password,name='forget_password')
      # Forgot password
    path('forgot-password/', forgot_password, name='forgot_password'),
    path('reset-password/<str:token>/', reset_password, name='reset_password'),

    # # Email sent
    # path('password-reset/done/', CustomPasswordResetDoneView.as_view(), name='password_reset_done'),

    # # Reset link
    # path('reset/<uidb64>/<token>/', CustomPasswordrResetConformView.as_view(), name='password_reset_confirm'),

    # # Reset success
    # path('reset-complete/', CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),

    path('',landing,name='landing')
]
