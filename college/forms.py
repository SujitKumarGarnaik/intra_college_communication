
from django import forms
from django.contrib.auth.models import User
from .models import Student
from . import models
from django.utils import timezone
from django.core.exceptions import ValidationError

# Admin Signup Form
class AdminSignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password'}))

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password != confirm_password:
            raise forms.ValidationError("Password and Confirm Password do not match.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user
    

class ExtraAdminForm(forms.ModelForm):
    department = forms.CharField(max_length=50)
    mobile = forms.CharField(max_length=15)

    class Meta:
        model = User  # Make sure you're using the correct model here
        fields = ['department', 'mobile']

        
class AdminLoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput())

# STUDENT FORMS 

class StudentUserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), label="New Password", required=False)
    confirm_password = forms.CharField(widget=forms.PasswordInput(), label="Confirm Password", required=False)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise ValidationError("Password and Confirm Password do not match.")
        return cleaned_data

class StudentExtraForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['roll', 'mobile', 'department', 'semester', 'fee']

    def clean_roll(self):
        roll = self.cleaned_data.get('roll')
        if Student.objects.filter(roll=roll).exclude(pk=self.instance.pk).exists():
            raise ValidationError("This roll number is already taken.")
        return roll

class StudentUserUpdateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), required=False)
    confirm_password = forms.CharField(widget=forms.PasswordInput(), required=False)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise ValidationError("Password and Confirm Password do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user


class StudentLoginForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))




# For Teacher Related Form
class TeacherUserForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput())

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username', 'password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match")

class TeacherUserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username']

class TeacherExtraForm(forms.ModelForm):
    class Meta:
        model = models.Teacher
        fields = ['salary', 'mobile', 'department', 'status']

    def clean_salary(self):
        salary = self.cleaned_data.get('salary')
        if salary <= 0:
            raise ValidationError("Salary must be a positive number.")
        return salary
    


class TeacherLoginForm(forms.Form):
    username = forms.CharField(max_length=150, required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=True)


# For Attendance Related Form
presence_choices = [('Present', 'Present'), ('Absent', 'Absent')]

class AttendanceForm(forms.Form):
    present_status = forms.ChoiceField(choices=presence_choices)
    date = forms.DateField()

    def clean_date(self):
        date = self.cleaned_data.get('date')
        if date > timezone.now().date():
            raise ValidationError("Date cannot be in the future.")
        return date

class AskDateForm(forms.Form):
    date = forms.DateField()

# For Notice Related Form
class NoticeForm(forms.ModelForm):
    by = forms.CharField(widget=forms.HiddenInput(), initial='admin')  # Add the 'by' field

    class Meta:
        model = models.Notice
        fields = ['message', 'department', 'by']  # Include 'by' in the fields

    def clean_message(self):
        message = self.cleaned_data.get('message')
        if len(message) < 10:
            raise ValidationError("Notice message should be at least 10 characters.")
        return message


# For Contact Us Page
class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Your Email'})
    )
    subject = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Subject'})
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Write your message here...', 'rows': 5})
    )

# For Date Input Form
class DateForm(forms.Form):
    date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',  
            'class': 'form-control',
            'placeholder': 'Select a date'
        }),
        label="Date",
        input_formats=['%Y-%m-%d'] 
    )