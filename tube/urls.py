from django.urls import path
from tube import views

urlpatterns = [
    path('', views.home, name="home")
]