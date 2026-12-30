from django.urls import path

from . import views

app_name = 'booking'

urlpatterns = [
    path('', views.search, name='search'),
    path('book/', views.create_booking, name='create'),
    path('bookings/', views.my_bookings, name='list'),
    path('bookings/<uuid:reference>/', views.booking_detail, name='detail'),
]