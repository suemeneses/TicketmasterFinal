from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('register/',views.register_view, name="register"),
    path('login/',views.login_view, name="login"),
    path('logout/',views.logout_view, name="logout"),
    path('calendar/',views.calendar_view, name="calendar"),
    path('save_event/',views.save_event_view, name="save_event"),
    path('update_event/',views.update_event_view, name="update_event"),
    path('delete_event/',views.delete_event_view, name="delete_event"),

]