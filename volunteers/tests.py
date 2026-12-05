
from django.test import TestCase
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.utils import timezone
from datetime import timedelta

from .models import (
    UserProfile,
    Event,
    Shift,
    Signup,
    Attendance,
    AuditLog,
)


class VolunteerConnectTests(TestCase):

    def setUp(self):
        self.organizer = User.objects.create_user(
            username='organizer_test',
            password='test123'
        )

        self.volunteer = User.objects.create_user(
            username='volunteer_test',
            password='test123'
        )

        self.organizer_profile = UserProfile.objects.create(
            user=self.organizer,
            role='ORGANIZER'
        )

        self.volunteer_profile = UserProfile.objects.create(
            user=self.volunteer,
            role='VOLUNTEER'
        )

        self.start = timezone.now() + timedelta(days=2)
        self.end = self.start + timedelta(hours=3)

        self.event = Event.objects.create(
            title='Tree Plantation Drive',
            description='Plant trees',
            location='Salem',
            start_date=self.start,
            end_date=self.end,
            organizer=self.organizer
        )

        self.shift = Shift.objects.create(
            event=self.event,
            title='Morning Shift',
            start_time=self.start,
            end_time=self.end,
            capacity=2,
            zone='Salem Zone'
        )

        self.signup = Signup.objects.create(
            volunteer=self.volunteer,
            shift=self.shift
        )

    # 1
    def test_user_profile_creation(self):
        self.assertEqual(
            self.volunteer_profile.role,
            'VOLUNTEER'
        )

    # 2
    def test_user_profile_string(self):
        self.assertEqual(
            str(self.volunteer_profile),
            'volunteer_test - VOLUNTEER'
        )

    # 3
    def test_event_creation(self):
        self.assertEqual(
            self.event.title,
            'Tree Plantation Drive'
        )

    # 4
    def test_event_string(self):
        self.assertEqual(
            str(self.event),
            'Tree Plantation Drive'
        )

    # 5
    def test_event_organizer(self):
        self.assertEqual(
            self.event.organizer,
            self.organizer
        )

    # 6
    def test_shift_creation(self):
        self.assertEqual(
            self.shift.title,
            'Morning Shift'
        )

    # 7
    def test_shift_string(self):
        self.assertEqual(
            str(self.shift),
            'Morning Shift - Tree Plantation Drive'
        )

    # 8
    def test_shift_capacity(self):
        self.assertEqual(self.shift.capacity, 2)

    # 9
    def test_signup_creation(self):
        self.assertEqual(
            self.signup.volunteer,
            self.volunteer
        )

    # 10
    def test_signup_default_status(self):
        self.assertEqual(self.signup.status, 'ACTIVE')

    # 11
    def test_duplicate_signup_not_allowed(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Signup.objects.create(
                    volunteer=self.volunteer,
                    shift=self.shift
                )

    # 12
    def test_withdrawn_signup_status(self):
        self.signup.status = 'WITHDRAWN'
        self.signup.save()

        self.assertEqual(
            self.signup.status,
            'WITHDRAWN'
        )

    # 13
    def test_attendance_creation(self):
        attendance = Attendance.objects.create(
            signup=self.signup,
            attended=True,
            marked_at=timezone.now()
        )

        self.assertTrue(attendance.attended)

    # 14
    def test_attendance_string(self):
        attendance = Attendance.objects.create(
            signup=self.signup,
            attended=False
        )

        self.assertIn(
            'Attendance',
            str(attendance)
        )

    # 15
    def test_audit_log_creation(self):
        log = AuditLog.objects.create(
            user=self.organizer,
            action='Event Created',
            details='Tree Plantation Drive created'
        )

        self.assertEqual(
            log.action,
            'Event Created'
        )
