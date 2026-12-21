from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path("lists/new/", views.list_create_view, name="list_create"),
    path("lists/<int:list_id>/", views.list_detail_view, name="list_detail"),
    path("lists/<int:list_id>/delete/", views.list_delete_view, name="list_delete"),
    path("lists/<int:list_id>/tasks/<int:task_id>/", views.task_detail_view, name="task_detail"),

]