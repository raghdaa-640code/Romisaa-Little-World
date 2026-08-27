from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password
from django.core.validators import FileExtensionValidator

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    private_pin_hash = models.CharField(max_length=128, blank=True)
    theme = models.CharField(max_length=10, choices=[("light","Light"),("dark","Dark")], default="light")

    def set_pin(self, raw):
        self.private_pin_hash = make_password(raw)
        self.save(update_fields=["private_pin_hash"])

    def check_pin(self, raw):
        return bool(self.private_pin_hash) and check_password(raw, self.private_pin_hash)

class Album(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="albums")
    name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Photo(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="photos")
    album = models.ForeignKey(Album, on_delete=models.SET_NULL, null=True, blank=True, related_name="photos")
    image = models.ImageField(upload_to="photos/%Y/%m/", validators=[FileExtensionValidator(["jpg","jpeg","png","webp"])])
    title = models.CharField(max_length=160, blank=True)
    is_private = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title or self.image.name

class DiaryEntry(models.Model):
    MOODS = [("😊","سعيدة"),("❤️","حب"),("😔","حزينة"),("😴","نعسانة"),("😍","مبسوطة")]
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="diary_entries")
    date = models.DateField()
    title = models.CharField(max_length=180)
    content = models.TextField()
    mood = models.CharField(max_length=8, blank=True, choices=MOODS)
    tags = models.CharField(max_length=300, blank=True)
    is_private = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["-date", "-created_at"]

class Event(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="events")
    title = models.CharField(max_length=180)
    start = models.DateTimeField()
    end = models.DateTimeField()
    description = models.TextField(blank=True)
    kind = models.CharField(max_length=50, default="other")
    icon = models.CharField(max_length=8, default="✨")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["start"]

class QuoteCategory(models.Model):
    name = models.CharField(max_length=80, unique=True)
    def __str__(self): return self.name

class DynamicQuote(models.Model):
    text = models.CharField(max_length=300)
    category = models.ForeignKey(QuoteCategory, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.BooleanField(default=True)
    time_from = models.TimeField(null=True, blank=True)
    time_to = models.TimeField(null=True, blank=True)
    def __str__(self): return self.text

class QuoteHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quote = models.ForeignKey(DynamicQuote, on_delete=models.CASCADE)
    shown_at = models.DateTimeField(auto_now_add=True)
