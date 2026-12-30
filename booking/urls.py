from django.contrib.auth import views as auth_views
from django.urls import path

from .forms import SignInForm
from . import views

app_name = 'booking'

urlpatterns = [
    path('', views.search, name='search'),
    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='booking/login.html',
        authentication_form=SignInForm,
        redirect_authenticated_user=True,
    ), name='login'),
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='booking:search'), name='logout'),
    path('book/', views.create_booking, name='create'),
    path('bookings/', views.my_bookings, name='list'),
    path('bookings/<uuid:reference>/', views.booking_detail, name='detail'),
]