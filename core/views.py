from datetime import datetime, date, timedelta
import mimetypes, os, random
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import LoginForm, AlbumForm, PhotoUploadForm, DiaryForm, EventForm, PinForm
from .models import Profile, Album, Photo, DiaryEntry, Event, DynamicQuote
from .utils import choose_quote

def ensure_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile

def login_view(request):
    if request.user.is_authenticated: return redirect("dashboard")
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = authenticate(request, username=form.cleaned_data["username"], password=form.cleaned_data["password"])
        if user:
            login(request, user)
            ensure_profile(user)
            return redirect("dashboard")
        form.add_error(None, "اسم المستخدم أو كلمة المرور غير صحيحة.")
    return render(request, "login.html", {"form":form})

@login_required
def logout_view(request):
    logout(request); return redirect("login")

@login_required
def dashboard(request):
    quote = choose_quote(request.user)
    latest = Photo.objects.filter(owner=request.user, is_private=False).select_related("album")[:8]
    old = Photo.objects.filter(owner=request.user, is_private=False, uploaded_at__month=timezone.localdate().month, uploaded_at__day=timezone.localdate().day).exclude(uploaded_at__year=timezone.localdate().year).order_by("-uploaded_at").first()
    counts = {
        "photos": Photo.objects.filter(owner=request.user).count(),
        "albums": Album.objects.filter(owner=request.user).count(),
        "diary": DiaryEntry.objects.filter(owner=request.user).count(),
        "events": Event.objects.filter(owner=request.user, start__gte=timezone.now()).count(),
    }
    return render(request, "dashboard.html", {"quote":quote,"latest":latest,"old":old,"counts":counts})

@login_required
def memories(request):
    photos = Photo.objects.filter(owner=request.user, is_private=False).select_related("album")
    albums = Album.objects.filter(owner=request.user)
    album_id = request.GET.get("album", "").strip()
    if album_id.isdigit():
        photos = photos.filter(album_id=int(album_id), album__owner=request.user)
    return render(request, "memories.html", {"photos":photos,"albums":albums,"album_form":AlbumForm(),"photo_form":PhotoUploadForm()})

@login_required
@require_POST
def create_album(request):
    form=AlbumForm(request.POST)
    if form.is_valid():
        album=form.save(commit=False); album.owner=request.user; album.save()
        messages.success(request,"اتعمل الألبوم بنجاح ✨")
    else: messages.error(request,"اسم الألبوم غير صالح.")
    return redirect("memories")

@login_required
@require_POST
def delete_album(request, album_id):
    album=get_object_or_404(Album,id=album_id,owner=request.user); album.delete()
    messages.success(request,"تم حذف الألبوم.")
    return redirect("memories")

@login_required
@require_POST
def upload_photos(request):
    files=request.FILES.getlist("image")
    album_id=request.POST.get("album")
    album=Album.objects.filter(id=album_id,owner=request.user).first() if album_id else None
    if not files:
        messages.error(request,"اختاري صورة واحدة على الأقل.")
        return redirect("memories")
    allowed_ext = {".jpg", ".jpeg", ".png", ".webp"}
    for f in files:
        ext = os.path.splitext(f.name)[1].lower()
        if f.size > 10*1024*1024 or ext not in allowed_ext:
            messages.error(request, f"تم رفض ملف: {f.name}")
            continue
        # Verify the actual image can be decoded by Pillow before saving.
        try:
            from PIL import Image
            pos = f.tell()
            with Image.open(f) as im:
                im.verify()
            f.seek(pos)
        except Exception:
            messages.error(request, f"الملف ليس صورة صالحة: {f.name}")
            continue
        Photo.objects.create(owner=request.user,album=album,image=f,title=request.POST.get("title",""),is_private=request.POST.get("is_private")=="on")
    messages.success(request,"تم رفع الصور بنجاح 💕")
    return redirect("memories")

@login_required
def photo_detail(request, photo_id):
    p=get_object_or_404(Photo,id=photo_id,owner=request.user)
    if p.is_private and not request.session.get("private_unlocked"): return redirect("private")
    return render(request,"photo_detail.html",{"photo":p})

@login_required
def private_photo(request, photo_id):
    p=get_object_or_404(Photo,id=photo_id,owner=request.user,is_private=True)
    if not request.session.get("private_unlocked"): raise Http404()
    if not p.image.storage.exists(p.image.name): raise Http404()
    response=FileResponse(p.image.open("rb"), content_type=mimetypes.guess_type(p.image.name)[0] or "application/octet-stream")
    response["Cache-Control"]="private, no-store"
    return response

