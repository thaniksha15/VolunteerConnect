
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.utils import timezone

from .forms import RegistrationForm, EventForm, ShiftForm
from .models import (
    UserProfile, Event, Shift, Signup, Attendance, AuditLog
)


def home(request):
    return render(request, 'volunteers/home.html')


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = RegistrationForm()

    return render(request, 'volunteers/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()

    return render(request, 'volunteers/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('home')


def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    profile = UserProfile.objects.filter(user=request.user).first()

    if profile:
        role = profile.role
    elif request.user.is_superuser:
        role = 'ADMIN'
    else:
        role = 'VOLUNTEER'

    if role == 'ORGANIZER':

        events = Event.objects.filter(
            organizer=request.user
        ).order_by('-created_at')

        shifts = Shift.objects.filter(
            event__organizer=request.user
        ).select_related('event').order_by('start_time')

        for shift in shifts:

            shift.active_signups = Signup.objects.filter(
                shift=shift,
                status='ACTIVE'
            ).select_related('volunteer')

            for signup in shift.active_signups:
                signup.attendance_record = Attendance.objects.filter(
                    signup=signup
                ).first()

    elif role == 'VOLUNTEER':

        events = Event.objects.all().order_by('-created_at')

        shifts = Shift.objects.select_related(
            'event', 'event__organizer'
        ).order_by('start_time')

        for shift in shifts:
            shift.user_signup = Signup.objects.filter(
                volunteer=request.user,
                shift=shift,
                status='ACTIVE'
            ).exists()

    else:

        events = Event.objects.all().order_by('-created_at')

        shifts = Shift.objects.select_related(
            'event'
        ).order_by('start_time')

    return render(
        request,
        'volunteers/dashboard.html',
        {
            'role': role,
            'events': events,
            'shifts': shifts,
        }
    )


def create_event(request):
    if not request.user.is_authenticated:
        return redirect('login')

    profile = UserProfile.objects.filter(user=request.user).first()

    if not profile or profile.role != 'ORGANIZER':
        messages.error(request, 'Only organizers can create events.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = EventForm(request.POST)

        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()

            AuditLog.objects.create(
                user=request.user,
                action='Event Created',
                details=f'Created event: {event.title}'
            )

            messages.success(request, 'Event created successfully!')
            return redirect('dashboard')
    else:
        form = EventForm()

    return render(
        request,
        'volunteers/create_event.html',
        {'form': form}
    )


def create_shift(request):
    if not request.user.is_authenticated:
        return redirect('login')

    profile = UserProfile.objects.filter(user=request.user).first()

    if not profile or profile.role != 'ORGANIZER':
        messages.error(request, 'Only organizers can create shifts.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = ShiftForm(request.POST, organizer=request.user)

        if form.is_valid():
            shift = form.save(commit=False)

            if shift.end_time <= shift.start_time:
                form.add_error(
                    'end_time',
                    'End time must be later than start time.'
                )
            else:
                shift.save()

                AuditLog.objects.create(
                    user=request.user,
                    action='Shift Created',
                    details=f'Created shift: {shift.title}'
                )

                messages.success(request, 'Shift created successfully!')
                return redirect('dashboard')
    else:
        form = ShiftForm(organizer=request.user)

    return render(
        request,
        'volunteers/create_shift.html',
        {'form': form}
    )


def edit_shift(request, shift_id):
    if not request.user.is_authenticated:
        return redirect('login')

    profile = UserProfile.objects.filter(user=request.user).first()

    if not profile or profile.role != 'ORGANIZER':
        messages.error(request, 'Only organizers can edit shifts.')
        return redirect('dashboard')

    shift = get_object_or_404(
        Shift,
        id=shift_id,
        event__organizer=request.user
    )

    if request.method == 'POST':
        form = ShiftForm(
            request.POST,
            instance=shift,
            organizer=request.user
        )

        if form.is_valid():
            updated_shift = form.save(commit=False)

            if updated_shift.end_time <= updated_shift.start_time:
                form.add_error(
                    'end_time',
                    'End time must be later than start time.'
                )
            else:
                updated_shift.save()

                AuditLog.objects.create(
                    user=request.user,
                    action='Shift Updated',
                    details=f'Updated shift: {updated_shift.title}'
                )

                messages.success(request, 'Shift updated successfully!')
                return redirect('dashboard')
    else:
        form = ShiftForm(
            instance=shift,
            organizer=request.user
        )

    return render(
        request,
        'volunteers/edit_shift.html',
        {'form': form, 'shift': shift}
    )


def signup_shift(request, shift_id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method != 'POST':
        return redirect('dashboard')

    profile = UserProfile.objects.filter(user=request.user).first()

    if not profile or profile.role != 'VOLUNTEER':
        messages.error(
            request,
            'Only volunteers can sign up for shifts.'
        )
        return redirect('dashboard')

    with transaction.atomic():

        shift = get_object_or_404(
            Shift.objects.select_for_update(),
            id=shift_id
        )

        existing_signup = Signup.objects.filter(
            volunteer=request.user,
            shift=shift
        ).first()

        if existing_signup and existing_signup.status == 'ACTIVE':
            messages.warning(
                request,
                'You have already signed up for this shift.'
            )
            return redirect('dashboard')

        overlapping = Signup.objects.filter(
            volunteer=request.user,
            status='ACTIVE',
            shift__start_time__lt=shift.end_time,
            shift__end_time__gt=shift.start_time
        ).exclude(
            shift=shift
        ).exists()

        if overlapping:
            messages.error(
                request,
                'You already have another shift during this time.'
            )
            return redirect('dashboard')

        active_count = Signup.objects.filter(
            shift=shift,
            status='ACTIVE'
        ).count()

        if active_count >= shift.capacity:
            messages.error(
                request,
                'Sorry! This shift is already full.'
            )
            return redirect('dashboard')

        if existing_signup:
            existing_signup.status = 'ACTIVE'
            existing_signup.save(update_fields=['status'])
        else:
            Signup.objects.create(
                volunteer=request.user,
                shift=shift,
                status='ACTIVE'
            )

        AuditLog.objects.create(
            user=request.user,
            action='Shift Signup',
            details=f'Signed up for shift: {shift.title}'
        )

    messages.success(
        request,
        'Successfully signed up for the shift!'
    )

    return redirect('dashboard')


def withdraw_shift(request, shift_id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method != 'POST':
        return redirect('dashboard')

    profile = UserProfile.objects.filter(
        user=request.user
    ).first()

    if not profile or profile.role != 'VOLUNTEER':
        messages.error(
            request,
            'Only volunteers can withdraw from shifts.'
        )
        return redirect('dashboard')

    signup = get_object_or_404(
        Signup,
        volunteer=request.user,
        shift_id=shift_id,
        status='ACTIVE'
    )

    signup.status = 'WITHDRAWN'
    signup.save(update_fields=['status'])

    AuditLog.objects.create(
        user=request.user,
        action='Shift Withdrawal',
        details=f'Withdrew from shift: {signup.shift.title}'
    )

    messages.success(
        request,
        'Successfully withdrawn from the shift!'
    )

    return redirect('dashboard')


def mark_attendance(request, signup_id):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method != 'POST':
        return redirect('dashboard')

    profile = UserProfile.objects.filter(user=request.user).first()

    if not profile or profile.role != 'ORGANIZER':
        messages.error(
            request,
            'Only organizers can mark attendance.'
        )
        return redirect('dashboard')

    signup = get_object_or_404(
        Signup,
        id=signup_id,
        shift__event__organizer=request.user,
        status='ACTIVE'
    )

    attendance_value = request.POST.get('attended')

    if attendance_value not in ['present', 'absent']:
        messages.error(request, 'Invalid attendance selection.')
        return redirect('dashboard')

    attended = attendance_value == 'present'

    Attendance.objects.update_or_create(
        signup=signup,
        defaults={
            'attended': attended,
            'marked_at': timezone.now()
        }
    )

    AuditLog.objects.create(
        user=request.user,
        action='Attendance Marked',
        details=(
            f'{signup.volunteer.username} - '
            f'{signup.shift.title}: '
            f'{"Present" if attended else "Absent"}'
        )
    )

    messages.success(request, 'Attendance updated successfully!')
    return redirect('dashboard')


def activity_history(request):
    if not request.user.is_authenticated:
        return redirect('login')

    profile = UserProfile.objects.filter(
        user=request.user
    ).first()

    if not profile or profile.role != 'ORGANIZER':
        messages.error(
            request,
            'Only organizers can view activity history.'
        )
        return redirect('dashboard')

    organizer_shifts = Shift.objects.filter(
        event__organizer=request.user
    )

    volunteer_ids = Signup.objects.filter(
        shift__in=organizer_shifts
    ).values_list('volunteer_id', flat=True).distinct()

    logs = AuditLog.objects.filter(
        user__in=[request.user.id, *volunteer_ids]
    ).order_by('-created_at')[:100]

    return render(
        request,
        'volunteers/activity_history.html',
        {'logs': logs}
    )
