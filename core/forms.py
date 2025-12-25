from django import forms
from .models import Enquiry, ServiceImage

class ContactForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ('name', 'email', 'message')

class ServiceImageForm(forms.ModelForm):
    class Meta:
        model = ServiceImage
        fields = ('label', 'image')
