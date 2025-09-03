from django.db import models
from django.contrib.auth.models import User

# ─── Choices ────────────────────────────────────────────────
DEPARTMENTS = [
    ('CSE', 'Computer Science'),
    ('ECE', 'Electronics'),
    ('ME', 'Mechanical'),
    ('EE', 'Electrical'),
    ('CE', 'Civil'),
    ('BBA', 'Business Administration'),
    ('MBA', 'MBA'),
    ('MCA', 'MCA'),
    ('BCA', 'BCA'),
]

PRESENT_STATUS = [
    ('Present', 'Present'),
    ('Absent', 'Absent'),
]

FEE_STATUS = [
    ('Paid', 'Paid'),
    ('Pending', 'Pending'),
]

POSTED_BY_CHOICES = [
    ('admin', 'Admin'),
    ('teacher', 'Teacher'),
]

ROLE_CHOICES = [
    ('student', 'Student'),
    ('teacher', 'Teacher'),
    ('admin', 'Admin'),
]


# ─── Teacher Model ───────────────────────────────────────────
class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    salary = models.PositiveIntegerField()
    join_date = models.DateField(auto_now_add=True)
    mobile = models.CharField(max_length=40)
    department = models.CharField(max_length=50, choices=DEPARTMENTS, default='CSE')
    status = models.BooleanField(default=False)
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    
    def __str__(self):
        return self.user.get_full_name()

    @property
    def get_id(self):
        return self.user.id

    @property
    def get_name(self):
        return self.user.get_full_name()


# ─── Student Model ───────────────────────────────────────────
SEMESTER_CHOICES = [(str(i), f"Semester {i}") for i in range(1, 9)]

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    roll = models.CharField(max_length=10)
    mobile = models.CharField(max_length=40, null=True)
    fee = models.PositiveIntegerField(null=True)
    semester = models.CharField(max_length=2, choices=SEMESTER_CHOICES, default='1')  # ✅ Add this line
    fee_status = models.CharField(max_length=10, choices=FEE_STATUS, default='Pending')
    department = models.CharField(max_length=50, choices=DEPARTMENTS, default='CSE')
    status = models.BooleanField(default=False)
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    email = models.EmailField(null=True, blank=True)

    def __str__(self):
        return self.user.get_full_name()

    @property
    def get_id(self):
        return self.user.id

    @property
    def get_name(self):
        return f'{self.user.first_name} {self.user.last_name}'


#Student fee

class StudentFee(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()

# ─── Attendance Model ────────────────────────────────────────
class Attendance(models.Model):
    roll = models.CharField(max_length=10, null=True)
    date = models.DateField()
    department = models.CharField(max_length=50, choices=DEPARTMENTS)
    present_status = models.CharField(max_length=10, choices=PRESENT_STATUS)
   
    def __str__(self):
        return f"{self.roll} - {self.date} - {self.present_status}"


# ─── Notice Board Model ──────────────────────────────────────
class Notice(models.Model):
    date = models.DateField(auto_now=True)
    by_user = models.ForeignKey(User, on_delete=models.CASCADE)
    by_role = models.CharField(max_length=10, choices=POSTED_BY_CHOICES)
    message = models.TextField(max_length=1000)
    department = models.CharField(max_length=50, choices=DEPARTMENTS, blank=True, null=True)

    def __str__(self):
        return f"{self.by_role.title()} → Students : {self.message[:50]}"


# ─── Event Announcements ─────────────────────────────────────
class Event(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    event_date = models.DateField()
    department = models.CharField(max_length=50, choices=DEPARTMENTS, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.event_date}"


# ─── Document Uploads (e.g., Assignments) ─────────────────────
class Document(models.Model):
    title = models.CharField(max_length=100)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='documents/')
    department = models.CharField(max_length=50, choices=DEPARTMENTS)
    upload_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.department})"


# ─── Messaging System ────────────────────────────────────────
class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"From {self.sender.username} to {self.receiver.username}"


class Fee(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    paid = models.BooleanField(default=False)
    semester = models.CharField(max_length=50, default='semester-1')

    def __str__(self):
        return f"{self.student.username} - ₹{self.amount}"

