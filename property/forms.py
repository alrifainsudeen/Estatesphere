from django import forms
from .models import Property, Enquiry, VisitSchedule

class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'title', 'description', 'property_type', 'listing_type',
            'price', 'area_sqft', 'address', 'city', 'state', 'pincode',
            'bedrooms', 'bathrooms', 'floors', 'parking', 'furnished',
            'verification_doc',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'address': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-control'})
            else:
                field.widget.attrs.update({'class': 'form-check-input'})


class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ['name', 'email', 'phone', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # add placeholders and bootstrap class to each field
        self.fields['name'].widget.attrs.update({'placeholder': 'Your name', 'class': 'form-control'})
        self.fields['email'].widget.attrs.update({'placeholder': 'Your email', 'class': 'form-control'})
        self.fields['phone'].widget.attrs.update({'placeholder': 'Phone number', 'class': 'form-control'})
        self.fields['message'].widget.attrs.update({'placeholder': 'Write your message...', 'class': 'form-control', 'rows': 4})


class VisitScheduleForm(forms.ModelForm):
    class Meta:
        model = VisitSchedule
        fields = ['visit_date', 'visit_time', 'notes']
        widgets = {
            'visit_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'visit_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }