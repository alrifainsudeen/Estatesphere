from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileEditForm
from .models import CustomUser


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to EstateSphere, {user.username}! 🎉')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def dashboard_view(request):
    user = request.user
    context = {'user': user}
    if user.role == 'admin' or user.is_staff:
        from property.models import Property, Enquiry
        context['pending_count'] = Property.objects.filter(status='pending').count()
        context['total_properties'] = Property.objects.count()
        context['total_enquiries'] = Enquiry.objects.count()
        context['total_users'] = CustomUser.objects.count()
        context['recent_properties'] = Property.objects.order_by('-created_at')[:5]
    elif user.role in ['owner', 'agent']:
        from property.models import Property, Enquiry
        my_props = Property.objects.filter(owner=user)
        context['my_properties'] = my_props[:5]
        context['total_views'] = sum(p.view_count for p in my_props)
        context['total_leads'] = Enquiry.objects.filter(property__owner=user).count()
    else:
        from property.models import Enquiry
        context['my_enquiries'] = Enquiry.objects.filter(sender=user).select_related('property')[:5]
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html', {'profile_user': request.user})


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'accounts/edit_profile.html', {'form': form})
