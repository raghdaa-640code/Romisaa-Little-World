from django.contrib import admin
from .models import Profile, Album, Photo, DiaryEntry, Event, QuoteCategory, DynamicQuote, QuoteHistory

admin.site.register(Profile)
admin.site.register(Album)
@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ("title","owner","album","is_private","uploaded_at")
    list_filter = ("is_private","album")
admin.site.register(DiaryEntry)
admin.site.register(Event)
admin.site.register(QuoteCategory)
@admin.register(DynamicQuote)
class DynamicQuoteAdmin(admin.ModelAdmin):
    list_display = ("text","category","active","time_from","time_to")
    list_filter = ("active","category")
admin.site.register(QuoteHistory)
