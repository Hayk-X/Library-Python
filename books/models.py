from django.db import models
from django.utils.text import slugify

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    published_year = models.IntegerField()
    genre = models.CharField(max_length=200)
    pages = models.PositiveIntegerField(default=0)
    slug = models.SlugField(blank=True)

    def __str__(self):
        return self.title

class Review(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    reviewer_name = models.CharField(max_length=200)
    comment = models.CharField(max_length=200)
    rating = models.IntegerField()

    def __str__(self):
        return self.reviewer_name


class ChatMessage(models.Model):
    session_key = models.CharField(max_length=40, db_index=True)
    author_name = models.CharField(max_length=200)
    content = models.TextField()
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at",)

    def __str__(self):
        return f"{self.author_name}: {self.content[:30]}"
