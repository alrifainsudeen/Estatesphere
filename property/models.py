from django.db import models
from django.conf import settings
from django.utils import timezone

PROPERTY_TYPE_CHOICES = [
    ('residential', 'Residential'),
    ('commercial', 'Commercial'),
    ('land', 'Plot / Land'),
]

LISTING_TYPE_CHOICES = [
    ('sale', 'For Sale'),
    ('rent', 'For Rent'),
]

STATUS_CHOICES = [
    ('pending', 'Pending Approval'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
]

DEMAND_CHOICES = [
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High'),
]

ENQUIRY_STATUS_CHOICES = [
    ('new', 'New'),
    ('contacted', 'Contacted'),
    ('closed', 'Closed'),
]


class Property(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='properties'
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES, default='residential')
    listing_type = models.CharField(max_length=10, choices=LISTING_TYPE_CHOICES, default='sale')
    price = models.DecimalField(max_digits=14, decimal_places=2)
    area_sqft = models.DecimalField(max_digits=10, decimal_places=2)

    # Location
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10, blank=True)

    # Details (optional for land/commercial)
    bedrooms = models.PositiveIntegerField(null=True, blank=True)
    bathrooms = models.PositiveIntegerField(null=True, blank=True)
    floors = models.PositiveIntegerField(null=True, blank=True)
    parking = models.BooleanField(default=False)
    furnished = models.BooleanField(default=False)

    # Verification & status
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    is_verified = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    verification_doc = models.FileField(upload_to='verification_docs/', blank=True, null=True)
    admin_note = models.TextField(blank=True)

    # Analytics
    view_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Properties'

    def __str__(self):
        return f"{self.title} - {self.city}"

    def get_primary_image(self):
        img = self.images.filter(is_primary=True).first()
        if not img:
            img = self.images.first()
        return img

    def get_demand(self):
        enquiries = self.enquiries.count()
        if enquiries >= 10:
            return 'high'
        elif enquiries >= 4:
            return 'medium'
        return 'low'

    def price_per_sqft(self):
        if self.area_sqft and self.area_sqft > 0:
            return round(float(self.price) / float(self.area_sqft), 2)
        return 0


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='property_images/')
    is_primary = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.property.title}"


class Enquiry(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='enquiries')
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_enquiries',
        null=True, blank=True
    )
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    message = models.TextField()
    status = models.CharField(max_length=15, choices=ENQUIRY_STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Enquiries'

    def __str__(self):
        return f"Enquiry by {self.name} for {self.property.title}"


class VisitSchedule(models.Model):
    enquiry = models.OneToOneField(Enquiry, on_delete=models.CASCADE, related_name='visit')
    visit_date = models.DateField()
    visit_time = models.TimeField()
    notes = models.TextField(blank=True)
    confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Visit on {self.visit_date} for {self.enquiry.property.title}"
