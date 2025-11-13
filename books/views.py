from django.conf import settings
from django.contrib import messages
from django.core.mail import BadHeaderError, send_mail
from django.db.models import Avg
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify

from .forms import ContactForm, ChatMessageForm
from .models import Book, Review, ChatMessage

def index_page(request):
    books = Book.objects.prefetch_related("review_set").all()
    average_rating = Review.objects.aggregate(avg_rating=Avg("rating"))["avg_rating"]
    context = {
        "books": books,
        "total_books": books.count(),
        "average_rating": round(average_rating, 2) if average_rating is not None else None,
    }
    return render(request, "index.html", context)


def books_after_2000(request):
    books = Book.objects.prefetch_related("review_set").filter(published_year__gt=2000).order_by("published_year")
    return render(request, "books_after_2000.html", {"books": books})


def books_with_high_rating(request):
    books = (
        Book.objects.annotate(avg_rating=Avg("review__rating"))
        .filter(avg_rating__gt=9)
        .prefetch_related("review_set")
        .order_by("-avg_rating", "title")
    )
    return render(request, "books_high_rating.html", {"books": books})


def genre_browser(request):
    genre_names = (
        Book.objects.exclude(genre="")
        .order_by("genre")
        .values_list("genre", flat=True)
        .distinct()
    )
    genres = [
        {"label": genre, "slug": slugify(genre)}
        for genre in genre_names
    ]

    selected_slug = request.GET.get("genre")
    selected_label = None
    books = None

    if selected_slug:
        slug_map = {item["slug"]: item["label"] for item in genres}
        selected_label = slug_map.get(selected_slug)
        if selected_label:
            books = (
                Book.objects.filter(genre__iexact=selected_label)
                .prefetch_related("review_set")
                .order_by("title")
            )

    context = {
        "genres": genres,
        "selected_slug": selected_slug,
        "selected_label": selected_label,
        "books": books,
    }
    return render(request, "genre_browser.html", context)


def books_by_genre(request, genre_slug):
    genre_names = (
        Book.objects.exclude(genre="")
        .order_by("genre")
        .values_list("genre", flat=True)
        .distinct()
    )
    slug_map = {slugify(name): name for name in genre_names}
    genre_label = slug_map.get(genre_slug)

    if not genre_label:
        raise Http404("Ժանրը չի գտնվել")

    books = (
        Book.objects.filter(genre__iexact=genre_label)
        .prefetch_related("review_set")
        .order_by("title")
    )

    return render(
        request,
        "books_by_genre.html",
        {"books": books, "genre_label": genre_label, "genre_slug": genre_slug},
    )


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.prefetch_related("review_set"), pk=pk)
    reviews = book.review_set.all().order_by("-rating", "reviewer_name")
    average_rating = reviews.aggregate(avg_rating=Avg("rating"))["avg_rating"]
    context = {
        "book": book,
        "reviews": reviews,
        "average_rating": round(average_rating, 2) if average_rating is not None else None,
        "total_reviews": reviews.count(),
    }
    return render(request, "book_detail.html", context)


def contact(request):
    recipient = getattr(settings, "CONTACT_EMAIL", settings.EMAIL_HOST_USER)
    if not recipient or not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
        messages.error(
            request,
            "Սերվերի SMTP կարգավորումները ամբողջական չեն։ Խնդրում ենք կապ հաստատել ադմինիստրատորի հետ։",
        )
        return render(request, "contact.html", {"form": ContactForm()})

    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            subject = f"Գրադարանի հաղորդագրություն՝ {form.cleaned_data['name']}"
            message = form.cleaned_data["message"]
            sender_email = settings.EMAIL_HOST_USER
            reply_to = form.cleaned_data["email"]
            try:
                send_mail(
                    subject,
                    message,
                    sender_email,
                    [recipient],
                    fail_silently=False,
                    headers={"Reply-To": reply_to},
                )
            except BadHeaderError:
                messages.error(request, "Սխալ վերնագիր. նամակը չի ուղարկվել։")
            except Exception as exc:
                messages.error(
                    request,
                    "Չհաջողվեց ուղարկել նամակը։ Ստուգեք Gmail կարգավորումները և կրկին փորձեք։",
                )
            else:
                messages.success(request, "Նամակը հաջողությամբ ուղարկվեց։")
                return redirect("contact")
    else:
        form = ContactForm()

    return render(request, "contact.html", {"form": form})


def chat_assistant(request):
    if not request.session.session_key:
        request.session.save()
    session_key = request.session.session_key
    visitor_name = request.session.get("chat_name", "")

    messages_qs = ChatMessage.objects.filter(session_key=session_key)

    if request.method == "POST":
        form = ChatMessageForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"].strip() or visitor_name or "Հյուր"
            request.session["chat_name"] = name
            ChatMessage.objects.create(
                session_key=session_key,
                author_name=name,
                content=form.cleaned_data["message"].strip(),
                is_staff=False,
            )
            messages.success(request, "Ձեր հաղորդագրությունը ուղարկվեց օնլայն օգնականին։")
            return redirect("chat_assistant")
    else:
        initial = {"name": visitor_name}
        form = ChatMessageForm(initial=initial)

    context = {
        "form": form,
        "chat_messages": messages_qs,
        "visitor_name": visitor_name or None,
    }
    return render(request, "chat_assistant.html", context)