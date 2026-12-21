from django.contrib import admin
from .models import Profile,Post,Comment,Like,Follow,Bookmark,Notification,Message,Story
admin.site.register([Profile,Post,Comment,Like,Follow,Bookmark,Notification,Message,Story])
