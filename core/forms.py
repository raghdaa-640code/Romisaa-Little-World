from django import forms
from .models import Album, Photo, DiaryEntry, Event

class LoginForm(forms.Form):
    username = forms.CharField(label="اسم المستخدم")
    password = forms.CharField(label="كلمة المرور", widget=forms.PasswordInput)

class AlbumForm(forms.ModelForm):
    class Meta:
        model = Album
        fields = ["name"]
        labels = {"name":"اسم الألبوم"}

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class PhotoUploadForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ["image","title","album","is_private"]
        widgets = {"image": MultipleFileInput(attrs={"multiple": True})}

class DiaryForm(forms.ModelForm):
    class Meta:
        model = DiaryEntry
        fields = ["date","title","content","mood","tags","is_private"]
        widgets = {"date": forms.DateInput(attrs={"type":"date"}), "content": forms.Textarea(attrs={"rows":8})}

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["title","start","end","description","kind","icon"]
        widgets = {
            "start": forms.DateTimeInput(attrs={"type":"datetime-local"}),
            "end": forms.DateTimeInput(attrs={"type":"datetime-local"}),
        }

class PinForm(forms.Form):
    pin = forms.CharField(label="PIN", min_length=4, max_length=20, widget=forms.PasswordInput)
