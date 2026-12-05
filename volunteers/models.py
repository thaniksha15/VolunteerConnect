
from django.db import models
from django.contrib.auth.models import User


# 1. User Profile and Roles
class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('VOLUNTEER', 'Volunteer'),
        ('ORGANIZER', 'Organizer'),
        ('ZONE_LEAD', 'Zone Lead'),
        ('ADMIN', 'Administrator'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='VOLUNTEER'
    )

    def __str__(self):
        return f"{self.user.username} - {self.role}"


# 2. Event Model
class Event(models.Model):

    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=200)

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    organizer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='organized_events'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# 3. Shift Model
class Shift(models.Model):

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='shifts'
    )

    title = models.CharField(max_length=200)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    capacity = models.PositiveIntegerField(default=1)

    zone = models.CharField(
        max_length=100,
        blank=True
    )

    def __str__(self):
        return f"{self.title} - {self.event.title}"


# 4. Volunteer Signup Model
class Signup(models.Model):

    volunteer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='volunteer_signups'
    )

    shift = models.ForeignKey(
        Shift,
        on_delete=models.CASCADE,
        related_name='signups'
    )

    signup_date = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        default='ACTIVE',
        choices=[
            ('ACTIVE', 'Active'),
            ('WITHDRAWN', 'Withdrawn'),
        ]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['volunteer', 'shift'],
                name='unique_volunteer_shift'
            )
        ]

    def __str__(self):
        return f"{self.volunteer.username} - {self.shift.title}"


# 5. Attendance Model
class Attendance(models.Model):

    signup = models.OneToOneField(
        Signup,
        on_delete=models.CASCADE
    )

    attended = models.BooleanField(default=False)

    marked_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Attendance - {self.signup}"


# 6. Activity History / Audit Log
class AuditLog(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )

    action = models.CharField(max_length=200)
    details = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action
