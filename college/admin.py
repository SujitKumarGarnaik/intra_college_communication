from django.contrib import admin
from .models import  Fee, Attendance, Student, Teacher, Notice, Event, Document, Message, Notice
from django.contrib.auth.models import Group
# ─── Student Admin ───────────────────────────────────────────
class StudentAdmin(admin.ModelAdmin):
    list_display = ('get_name', 'roll', 'department', 'fee_status', 'status')
    search_fields = ('user__username', 'roll', 'department')
    list_filter = ('department', 'fee_status', 'status')

admin.site.register(Student, StudentAdmin)

# ─── Teacher Admin ───────────────────────────────────────────
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('get_name', 'department', 'salary', 'status', 'join_date')
    search_fields = ('user__username', 'department')
    list_filter = ('department', 'status')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        teacher_group, created = Group.objects.get_or_create(name='TEACHER')
        if not obj.user.groups.filter(name='TEACHER').exists():
            obj.user.groups.add(teacher_group)

admin.site.register(Teacher, TeacherAdmin)

# ─── Attendance Admin ────────────────────────────────────────
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('roll', 'date', 'department', 'present_status')
    search_fields = ('roll', 'department')
    list_filter = ('department', 'present_status')

admin.site.register(Attendance, AttendanceAdmin)

# ─── Notice Admin ─────────────────────────────────────────────
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('by_role', 'message', 'date', 'department')
    search_fields = ('by_role', 'message')
    list_filter = ('by_role', 'department')

admin.site.register(Notice, NoticeAdmin)

# ─── Event Admin ──────────────────────────────────────────────
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_date', 'department', 'created_at')
    search_fields = ('title', 'description', 'department')
    list_filter = ('department',)

admin.site.register(Event, EventAdmin)

# ─── Document Admin ───────────────────────────────────────────
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_by', 'department', 'upload_date')
    search_fields = ('title', 'uploaded_by__username', 'department')
    list_filter = ('department',)

admin.site.register(Document, DocumentAdmin)

# ─── Message Admin ────────────────────────────────────────────
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'content', 'timestamp', 'is_read')
    search_fields = ('sender__username', 'receiver__username', 'content')
    list_filter = ('is_read',)

admin.site.register(Message, MessageAdmin)
admin.site.register(Fee)
