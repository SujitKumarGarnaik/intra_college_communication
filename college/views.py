from django.shortcuts import render, redirect, reverse, get_object_or_404
from django.http import HttpResponseRedirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from django.contrib.auth.views import LogoutView
from . import forms, models
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .models import Teacher, Student, Attendance
from college.models import Notice
from .models import Fee
from .forms import NoticeForm ,DateForm,ContactForm
from .models import StudentFee 
from .forms import (
    AdminSignupForm, AdminLoginForm, ExtraAdminForm,
    TeacherUserForm, TeacherExtraForm,TeacherUserUpdateForm,
    StudentUserForm, StudentExtraForm,StudentUserUpdateForm,
    TeacherLoginForm, StudentLoginForm
)
from django.contrib.auth import logout
from django.http import HttpResponseForbidden
from django.db.models import Sum


def custom_logout_view(request):
    if request.method == 'GET':
        logout(request)
        return redirect('home') 
    return HttpResponseForbidden("Invalid request method")


# Home Page
def home_view(request):
    if request.user.is_authenticated:
        return redirect('afterlogin')
    return render(request, 'college/index.html')

#ABOUT US VIEW
def aboutus_view(request):
    return render(request, 'college/aboutus.html')

# CONTCAT US VIEW 

def contact_us(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            # You can handle saving or sending email here
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']

            # For now, just show a success message
            messages.success(request, "Your message has been sent successfully!")
            return redirect('contactus')
    else:
        form = ContactForm()

    return render(request, 'college/contactus.html', {'form': form})

# Role Selection Views
def adminclick_view(request):
    if request.user.is_authenticated:
        return redirect('afterlogin')
    return render(request, 'college/adminclick.html')

def teacherclick_view(request):
    if request.user.is_authenticated:
        return redirect('afterlogin')
    return render(request, 'college/teacherclick.html')

def studentclick_view(request):
    if request.user.is_authenticated:
        return redirect('afterlogin')
    return render(request, 'college/studentclick.html')

# User Role Checks
def is_admin(user):
    return user.groups.filter(name='ADMIN').exists()

def is_teacher(user):
    return user.groups.filter(name='TEACHER').exists()

def is_student(user):
    return user.groups.filter(name='STUDENT').exists()


# After Login Redirection
@login_required
def afterlogin_view(request):
    if is_admin(request.user):
        return redirect('admin_dashboard')
    elif is_teacher(request.user):
        approval = models.TeacherExtra.objects.filter(user_id=request.user.id, status=True)
        if approval.exists():
            return redirect('teacher_dashboard')
        else:
            return render(request, 'college/teacher_wait_for_approval.html')
    elif is_student(request.user):
        approval = models.StudentExtra.objects.filter(user_id=request.user.id, status=True)
        if approval.exists():
            return redirect('student_dashboard')
        else:
            return render(request, 'college/student_wait_for_approval.html')
    else:
        return HttpResponse("Unknown user role. Please contact admin.")
    
    

# ADMIN RELATED VIEWS ***********************************************************************************************************************
# Admin Signup
def admin_signup_view(request):
    form = forms.AdminSignupForm()
    if request.method == 'POST':
        form = forms.AdminSignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            admin_group, created = Group.objects.get_or_create(name='ADMIN')
            admin_group.user_set.add(user)

            messages.success(request, "Admin account created successfully! You can now log in.")

            return redirect('adminlogin') 

    return render(request, 'college/adminsignup.html', {'form': form})


def admin_login_view(request):
    if request.method == 'POST':
        form = forms.AdminLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                if user.groups.filter(name='ADMIN').exists():
                    login(request, user)
                    return redirect('admin_dashboard')  
                else:
                    messages.error(request, 'You are not authorized to access the admin dashboard.')
                    return redirect('adminlogin') 
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = forms.AdminLoginForm()
    
    return render(request, 'college/adminlogin.html', {'form': form})




@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_dashboard_view(request):
    faculty_count = Teacher.objects.filter(status=True).count()
    pending_faculty_count = Teacher.objects.filter(status=False).count()

    student_count = Student.objects.filter(status=True).count()
    pending_student_count = Student.objects.filter(status=False).count()

    teacher_salary = Teacher.objects.filter(status=True).aggregate(Sum('salary'))
    pending_teacher_salary = Teacher.objects.filter(status=False).aggregate(Sum('salary'))

    student_fee = Student.objects.filter(status=True).aggregate(Sum('fee'))
    pending_student_fee = Student.objects.filter(status=False).aggregate(Sum('fee'))

    announcements = Notice.objects.order_by('-created_at')

    context = {
        'faculty_count': faculty_count,
        'pending_faculty_count': pending_faculty_count,
        'student_count': student_count,
        'pending_student_count': pending_student_count,
        'teacher_salary': teacher_salary['salary__sum'] or 0,
        'pending_teacher_salary': pending_teacher_salary['salary__sum'] or 0,
        'student_fee': student_fee['fee__sum'] or 0,
        'pending_student_fee': pending_student_fee['fee__sum'] or 0,
        'notice': announcements
    }

    return render(request, 'college/admin_dashboard.html', context)



# ADMIN ALL TEACHER VIEW *****************************************************************************************************************************
@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_teacher(request):
    teachers = Teacher.objects.all()
    return render(request,'college/admin_teacher.html', {'teachers': teachers})


@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_teacher(request):
    teachers = Teacher.objects.all()  
    context = {
        'teachers': teachers,
    }
    return render(request, 'college/admin_view_teacher.html', context)



@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_add_teacher_view(request):
    
    user_form = TeacherUserForm()
    extra_form = TeacherExtraForm()
    
    if request.method == 'POST':
        user_form = TeacherUserForm(request.POST)
        extra_form = TeacherExtraForm(request.POST)
        
        if user_form.is_valid() and extra_form.is_valid():
            
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()  # Save the user to the database
        
            teacher = extra_form.save(commit=False)
            teacher.user = user 
            teacher.status = True  
            teacher.save()  
            
     
            messages.success(request, "Teacher added successfully!")
            return redirect('admin_teacher')  # Redirect to teacher view page
    
    # If GET request, or form is invalid, re-render the page with the form
    return render(request, 'college/admin_add_teacher.html', {
        'user_form': user_form,
        'extra_form': extra_form
    })




@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_approve_teacher_view(request):
    if request.method == 'POST':
        teacher_id = request.POST.get('teacher_id')
        action = request.POST.get('action')
        teacher = get_object_or_404(Teacher, id=teacher_id)
        if action == 'approve':
            teacher.status = True
        elif action == 'reject':
            teacher.status = False
        teacher.save()
        return redirect('admin_approve_teacher')

    teachers = Teacher.objects.all()
    return render(request, 'college/admin_approve_teacher.html', {'teachers': teachers})


@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_delete_teacher_view(request, id):  # new
    teacher = get_object_or_404(Teacher, pk=id)
    teacher.delete()
    messages.success(request, f'Teacher {teacher.get_name} has been successfully deleted.')

    return redirect('admin-view-teacher')



@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_teacher_salary(request):
    teachers = Teacher.objects.all()
    return render(request, 'college/admin_view_teacher_salary.html', {'teachers': teachers})



@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_update_teacher_view(request, pk):
    teacher = get_object_or_404(models.Teacher, id=pk)

    if request.method == 'POST':
        user_form = TeacherUserUpdateForm(request.POST, instance=teacher.user)
        extra_form = TeacherExtraForm(request.POST, instance=teacher)

        if user_form.is_valid() and extra_form.is_valid():
            user_form.save()
            extra_form.save()
            messages.success(request, "Teacher updated successfully!")
            return redirect('admin_view_teacher')  
        else:
            messages.error(request, "Form is invalid. Please check again.")
    else:
        user_form = TeacherUserUpdateForm(instance=teacher.user)
        extra_form = TeacherExtraForm(instance=teacher)

    return render(request, 'college/admin_update_teacher.html', {
        'user_form': user_form,
        'extra_form': extra_form,
    })


@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_reject_teacher_view(request, pk):
    teacher = Teacher.objects.get(pk=pk)
    teacher.status = 'Rejected'  
    teacher.save()
    return redirect('admin-approve-teacher') 


# ADMIN ALL STUDENT VIEW  ********************************************************************************************************************
@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_student(request):
    students = Student.objects.all()
    return render(request, 'college/admin_student.html', {'students': students})


@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_view_student(request):
    students = Student.objects.all()  
    return render(request, 'college/admin_view_student.html', {'students': students})



@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_add_student_view(request):
    user_form = StudentUserForm()
    extra_form = StudentExtraForm()
    
    if request.method == 'POST':
        user_form = StudentUserForm(request.POST)
        extra_form = StudentExtraForm(request.POST)
        
        if user_form.is_valid() and extra_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()
            
            student = extra_form.save(commit=False)
            student.user = user
            student.status = True  # Admin approved by default
            student.save()
            
            return redirect('admin_view_student')  # Update this if needed
    
    return render(request, 'college/admin_add_student.html', {
        'user_form': user_form,
        'extra_form': extra_form
    })



@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_delete_student_view(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student_name = student.user.get_full_name()  
    student.delete()
    messages.success(request, f'Student {student_name} has been successfully deleted.')
    return redirect('admin_view_student')



@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_update_student_view(request, pk):
    student = get_object_or_404(Student, id=pk)

    if request.method == 'POST':
        user_form = StudentUserForm(request.POST, instance=student.user)
        extra_form = StudentExtraForm(request.POST, request.FILES, instance=student)

        if user_form.is_valid() and extra_form.is_valid():
            user_form.save()
            extra_form.save()
            messages.success(request, "Student updated successfully!")
            return redirect('admin_view_student')  
        else:
            messages.error(request, "Form is invalid. Please check again.")
    else:
        user_form = StudentUserForm(instance=student.user)
        extra_form = StudentExtraForm(instance=student)

    return render(request, 'college/admin_update_student.html', {
        'user_form': user_form,
        'extra_form': extra_form,
    })



@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_pending_student_view(request):
    students = Student.objects.filter(status=False)
    return render(request, 'college/admin_approve_student.html', {'students': students})



@login_required(login_url='adminlogin')
@user_passes_test(is_admin)
def admin_approve_student_view(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        action = request.POST.get('action')
        student = get_object_or_404(Student, id=student_id)

        if action == 'approve':
            student.status = True
        elif action == 'reject':
            student.status = False
        student.save()
        return redirect('admin_approve_student')

    students = Student.objects.all()  # Show all students regardless of status
    return render(request, 'college/admin_approve_student.html', {'students': students})


def admin_view_student_fee_view(request):
    # Retrieve all students from the database
    students = Student.objects.all()

    # Pass the students list to the template
    return render(request, 'college/admin_view_student_fee.html', {'students': students})


# ADMIN EXTRA VIEW 
# Admin Dashboard View for Attendance
from datetime import datetime

@login_required
def admin_attendance(request):
    semester_list = ['Semester 1', 'Semester 2', 'Semester 3', 'Semester 4', 'Semester 5', 'Semester 6', 'Semester 7', 'Semester 8']  # Add your semester choices here
    return render(request, 'college/admin_attendance.html', {'semester_list': semester_list})

# Admin View to Take Attendance for a specific semester
@login_required
def admin_take_attendance(request, semester):
    students = Student.objects.filter(semester=semester)

    if request.method == 'POST':
        date = request.POST.get('date')
        for student in students:
            attendance_status = request.POST.get(f'attendance_{student.id}')
            if attendance_status:
                # Record attendance for each student
                Attendance.objects.create(
                    student=student,
                    date=date,
                    present_status=attendance_status,
                    department=student.department
                )
        return redirect('admin-view-attendance', semester=semester, date=date)

    return render(request, 'college/admin_take_attendance.html', {'students': students})



# Admin View to View Attendance for a specific semester and date
@login_required
def admin_view_attendance(request, semester, date):
    attendance_records = Attendance.objects.filter(date=date, student__semester=semester)
    mylist = []
    for record in attendance_records:
        student = Student.objects.get(id=record.student.id)
        mylist.append((record, student))
    return render(request, 'college/admin_view_attendance_page.html', {
        'mylist': mylist,
        'semester': semester,
        'date': date
    })


def admin_fee_view(request, semester=None):
    if semester:
        fees = Fee.objects.filter(semester=semester)
    else:
        fees = Fee.objects.all()
    
    return render(request, 'college/admin_fee.html', {
        'fees': fees,
        'semester': semester
    })




@login_required
def admin_notice_view(request):
    if request.method == "POST":
        form = NoticeForm(request.POST)
        if form.is_valid():
            notice = form.save(commit=False)
            notice.by_user = request.user  # logged-in admin
            notice.by_role = 'admin'
            notice.save()
            return redirect('admin_notice')  # redirect to the same page
    else:
        form = NoticeForm()
    
    # Fetch all notices to show on admin dashboard
    notices = Notice.objects.all().order_by('-date')
    return render(request, 'college/admin_notice.html', {'form': form, 'notices': notices})



# TEACHER REALTED VIEW **********************************************************************************************************************
def teacher_signup_view(request):
    user_form = TeacherUserForm()
    extra_form = TeacherExtraForm()

    if request.method == "POST":
        user_form = TeacherUserForm(request.POST)
        extra_form = TeacherExtraForm(request.POST)

        if user_form.is_valid() and extra_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user.password)
            user.save()

            group, created = Group.objects.get_or_create(name='TEACHER')
            user.groups.add(group)

            teacher = extra_form.save(commit=False)
            teacher.user = user 
            teacher.status = False  # Pending approval
            teacher.save()

            messages.success(request, "Teacher account created successfully! You can now log in.")
            return redirect('teacherlogin')  # ✅ works now

    return render(request, 'college/teachersignup.html', {
        'user_form': user_form,
        'extra_form': extra_form
    })
 




def teacher_login_view(request):
    if request.method == 'POST':
        form = TeacherLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Authenticate user
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                # Check if the user belongs to the 'TEACHER' group
                if user.groups.filter(name='TEACHER').exists():
                    try:
                        teacher = Teacher.objects.get(user=user)
                        
                        # Check if teacher's status is active (approved)
                        if teacher.status:  
                            login(request, user)  
                            return redirect('teacher_dashboard')
                        else:
                            return render(request, 'college/teacher_wait_for_approval.html')
                    
                    except Teacher.DoesNotExist:
                        messages.error(request, "Teacher profile not found.")
                        return redirect('teacherlogin')  # Redirect to login if profile not found
                else:
                    messages.error(request, 'You are not authorized to access the teacher dashboard.')
                    return redirect('teacherlogin')  # Redirect back to login if not in the correct group
            else:
                messages.error(request, 'Invalid username or password.')
                return redirect('teacherlogin')  # Redirect back to login on invalid credentials
        else:
            messages.error(request, 'Form is invalid. Please check your input.')

    else:
        form = TeacherLoginForm()

    return render(request, 'college/teacherlogin.html', {'form': form})



@login_required
def teacher_dashboard_view(request):
    try:
        teacher = Teacher.objects.get(user=request.user)
        if not teacher.status:  
            logout(request)  
            messages.error(request, 'Your account is not approved yet. Please wait for admin approval.')
            return redirect('teacherlogin')  
    except Teacher.DoesNotExist:
        logout(request)
        messages.error(request, 'No teacher profile found. Please contact the admin.')
        return redirect('teacherlogin')  

    # If approved, render the teacher dashboard
    return render(request, 'college/teacher_dashboard.html')



def teacher_attendance_view(request):
    return render(request, 'teacher_attendance.html')

def teacher_take_attendance_view(request, cl):
    return render(request, 'teacher_take_attendance.html', {'class': cl})


def teacher_view_attendance_view(request, cl):
    return render(request, 'teacher_view_attendance.html', {'class': cl})


def teacher_notice_view(request):
    return render(request, 'teacher_notice.html')

# STUDENT REALTED VIEWS **************************************************************************************************************
# Student Signup

def student_signup_view(request):
    user_form = StudentUserForm()
    extra_form = StudentExtraForm()

    if request.method == "POST":
        user_form = StudentUserForm(request.POST)
        extra_form = StudentExtraForm(request.POST)

        if user_form.is_valid() and extra_form.is_valid():
            # Save the user
            user = user_form.save(commit=False)
            user.set_password(user.password)  # Set the password properly
            user.save()

            # Add the user to the 'STUDENT' group
            group, created = Group.objects.get_or_create(name='STUDENT')
            user.groups.add(group)

            # Save the extra student data
            student = extra_form.save(commit=False)
            student.user = user
            student.status = False  # Set the initial status to False
            student.save()

            messages.success(request, "Student account created successfully! Please wait for admin approval.")
            return redirect('studentlogin')  # Redirect after successful signup

    return render(request, 'college/studentsignup.html', {
        'user_form': user_form,
        'extra_form': extra_form
    })



def student_login_view(request):
    if request.method == 'POST':
        form = StudentLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                if user.groups.filter(name='STUDENT').exists():
                    try:
                        student = Student.objects.get(user=user)
                        if student.status:  
                            login(request, user)
                            return redirect('student_dashboard')  
                        else:
                            return render(request, 'college/student_wait_for_approval.html')
                    except Student.DoesNotExist:
                        messages.error(request, "Student profile not found.")
                else:
                    messages.error(request, 'You are not authorized to access the student dashboard.')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = StudentLoginForm()

    return render(request, 'college/studentlogin.html', {'form': form})




@login_required
def student_wait_for_approval_view(request):
    return render(request, 'college/student_wait_for_approval.html')


def student_attendance_view(request):
    return render(request, 'student_attendance.html')
@login_required
def admin_dashboard_view(request):
    return render(request, 'college/admin_dashboard.html')
@login_required
def teacher_dashboard_view(request):
    return render(request, 'college/teacher_dashboard.html')

@login_required
def student_dashboard_view(request):
    return render(request, 'college/student_dashboard.html')

def college_dashboard(request):
    return render(request, 'college/admin_dashboard.html') 