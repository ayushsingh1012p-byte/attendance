from django.utils import timezone
from django.shortcuts import render
from .forms import SignupForm, ClassroomForm, StudentForm, AttendanceForm
from django.contrib.auth import login, authenticate
from django.shortcuts import redirect  
from .models import Classroom, Student, Attendance
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404

def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('create_classroom')  
    else:
        form = SignupForm()
    return render(request, 'signup.html', {'form': form})

@login_required
def create_classroom_view(request):
    if request.method == 'POST':
        form = ClassroomForm(request.POST)
        if form.is_valid():
            classroom = form.save(commit=False)
            classroom.teacher = request.user
            classroom.save()
            
            return redirect('home')
    else:
        form = ClassroomForm(initial={'teacher': request.user})
        
    return render(request, 'createclass.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

@login_required
def home_view(request):
    user = request.user
    classroom = Classroom.objects.all()
    return render(request, 'home.html', {'classrooms': classroom, 'user': user})

@login_required
def classroom_detail_view(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)
    students = classroom.students.order_by('enrollment_number')
    
    if request.method == 'POST':
        date_str = request.POST.get('attendance_date', timezone.now().date())
        
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            
            if status:
                Attendance.objects.update_or_create(
                    student=student,
                    date=date_str,
                    defaults={'status': status}
                )
        return redirect('classroom_detail', pk=pk)

    return render(request, 'classroom.html', {
        'classroom': classroom, 
        'students': students,
        'today': timezone.now().date()
    })

@login_required
def add_student_view(request, pk):
    classroom = Classroom.objects.get(pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save(commit=False)
            student.classroom = classroom
            student.save()
            return redirect('add_student', pk=pk)
    else:
        form = StudentForm(initial={'classroom': classroom})
    return render(request, 'add_student.html', {'form': form, 'classroom': classroom})

@login_required
def get_csv_view(request, pk):
    import csv
    from django.http import HttpResponse
    classroom = get_object_or_404(Classroom, pk=pk)
    students = classroom.students.all()
    classroom_attendance = Attendance.objects.filter(student__in=students)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{classroom.name}_attendance.csv"'

    writer = csv.writer(response)
    writer.writerow(['Student Name', 'Enrollment Number'] + list(classroom_attendance.values_list('date', flat=True).distinct().order_by('date')))

    for student in students:
        attendance_records = Attendance.objects.filter(student=student)
        attendance_dict = {record.date: record.status for record in attendance_records}
        row = [f'{student.first_name} {student.last_name}', student.enrollment_number]
        for date in classroom_attendance.values_list('date', flat=True).distinct().order_by('date'):
            row.append(attendance_dict.get(date, ''))
        writer.writerow(row)

    return response
    
    