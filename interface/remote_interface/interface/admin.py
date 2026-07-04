from django.contrib import admin
from .models import Collection, Annotation, Robot

# Register your models here.
admin.site.register(Collection)
admin.site.register(Annotation)
admin.site.register(Robot)