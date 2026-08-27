from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from core import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.dashboard, name="dashboard"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("memories/", views.memories, name="memories"),
    path("memories/upload/", views.upload_photos, name="upload_photos"),
    path("memories/photo/<int:photo_id>/", views.photo_detail, name="photo_detail"),
    path("memories/photo/<int:photo_id>/private/", views.private_photo, name="private_photo"),
    path("memories/photo/<int:photo_id>/delete/", views.delete_photo, name="delete_photo"),
    path("albums/create/", views.create_album, name="create_album"),
    path("albums/<int:album_id>/delete/", views.delete_album, name="delete_album"),
    path("private/", views.private_area, name="private"),
    path("private/pin/", views.private_pin, name="private_pin"),
    path("private/lock/", views.lock_private, name="lock_private"),
    path("diary/", views.diary, name="diary"),
    path("diary/new/", views.diary_new, name="diary_new"),
    path("diary/<int:entry_id>/edit/", views.diary_edit, name="diary_edit"),
    path("diary/<int:entry_id>/delete/", views.diary_delete, name="diary_delete"),
    path("calendar/", views.calendar_view, name="calendar"),
    path("calendar/events/", views.events_json, name="events_json"),
    path("calendar/events/create/", views.create_event, name="create_event"),
    path("calendar/events/<int:event_id>/delete/", views.delete_event, name="delete_event"),
    path("quote/next/", views.next_quote, name="next_quote"),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
