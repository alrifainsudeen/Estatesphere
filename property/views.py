from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.http import JsonResponse
from .models import Property, PropertyImage, Enquiry, VisitSchedule
from .forms import PropertyForm, EnquiryForm, VisitScheduleForm


# ── PUBLIC VIEWS ────────────────────────────────────────────────────────────

def home(request):
    featured = Property.objects.filter(status='approved', is_featured=True).order_by('-created_at')[:6]
    recent = Property.objects.filter(status='approved').order_by('-created_at')[:8]
    cities = Property.objects.filter(status='approved').values_list('city', flat=True).distinct()
    stats = {
        'total': Property.objects.filter(status='approved').count(),
        'for_sale': Property.objects.filter(status='approved', listing_type='sale').count(),
        'for_rent': Property.objects.filter(status='approved', listing_type='rent').count(),
    }
    return render(request, 'property/home.html', {
        'featured': featured,
        'recent': recent,
        'cities': cities,
        'stats': stats,
    })


def listings(request):
    props = Property.objects.filter(status='approved')
    q = request.GET.get('q', '')
    city = request.GET.get('city', '')
    property_type = request.GET.get('property_type', '')
    listing_type = request.GET.get('listing_type', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    min_area = request.GET.get('min_area', '')
    max_area = request.GET.get('max_area', '')
    bedrooms = request.GET.get('bedrooms', '')

    if q:
        props = props.filter(Q(title__icontains=q) | Q(city__icontains=q) | Q(address__icontains=q))
    if city:
        props = props.filter(city__icontains=city)
    if property_type:
        props = props.filter(property_type=property_type)
    if listing_type:
        props = props.filter(listing_type=listing_type)
    if min_price:
        props = props.filter(price__gte=min_price)
    if max_price:
        props = props.filter(price__lte=max_price)
    if min_area:
        props = props.filter(area_sqft__gte=min_area)
    if max_area:
        props = props.filter(area_sqft__lte=max_area)
    if bedrooms:
        props = props.filter(bedrooms=bedrooms)

    cities = Property.objects.filter(status='approved').values_list('city', flat=True).distinct()
    context = {
        'properties': props,
        'cities': cities,
        'filters': request.GET,
        'count': props.count(),
    }
    return render(request, 'property/listings.html', context)


def property_detail(request, pk):
    prop = get_object_or_404(Property, pk=pk, status='approved')
    # Increment view count
    Property.objects.filter(pk=pk).update(view_count=prop.view_count + 1)
    prop.refresh_from_db()

    # Price comparison: same city, same type, approved
    comparables = Property.objects.filter(
        city=prop.city, property_type=prop.property_type, status='approved'
    ).exclude(pk=pk)
    avg_price = comparables.aggregate(avg=Avg('price'))['avg']

    enquiry_form = EnquiryForm()
    images = prop.images.all()
    demand = prop.get_demand()

    if request.method == 'POST':
        enquiry_form = EnquiryForm(request.POST)
        if enquiry_form.is_valid():
            enq = enquiry_form.save(commit=False)
            enq.property = prop
            if request.user.is_authenticated:
                enq.sender = request.user
            enq.save()
            messages.success(request, '✅ Enquiry sent! The owner will contact you shortly.')
            return redirect('property_detail', pk=pk)

    return render(request, 'property/property_detail.html', {
        'property': prop,
        'images': images,
        'enquiry_form': enquiry_form,
        'avg_price': avg_price,
        'comparables_count': comparables.count(),
        'demand': demand,
    })


# ── PROPERTY CRUD (Owner / Agent) ────────────────────────────────────────────

@login_required
def add_property(request):
    if request.user.role not in ['owner', 'agent'] and not request.user.is_staff:
        messages.error(request, 'Only owners and agents can list properties.')
        return redirect('home')

    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES)
        images = request.FILES.getlist('images')
        if form.is_valid():
            prop = form.save(commit=False)
            prop.owner = request.user
            prop.save()
            for i, img in enumerate(images):
                PropertyImage.objects.create(property=prop, image=img, is_primary=(i == 0))
            messages.success(request, '🏠 Property submitted for approval!')
            return redirect('my_properties')
    else:
        form = PropertyForm()
    return render(request, 'property/add_property.html', {'form': form})


@login_required
def edit_property(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    if prop.owner != request.user and not request.user.is_staff:
        messages.error(request, 'Permission denied.')
        return redirect('my_properties')

    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES, instance=prop)
        images = request.FILES.getlist('images')
        if form.is_valid():
            prop = form.save()
            for i, img in enumerate(images):
                PropertyImage.objects.create(property=prop, image=img, is_primary=False)
            messages.success(request, 'Property updated successfully.')
            return redirect('my_properties')
    else:
        form = PropertyForm(instance=prop)
    return render(request, 'property/edit_property.html', {'form': form, 'property': prop})


