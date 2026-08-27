from django.core.management.base import BaseCommand
from core.models import QuoteCategory, DynamicQuote

class Command(BaseCommand):
    help = "Seed starter quotes"
    def handle(self, *args, **kwargs):
        data = {
            "لطيفة": ["خدي نفس عميق... إنتِ بتعملي أحسن مما تتخيلي ✨","ابتسامتك ليها مكان هنا دايمًا ❤️"],
            "تشجيعية": ["خطوة صغيرة كل يوم بتوصلك لحاجة كبيرة 🌷","إنتِ قدها، واحدة واحدة وهتوصلي 💕"],
            "صباحية": ["صباح الخير يا روميساء ☀️ خلي يومك خفيف على قلبك."],
            "مسائية": ["خلص اليوم؟ تستحقي راحة جميلة وهادية 🌙"],
        }
        for cat, texts in data.items():
            c, _ = QuoteCategory.objects.get_or_create(name=cat)
            for text in texts:
                DynamicQuote.objects.get_or_create(text=text, category=c)
        self.stdout.write(self.style.SUCCESS("Starter quotes added."))
