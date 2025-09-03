"""
URL configuration for intra project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from college import views
from django.contrib.auth.views import LoginView, LogoutView
app_name ='college'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home_view, name='home'),

    # DASHBAORD 
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('teacher-dashboard/', views.teacher_dashboard_view, name='teacher_dashboard'),
    path('student-dashboard/', views.student_dashboard_view, name='student_dashboard'),

    # Click Options
    path('adminclick/', views.adminclick_view, name='adminclick'),
    path('teacherclick/', views.teacherclick_view, name='teacherclick'),
    path('studentclick/', views.studentclick_view, name='studentclick'),
    
    path('adminclick/adminsignup/', views.admin_signup_view, name='adminsignup'),
    path('adminclick/adminlogin/', views.admin_login_view, name='adminlogin'),

    # Signups
    path('adminsignup/', views.admin_signup_view, name='adminsignup'),
    path('studentsignup/', views.student_signup_view, name='studentsignup'),
    path('teachersignup', views.teacher_signup_view,name='teachersignup'),

    # Logins
    
    path('adminlogin', LoginView.as_view(template_name='college/adminlogin.html'), name='adminlogin'),
    path('student/login/', views.student_login_view, name='student_login'),
    path('teacherlogin', LoginView.as_view(template_name='college/teacherlogin.html'), name='teacherlogin'),

    
    path('afterlogin/', views.afterlogin_view, name='afterlogin'),
    path('logout/', LogoutView.as_view(next_page='home'), name='logout'),
    

    #ADMIN DASHABORD TEACHER URLS
    path('admin_teacher/', views.admin_teacher, name='admin_teacher'),
    path('admin_view_teacher/', views.admin_view_teacher, name='admin_view_teacher'),
    path('admin_add_teacher', views.admin_add_teacher_view, name='admin_add_teacher'),
    path('approve_teacher/', views.admin_approve_teacher_view, name='admin_approve_teacher'),
    path('delete_teacher/<int:id>/', views.admin_delete_teacher_view, name='delete_teacher'),
    path('admin-update-teacher/<int:pk>/', views.admin_update_teacher_view, name='admin_update_teacher'),
    path('admin_view_teacher_salary', views.admin_view_teacher_salary, name='admin_view_teacher_salary'),
    path('reject_teacher/<int:pk>/', views.admin_approve_teacher_view, name='reject_teacher'), 
    

    #ADMIN DAHBAORD STUDENT URLS
    path('admin_student/', views.admin_student, name='admin_student'),
    path('admin_view_student/', views.admin_view_student, name='admin_view_student'),
    path('admin_add_student', views.admin_add_student_view, name='admin_add_student'),
    path('delete_student/<int:pk>', views.admin_delete_student_view, name='delete_student'),
    path('admin_approve_student', views.admin_approve_student_view, name='admin_approve_student'),
    path('approve_student/<int:pk>', views.admin_approve_student_view, name='approve_student'),
    path('admin_view_student-fee', views.admin_view_student_fee_view, name='admin_view_student_fee'),
    path('admin-update_student/<int:pk>/', views.admin_update_student_view, name='admin-update-student'),

    # ADMIN EXTRA URLS 
    path('admin_fee/', views.admin_fee_view, name='admin_fee'),
    path('admin_view_fee/<int:semester>/', views.admin_fee_view, name='admin_view_fee'),
    path('admin_notice/', views.admin_notice_view, name='admin_notice'),
    

    # Attendance Management
    path('admin/attendance/', views.admin_attendance, name='admin_attendance'),
    path('admin/take-attendance/<str:semester>/', views.admin_take_attendance, name='admin_take_attendance'),
    path('admin/view-attendance/<str:semester>/<str:date>/', views.admin_view_attendance, name='admin_view_attendance'),
    
    # Fee & Notice
    path('admin_fee', views.admin_fee_view, name='admin_fee'),
    path('admin_notice', views.admin_notice_view, name='admin_notice'),

    # Teacher Views
    path('teacher_dashboard/', views.teacher_dashboard_view, name='teacher_dashboard'),
    path('teacher_attendance', views.teacher_attendance_view, name='teacher_attendance'),
    path('teacher_take_attendance/<str:cl>', views.teacher_take_attendance_view, name='teacher_take_attendance'),
    path('teacher_view_attendance/<str:cl>', views.teacher_view_attendance_view, name='teacher_view_attendance'),
    path('teacher_notice', views.teacher_notice_view, name='teacher_notice'),
    path('teacherclick/teachersignup/', views.teacher_signup_view, name='teachersignup'),
    path('teacherclick/teacherlogin/', views.teacher_login_view, name='teacherlogin'),


    # Student Views
    path('college_dashboard/', views.college_dashboard, name='college_dashboard'),
    path('student_dashboard', views.student_dashboard_view, name='student_dashboard'),
    path('student_attendance', views.student_attendance_view, name='student_attendance'),
    path('student/login/', views.student_login_view, name='studentlogin'),


    # Common
    path('aboutus/', views.aboutus_view, name='aboutus'),
    path('contactus/', views.contact_us, name='contactus'),



    
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)