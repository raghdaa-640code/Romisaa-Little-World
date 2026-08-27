from datetime import datetime, time
from django.db.models import Q
from django.utils import timezone
from .models import DynamicQuote, QuoteHistory

def choose_quote(user):
    now = timezone.localtime()
    qs = DynamicQuote.objects.filter(active=True).filter(
        Q(time_from__isnull=True) | Q(time_from__lte=now.time()),
        Q(time_to__isnull=True) | Q(time_to__gte=now.time()),
    )
    last = QuoteHistory.objects.filter(user=user).order_by("-shown_at").values_list("quote_id", flat=True).first()
    if last:
        alt = qs.exclude(id=last)
        if alt.exists(): qs = alt
    quote = qs.order_by("?").first()
    if quote:
        QuoteHistory.objects.create(user=user, quote=quote)
    return quote
