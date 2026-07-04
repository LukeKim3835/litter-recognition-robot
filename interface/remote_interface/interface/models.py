from django.db import models

# Create your models here.
class Collection(models.Model):
    class_label = models.CharField(max_length=255)
    image = models.ImageField(upload_to='images/', null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    robot = models.ForeignKey('Robot', on_delete=models.CASCADE, null=True, blank=True)

class Annotation(models.Model):
    id = models.AutoField(primary_key=True)
    image = models.ImageField(upload_to='annotation_images/', null=True, blank=True)
    annotation = models.JSONField(default=dict)
    timestamp = models.DateTimeField(auto_now_add=True)

class Robot(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=255)
    active = models.BooleanField(default=False, null=True, blank=True)
    litter_collected = models.IntegerField(default=0, null=True, blank=True)
    uptime = models.IntegerField(default=0, null=True, blank=True)
    api_key = models.CharField(max_length=255, null=True, blank=True)
    last_location = models.CharField(max_length=255, null=True, blank=True)
    last_location_timestamp = models.DateTimeField(null=True, blank=True)