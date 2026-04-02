from django import forms
from .models import Task,Profile

class TaskForm(forms.ModelForm):
    class Meta:
        model=Task
        fields='__all__'

class ProfileForm(forms.ModelForm):
    class Meta:
        model=Profile
        fields=['name','bio','dob','profile_pic']