@login_required
@require_POST
def delete_photo(request, photo_id):
    p=get_object_or_404(Photo,id=photo_id,owner=request.user); p.image.delete(save=False); p.delete()
    messages.success(request,"تم حذف الصورة.")
    return redirect("memories")

@login_required
def lock_private(request):
    request.session["private_unlocked"] = False
    return redirect("private")

@login_required
def private_area(request):
    ensure_profile(request.user)
    if request.method=="POST":
        form=PinForm(request.POST)
        if form.is_valid():
            ensure_profile(request.user).set_pin(form.cleaned_data["pin"])
            request.session["private_unlocked"]=True
            messages.success(request,"تم حفظ الـ PIN وفتح القسم الخاص 🔒")
            return redirect("private")
    else: form=PinForm()
    if not request.session.get("private_unlocked"):
        return render(request,"private.html",{"locked":True,"form":form})
    photos=Photo.objects.filter(owner=request.user,is_private=True)
    diary=DiaryEntry.objects.filter(owner=request.user,is_private=True)
    return render(request,"private.html",{"locked":False,"photos":photos,"diary":diary,"form":form})

@login_required
@require_POST
def private_pin(request):
    form=PinForm(request.POST)
    if form.is_valid() and ensure_profile(request.user).check_pin(form.cleaned_data["pin"]):
        request.session["private_unlocked"]=True
        return redirect("private")
    messages.error(request,"الـ PIN غير صحيح.")
    return redirect("private")

@login_required
def diary(request):
    q=request.GET.get("q","").strip()
    entries=DiaryEntry.objects.filter(owner=request.user)
    if q: entries=entries.filter(title__icontains=q) | entries.filter(content__icontains=q) | entries.filter(tags__icontains=q)
    return render(request,"diary.html",{"entries":entries.distinct(),"q":q})

@login_required
def diary_new(request):
    form=DiaryForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        e=form.save(commit=False); e.owner=request.user; e.save()
        messages.success(request,"اتحفظت يوميتك ❤️"); return redirect("diary")
    return render(request,"diary_form.html",{"form":form,"title":"يومية جديدة ✨"})

@login_required
def diary_edit(request,entry_id):
    e=get_object_or_404(DiaryEntry,id=entry_id,owner=request.user)
    if e.is_private and not request.session.get("private_unlocked"): return redirect("private")
    form=DiaryForm(request.POST or None,instance=e)
    if request.method=="POST" and form.is_valid(): form.save(); messages.success(request,"تم تعديل اليومية."); return redirect("diary")
    return render(request,"diary_form.html",{"form":form,"title":"تعديل اليومية"})

@login_required
@require_POST
def diary_delete(request,entry_id):
    e=get_object_or_404(DiaryEntry,id=entry_id,owner=request.user); e.delete(); messages.success(request,"تم حذف اليومية."); return redirect("diary")

@login_required
def calendar_view(request):
    return render(request,"calendar.html")

@login_required
def events_json(request):
    start=request.GET.get("start"); end=request.GET.get("end")
    qs=Event.objects.filter(owner=request.user)
    if start: qs=qs.filter(end__gte=start)
    if end: qs=qs.filter(start__lte=end)
    return JsonResponse([{"id":e.id,"title":f"{e.icon} {e.title}","start":e.start.isoformat(),"end":e.end.isoformat()} for e in qs],safe=False)

@login_required
@require_POST
def create_event(request):
    form=EventForm(request.POST)
    if form.is_valid():
        e=form.save(commit=False)
        if e.end <= e.start:
            form.add_error("end","وقت النهاية يجب أن يكون بعد البداية.")
        else:
            conflict=Event.objects.filter(owner=request.user,start__lt=e.end,end__gt=e.start).first()
            if conflict:
                return JsonResponse({"ok":False,"conflict":True,"message":f"⚠️ عندك بالفعل موعد: {conflict.icon} {conflict.title} — {timezone.localtime(conflict.start).strftime('%I:%M %p')} إلى {timezone.localtime(conflict.end).strftime('%I:%M %p')}"},status=409)
            e.owner=request.user; e.save()
            return JsonResponse({"ok":True})
    return JsonResponse({"ok":False,"errors":form.errors},status=400)

@login_required
@require_POST
def delete_event(request,event_id):
    get_object_or_404(Event,id=event_id,owner=request.user).delete()
    return JsonResponse({"ok":True})

@login_required
def next_quote(request):
    q=choose_quote(request.user)
    return JsonResponse({"text":q.text if q else "إنتِ جميلة بطريقتك الخاصة ❤️"})

def _base_date(request):
    raw=request.GET.get("date")
    try: return date.fromisoformat(raw) if raw else timezone.localdate()
    except ValueError: return timezone.localdate()
