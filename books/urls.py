from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_page, name="main_page"),
    path('books/after-2000/', views.books_after_2000, name="books_after_2000"),
    path('books/high-rating/', views.books_with_high_rating, name="books_high_rating"),
    path('books/genre/', views.genre_browser, name="genre_browser"),
    path('books/genre/<slug:genre_slug>/', views.books_by_genre, name="books_by_genre"),
    path('books/<int:pk>/', views.book_detail, name="book_detail"),
    path('contact/', views.contact, name="contact"),
    path('assistant/', views.chat_assistant, name="chat_assistant"),
]
