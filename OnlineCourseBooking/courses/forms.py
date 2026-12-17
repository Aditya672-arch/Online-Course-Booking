from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.db import transaction
from .models import Student

mobile_validator = RegexValidator(r"^\+?\d{10,15}$", "Enter 10–15 digits, optionally beginning with +.")


class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True, label="First name")
    last_name = forms.CharField(max_length=150, required=False, label="Last name")
    email = forms.EmailField(required=True)
    mobile = forms.CharField(max_length=15, validators=[mobile_validator])
    occupation = forms.ChoiceField(choices=Student.Occupation.choices)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "mobile", "occupation", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email address is already registered.")
        return email

    @transaction.atomic
    def save(self, commit=True):
        if not commit:
            raise ValueError("Registration requires commit=True to create the profile.")
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.save()
        Student.objects.create(user=user, mobile=self.cleaned_data["mobile"], occupation=self.cleaned_data["occupation"])
        return user


class UserProfileForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=True)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.exclude(pk=self.instance.pk).filter(email__iexact=email).exists():
            raise forms.ValidationError("This email address is already registered.")
        return email


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["mobile", "occupation", "qualification", "address"]
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}
