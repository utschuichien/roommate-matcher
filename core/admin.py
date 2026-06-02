from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Room, RoomImage, RoommatePost, Review

# Đăng ký Custom User vào trang Admin
admin.site.register(User, UserAdmin)

# Đăng ký các model khác
admin.site.register(Room)
admin.site.register(RoomImage)
admin.site.register(RoommatePost)
admin.site.register(Review)