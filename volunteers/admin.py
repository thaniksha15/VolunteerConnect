
from django.contrib import admin
from .models import (
    UserProfile,
    Event,
    Shift,
    Signup,
    Attendance,
    AuditLog
)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')
    list_filter = ('role',)
    search_fields = ('user__username',)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'location', 'organizer', 'start_date', 'end_date')
    search_fields = ('title', 'location')
    list_filter = ('start_date',)


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ('title', 'event', 'start_time', 'end_time', 'capacity')
    list_filter = ('event',)


@admin.register(Signup)
class SignupAdmin(admin.ModelAdmin):
    list_display = ('volunteer', 'shift', 'signup_date', 'status')
    list_filter = ('status',)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('signup', 'attended', 'marked_at')
    list_filter = ('attended',)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'created_at')
    search_fields = ('action', 'details')
