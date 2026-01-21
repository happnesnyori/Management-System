# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegisterForm, UserLoginForm, StudentForm
from .models import Student
from django.contrib.auth.models import User

def home(request):
    return render(request, 'home.html')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')

@login_required
def dashboard(request):
    total_students = Student.objects.filter(created_by=request.user).count()
    active_students = Student.objects.filter(created_by=request.user, status='active').count()
    recent_students = Student.objects.filter(created_by=request.user).order_by('-created_at')[:5]
    
    context = {
        'total_students': total_students,
        'active_students': active_students,
        'recent_students': recent_students,
    }
    return render(request, 'dashboard.html', context)

@login_required
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save(commit=False)
            student.created_by = request.user
            student.save()
            messages.success(request, f'Student {student.full_name()} added successfully!')
            return redirect('view_students')
    else:
        form = StudentForm()
    return render(request, 'add_student.html', {'form': form})

@login_required
def edit_student(request, student_id):
    student = get_object_or_404(Student, id=student_id, created_by=request.user)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f'Student {student.full_name()} updated successfully!')
            return redirect('view_students')
    else:
        form = StudentForm(instance=student)
    return render(request, 'edit_student.html', {'form': form, 'student': student})

@login_required
def delete_student(request, student_id):
    student = get_object_or_404(Student, id=student_id, created_by=request.user)
    if request.method == 'POST':
        student_name = student.full_name()
        student.delete()
        messages.success(request, f'Student {student_name} deleted successfully!')
        return redirect('view_students')
    return render(request, 'delete_student.html', {'student': student})

@login_required
def view_students(request):
    students = Student.objects.filter(created_by=request.user).order_by('-created_at')
    return render(request, 'view_students.html', {'students': students})