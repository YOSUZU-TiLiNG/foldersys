from django.urls import path
from . import views

urlpatterns = [
    path('', views.login, name='login'),
    path('index/', views.index, name='index'),
    path('logout/', views.logout, name='logout'),
    path('homepage/', views.homepage, name='homepage'),

    path('folder/', views.folder_list_redirect, name='folder_list_redirect'),
    path('folder/add/', views.add_folder, name='add_folder'),
    path('folder/<int:folder_id>/', views.folder_list, name='folder_list'),
    path('folder/edit/<int:folder_id>/', views.edit_folder, name='edit_folder'),
    path('folder/delete/<int:folder_id>/', views.delete_folder, name='delete_folder'),

    path('video/add/<int:folder_id>/', views.add_video, name='add_video'),
    path('video/delete/<int:folder_id>/<int:video_pk>/', views.delete_video, name='delete_video'),
]
