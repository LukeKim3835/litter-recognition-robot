from django.urls import path
from django.views.decorators.csrf import csrf_exempt

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("log_recieve", views.log_recieve, name="log_recieve"),
    path("get_collected", views.get_collected, name="get_collected"),
    path("annotate", views.annotate, name="annotate"),
    path("annotate/upload_images", views.upload_images, name="upload_images"),
    path("annotate/save_annotation", views.save_annotation, name="save_annotation"),
    path("annotate/get_annotations", views.get_annotations, name="get_annotations"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register_view, name="register"),
    path("home", views.home, name="home"),
    path("get_litter_stats", views.get_litter_stats, name="get_litter_stats"),
    path("get_recent_litter_stats", views.get_recent_litter_stats, name="get_recent_litter_stats"),
    path("add_robot", views.add_robot, name="add_robot"),   
    path("register_robot", views.register_robot, name="register_robot"),
    path("save_robot_key", views.save_robot_key, name="save_robot_key"),
    path("get_robot_active", views.get_robot_active, name="get_robot_active"),
    path('get_camera_feed', csrf_exempt(views.get_camera_feed), name='get_camera_feed'),
    path('update_camera_feed', csrf_exempt(views.update_camera_feed), name='update_camera_feed'),
    path('start_robot', csrf_exempt(views.start_robot), name='start_robot'),
    path('stop_robot', csrf_exempt(views.stop_robot), name='stop_robot'),
]