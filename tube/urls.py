from django.urls import path
from tube import views

urlpatterns = [
    path('', views.home, name="home"),
    path('signup/', views.signup, name="signup"),
    path('upload/', views.upload, name='upload'),
    path('watch/<int:pk>/', views.watch, name='watch'),
    path('watch/<int:pk>/react/', views.react, name='react'),
    path('watch/<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('comment/<int:pk>/react/', views.react_comment, name='react_comment'),
]