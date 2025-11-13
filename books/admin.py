from django.contrib import admin
from .models import Book, Review, ChatMessage

admin.site.register(Book)
admin.site.register(Review)

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("author_name", "session_key", "is_staff", "created_at")
    list_filter = ("is_staff", "created_at")
    search_fields = ("author_name", "session_key", "content")
    ordering = ("-created_at",)

