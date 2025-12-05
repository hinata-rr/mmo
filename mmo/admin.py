from django.contrib import admin
from django.db import models
from .models import Advertisement, Category, Response, Newsletter
from ckeditor.widgets import CKEditorWidget

class AdvertisementAdmin(admin.ModelAdmin):
    formfield_overrides = {
        models.TextField: {'widget': CKEditorWidget},
    }
    list_display = ['title', 'author', 'category', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['title', 'content']

admin.site.register(Advertisement, AdvertisementAdmin)
admin.site.register(Category)
admin.site.register(Response)
admin.site.register(Newsletter)
