import random
import time
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password

def user_register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, "Registration successful. Please login.")
        return redirect('login')

    return render(request, 'accounts/register.html')


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials")
            return redirect('login')

    return render(request, 'accounts/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def dashboard(request):
    return render(request, 'tasks/dashboard.html')



def forgot_password(request):
    if request.method == 'POST':
        username = request.POST['username']
        user = User.objects.filter(username=username).first()

        if user:
            otp = random.randint(100000, 999999)
            request.session['reset_otp'] = str(otp)
            request.session['reset_user'] = username
            request.session['otp_time'] = int(time.time())  
            # TODO:
            print("Demo OTP:", otp) 
            messages.info(request, f"Your OTP (demo): {otp}")  

            return redirect('verify_otp')
        else:
            messages.error(request, "User not found")

    return render(request, 'accounts/forgot_password.html')


def verify_otp(request):
    otp = request.session.get('reset_otp')
    otp_time = request.session.get('otp_time')

    if request.method == 'POST':
        entered_otp = request.POST['otp']

        if int(time.time()) - otp_time > 300:
            messages.error(request, "OTP expired. Try again.")
            return redirect('forgot_password')

        if entered_otp == otp:
            return redirect('reset_password')
        else:
            messages.error(request, "Invalid OTP")

    return render(request, 'accounts/verify_otp.html')


def reset_password(request):
    if request.method == 'POST':
        password = request.POST['password']
        username = request.session.get('reset_user')

        user = User.objects.get(username=username)
        user.password = make_password(password)
        user.save()

        request.session.flush()

        messages.success(request, "Password reset successful")
        return redirect('login')

    return render(request, 'accounts/reset_password.html')
