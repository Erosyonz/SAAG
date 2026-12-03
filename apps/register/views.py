import uuid

from django.core.files.storage import default_storage

from django.contrib import messages
from django.shortcuts import redirect, render

from apps.accounts.models import Account

MAX_PHOTO_SIZE_BYTES = 5 * 1024 * 1024
ALLOWED_PHOTO_TYPES = ("image/png", "image/jpeg")


def save_avatar_photo(photo_file, username):
    """Saves the photo in media/avatars and returns its link (like /media/avatars/xyz.jpg)."""
    file_extension = "png" if photo_file.content_type == "image/png" else "jpg"
    file_name = f"avatars/{username}-{uuid.uuid4().hex}.{file_extension}"

    saved_path = default_storage.save(file_name, photo_file)
    return default_storage.url(saved_path)


def account_register(request):
    if request.method != 'POST':
        return render(request, 'register/register.html', {'form_data': {}})

    form_data = {
        'first_name': request.POST.get('first_name', '').strip(),
        'last_name': request.POST.get('last_name', '').strip(),
        'username': request.POST.get('username', '').strip(),
        'email': request.POST.get('email', '').strip(),
        'bio': request.POST.get('bio', '').strip(),
    }
    password = request.POST.get('password')
    confirm_password = request.POST.get('confirm_password')
    photo_file = request.FILES.get('photo')

    def show_error(message):
        messages.error(request, message)
        return render(request, 'register/register.html', {'form_data': form_data})

    if password != confirm_password:
        return show_error('Passwords do not match.')

    if Account.objects.filter(username=form_data['username']).exists():
        return show_error('Username already exists.')

    if Account.objects.filter(email=form_data['email']).exists():
        return show_error('Email already used.')

    if photo_file:
        if photo_file.content_type not in ALLOWED_PHOTO_TYPES:
            return show_error('Photo must be a PNG or JPG.')
        if photo_file.size > MAX_PHOTO_SIZE_BYTES:
            return show_error('Photo must be 5 MB or smaller.')

    photo_url = save_avatar_photo(photo_file, form_data['username']) if photo_file else ''

    Account.objects.create_user(
        username=form_data['username'],
        email=form_data['email'],
        password=password,
        first_name=form_data['first_name'],
        last_name=form_data['last_name'],
        bio=form_data['bio'],
        profile=photo_url,
    )

    messages.success(request, "Account created successfully!")
    return redirect('login')