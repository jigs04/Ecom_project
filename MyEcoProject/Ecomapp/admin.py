from django.contrib import admin
from .models import Category, Product, HomeBanner, Profile

# Register your models here.

# Saare models ko register kar rahe hain taaki Admin panel se control kar sakein
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(HomeBanner)
admin.site.register(Profile)