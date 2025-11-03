from django.contrib.auth import authenticate, login, logout
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect


def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'GET':
        if request.user.is_authenticated:
            return redirect('main_app:recipes')
        return render(request, 'accounts/user-login.html')

    username = request.POST['username']
    password = request.POST['password']

    user = authenticate(request, username=username, password=password)

    if user is not None:
        login(request, user)
        return redirect('main_app:recipes')

    return render(request, 'accounts/user-login.html', {'error': 'Пароль или логин неверны'})


def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect('main_app:recipes')
