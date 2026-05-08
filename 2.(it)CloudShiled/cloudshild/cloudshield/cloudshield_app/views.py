from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import HttpResponse, Http404
from django.conf import settings
from django.utils.text import slugify
from urllib.parse import unquote
import os

from .models import File, ActivityLog
from .utils import encrypt_file, decrypt_file, is_malicious

# -------------------------------
# Auth Views
# -------------------------------

def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists'})

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        return redirect('login')

    return render(request, 'signup.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# -------------------------------
# Dashboard
# -------------------------------

@login_required
def dashboard(request):
    files = File.objects.filter(user=request.user).order_by('-uploaded_at')
    logs = ActivityLog.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'dashboard.html', {'files': files, 'logs': logs})


# -------------------------------
# File Upload
# -------------------------------

@login_required
def upload_file(request):
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']

        # Safe filename
        name, ext = os.path.splitext(uploaded_file.name)
        safe_name = slugify(name) + ext

        file_data = uploaded_file.read()

        # Check for malicious files
        if is_malicious(uploaded_file.name):
            ActivityLog.objects.create(
                user=request.user,
                action=f"Blocked malicious file upload: {uploaded_file.name}"
            )
            return render(request, 'upload.html', {'error': '⚠️ Malicious file detected! Upload blocked .(.sh,.exe is not authenticate domain)'})

        # Encrypt file
        encrypted_data = encrypt_file(file_data)

        # Save to MEDIA_ROOT
        file_path = os.path.join(settings.MEDIA_ROOT, safe_name)
        with open(file_path, 'wb') as f:
            f.write(encrypted_data)

        # Save to DB
        File.objects.create(user=request.user, file=safe_name, is_malicious=False)

        # Log activity
        ActivityLog.objects.create(user=request.user, action=f"Uploaded file: {safe_name}")

        return redirect('upload_success')

    return render(request, 'upload.html')


@login_required
def upload_success(request):
    return render(request, 'success.html')


# -------------------------------
# File Download
# -------------------------------

@login_required
def download_file(request, filename):
    filename = unquote(filename)
    file_path = os.path.join(settings.MEDIA_ROOT, filename)

    if not os.path.exists(file_path):
        raise Http404("File does not exist")

    with open(file_path, 'rb') as f:
        encrypted_data = f.read()

    # Decrypt
    decrypted_data = decrypt_file(encrypted_data)

    response = HttpResponse(decrypted_data, content_type='application/octet-stream')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    # Log
    ActivityLog.objects.create(user=request.user, action=f"Downloaded file: {filename}")

    return response


# -------------------------------
# Delete File
# -------------------------------

@login_required
def delete_file(request, file_id):
    try:
        # Verify ownership so users can't delete each other's files
        file_obj = File.objects.get(id=file_id, user=request.user)
        file_path = os.path.join(settings.MEDIA_ROOT, str(file_obj.file))

        # 1. Delete the physical file if it exists
        if os.path.exists(file_path):
            os.remove(file_path)

        # 2. Always delete the DB record if found
        file_name = str(file_obj.file)
        file_obj.delete()

        ActivityLog.objects.create(user=request.user, action=f"Deleted file: {file_name}")
        return redirect('dashboard')

    except File.DoesNotExist:
        return HttpResponse("File not found", status=404)
    
    
@login_required
def delete_log(request, log_id):
    try:
        # Ensure users can only delete their own logs
        log_obj = ActivityLog.objects.get(id=log_id, user=request.user)
        log_obj.delete()
        return redirect('dashboard')
    except ActivityLog.DoesNotExist:
        return HttpResponse("Log not found", status=404)
    
@login_required
def clear_logs(request):
    ActivityLog.objects.filter(user=request.user).delete()
    return redirect('dashboard')