@login_required
def delete_property(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    if prop.owner != request.user and not request.user.is_staff:
        messages.error(request, 'Permission denied.')
        return redirect('my_properties')
    if request.method == 'POST':
        prop.delete()
        messages.success(request, 'Property deleted.')
        return redirect('my_properties')
    return render(request, 'property/delete_property.html', {'property': prop})


@login_required
def my_properties(request):
    if request.user.is_staff:
        props = Property.objects.all().order_by('-created_at')
    else:
        props = Property.objects.filter(owner=request.user).order_by('-created_at')
    return render(request, 'property/my_properties.html', {'properties': props})


# ── ENQUIRY / LEADS ─────────────────────────────────────────────────────────

@login_required
def my_enquiries(request):
    enquiries = Enquiry.objects.filter(sender=request.user).select_related('property')
    return render(request, 'property/my_enquiries.html', {'enquiries': enquiries})


@login_required
def manage_leads(request):
    if request.user.is_staff:
        leads = Enquiry.objects.all().select_related('property', 'sender')
    else:
        leads = Enquiry.objects.filter(property__owner=request.user).select_related('property', 'sender')
    return render(request, 'property/manage_leads.html', {'leads': leads})


@login_required
def update_lead_status(request, pk):
    enquiry = get_object_or_404(Enquiry, pk=pk)
    if enquiry.property.owner != request.user and not request.user.is_staff:
        messages.error(request, 'Permission denied.')
        return redirect('manage_leads')
    new_status = request.POST.get('status')
    if new_status in ['new', 'contacted', 'closed']:
        enquiry.status = new_status
        enquiry.save()
    return redirect('manage_leads')


@login_required
def schedule_visit(request, enquiry_pk):
    enquiry = get_object_or_404(Enquiry, pk=enquiry_pk)
    if enquiry.property.owner != request.user and not request.user.is_staff:
        messages.error(request, 'Permission denied.')
        return redirect('manage_leads')
    if request.method == 'POST':
        form = VisitScheduleForm(request.POST)
        if form.is_valid():
            visit = form.save(commit=False)
            visit.enquiry = enquiry
            visit.save()
            messages.success(request, '📅 Visit scheduled successfully!')
            return redirect('manage_leads')
    else:
        form = VisitScheduleForm()
    return render(request, 'property/schedule_visit.html', {'form': form, 'enquiry': enquiry})


# ── ANALYTICS ────────────────────────────────────────────────────────────────

@login_required
def analytics_dashboard(request):
    if request.user.is_staff:
        props = Property.objects.all()
    else:
        if request.user.role not in ['owner', 'agent']:
            messages.error(request, 'Access denied.')
            return redirect('home')
        props = Property.objects.filter(owner=request.user)

    analytics_data = []
    for p in props:
        analytics_data.append({
            'title': p.title,
            'city': p.city,
            'views': p.view_count,
            'enquiries': p.enquiries.count(),
            'demand': p.get_demand(),
            'pk': p.pk,
        })

    total_views = sum(d['views'] for d in analytics_data)
    total_leads = sum(d['enquiries'] for d in analytics_data)
    return render(request, 'property/analytics.html', {
        'analytics_data': analytics_data,
        'total_views': total_views,
        'total_leads': total_leads,
        'props_count': len(analytics_data),
    })


# ── ADMIN PANEL ───────────────────────────────────────────────────────────────

@login_required
def admin_panel(request):
    if not (request.user.is_staff or request.user.role == 'admin'):
        messages.error(request, 'Admin access required.')
        return redirect('home')

    pending = Property.objects.filter(status='pending').order_by('-created_at')
    approved = Property.objects.filter(status='approved')
    rejected = Property.objects.filter(status='rejected')
    from accounts.models import CustomUser
    context = {
        'pending': pending,
        'approved_count': approved.count(),
        'rejected_count': rejected.count(),
        'total_users': CustomUser.objects.count(),
        'total_enquiries': Enquiry.objects.count(),
        'total_views': sum(p.view_count for p in Property.objects.all()),
    }
    return render(request, 'property/admin_panel.html', context)


@login_required
def approve_property(request, pk):
    if not (request.user.is_staff or request.user.role == 'admin'):
        messages.error(request, 'Admin access required.')
        return redirect('home')
    prop = get_object_or_404(Property, pk=pk)
    prop.status = 'approved'
    prop.is_verified = True
    prop.save()
    messages.success(request, f'✅ "{prop.title}" approved and verified.')
    return redirect('admin_panel')


@login_required
def reject_property(request, pk):
    if not (request.user.is_staff or request.user.role == 'admin'):
        messages.error(request, 'Admin access required.')
        return redirect('home')
    prop = get_object_or_404(Property, pk=pk)
    note = request.POST.get('admin_note', '')
    prop.status = 'rejected'
    prop.admin_note = note
    prop.save()
    messages.warning(request, f'❌ "{prop.title}" rejected.')
    return redirect('admin_panel')


@login_required
def toggle_featured(request, pk):
    if not (request.user.is_staff or request.user.role == 'admin'):
        messages.error(request, 'Admin access required.')
        return redirect('home')
    prop = get_object_or_404(Property, pk=pk)
    prop.is_featured = not prop.is_featured
    prop.save()
    return redirect('admin_panel')


@login_required
def dashboard_redirect(request):
    from accounts.views import dashboard_view
    return dashboard_view(request)