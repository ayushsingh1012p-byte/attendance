from django import forms
from .models import Classroom, Student, Attendance
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class SignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']

class ClassroomForm(forms.ModelForm):
    class Meta:
        model = Classroom
        fields = ['name', 'subject', 'teacher']
        widgets = {
            'teacher': forms.HiddenInput(),
        }
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['enrollment_number', 'first_name', 'last_name', 'classroom']

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'date', 'status']
