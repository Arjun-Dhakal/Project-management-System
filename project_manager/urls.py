from django.urls import path
from .views import *

urlpatterns = [
    path('',dash,name='dash'),
    path('tasklist',task_list,name='tasklist'),
    path('taskadd/',create_task,name='taskadd'),
    path('taskupdate/<int:id>/',update_task,name='updatetask'),
    path('taskdelete/<int:id>/',delete_task,name='taskdelete'),
    path('project/',project,name='project'),
    path('add_project',add_project,name='add_project'),
    path('delete_project/<int:id>/',delete_project,name='delete_project'),
    path('update_project/<int:id>/',upadate_project,name='update_project'),
    path('activity/',activity_log,name='user_activity'),
    path('user_task_update',usertaskupdate,name='task_update')
]
