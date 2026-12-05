
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import UserProfile, Event, Shift


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    ROLE_CHOICES = [
        ('VOLUNTEER', 'Volunteer'),
        ('ORGANIZER', 'Organizer'),
    ]

    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                role=self.cleaned_data['role']
            )

        return user


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'title',
            'description',
            'location',
            'start_date',
            'end_date',
        ]

        widgets = {
            'start_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'end_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
        }


class ShiftForm(forms.ModelForm):
    class Meta:
        model = Shift
        fields = [
            'event',
            'title',
            'start_time',
            'end_time',
            'capacity',
            'zone',
        ]

        widgets = {
            'start_time': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'end_time': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
        }

    def __init__(self, *args, **kwargs):
        organizer = kwargs.pop('organizer', None)
        super().__init__(*args, **kwargs)

        if organizer:
            self.fields['event'].queryset = Event.objects.filter(
                organizer=organizer
            )
        else:
            self.fields['event'].queryset = Event.objects.none()
