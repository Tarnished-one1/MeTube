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
    path('video-edit/<int:pk>/', views.edit_video, name='edit-video'),
    path('delete-video/<int:pk>/', views.delete_video, name='delete-video'),
    path('comment-edit/<int:pk>/', views.edit_comment, name='edit-comment'),
    path('comment-delete/<int:pk>/', views.delete_comment, name='delete_comment'),
    path('profile/<str:username>/', views.profile, name="profile"),
    path('subscribe/<int:user_id>/', views.subscribe, name="subscribe")
]