
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('create-event/', views.create_event, name='create_event'),
    path('create-shift/', views.create_shift, name='create_shift'),

    path(
        'edit-shift/<int:shift_id>/',
        views.edit_shift,
        name='edit_shift'
    ),

    path(
        'signup/<int:shift_id>/',
        views.signup_shift,
        name='signup_shift'
    ),

    path(
        'withdraw/<int:shift_id>/',
        views.withdraw_shift,
        name='withdraw_shift'
    ),

    path(
        'mark-attendance/<int:signup_id>/',
        views.mark_attendance,
        name='mark_attendance'
    ),

    path(
        'activity-history/',
        views.activity_history,
        name='activity_history'
    ),
]
