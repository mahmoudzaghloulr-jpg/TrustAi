from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from urllib.parse import urlsplit
import re

app = FastAPI(title="TRUST AI API", version="0.1.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=False,
    allow_methods=["*"], allow_headers=["*"]
)

class AnalyzeRequest(BaseModel):
    type: str = Field(pattern="^(message|link|image)$")
    content: str = Field(min_length=1, max_length=12000)
    language: str = "ar"

@app.get("/health")
def health():
    return {"status": "ok", "mode": "demo"}

@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    text = req.content.lower()
    reasons = []
    score = 5

    indicators = [
        (r"كلمة المرور|password|رمز التحقق|otp|verification code", 35, "طلب كلمة مرور أو رمز تحقق"),
        (r"اربح|فزت|جائزة|ربحت|winner|prize|free gift", 20, "وعد بجائزة أو مكافأة غير متوقعة"),
        (r"عاجل|فوراً|خلال دقائق|urgent|immediately|act now", 15, "ضغط للاستجابة بسرعة"),
        (r"حوّل|تحويل|رسوم شحن|ادفع الآن|transfer money|payment", 20, "طلب دفع أو تحويل أموال"),
        (r"bit\\.ly|tinyurl|t\\.co|goo\\.gl", 20, "رابط مختصر يخفي الوجهة الحقيقية"),
    ]
    for pattern, points, reason in indicators:
        if re.search(pattern, text):
            score += points
            reasons.append(reason)

    if req.type == "link":
        raw = req.content.strip()
        candidate = raw if "://" in raw else "https://" + raw
        try:
            parsed = urlsplit(candidate)
            host = (parsed.hostname or "").lower()
            valid_host = bool(host and "." in host and " " not in host)
        except ValueError:
            parsed, host, valid_host = None, "", False
        if not valid_host:
            score += 25
            reasons.append("تعذر تمييز اسم نطاق صالح")
        if host.startswith("xn--") or ".xn--" in host:
            score += 15
            reasons.append("اسم نطاق دولي قد يُستخدم لمحاكاة أسماء المواقع")
        if parsed is None or parsed.scheme.lower() != "https":
            score += 10
            reasons.append("الرابط لا يستخدم HTTPS")

    score = min(score, 100)
    if score >= 60:
        risk = "مرتفع"
    elif score >= 30:
        risk = "متوسط"
    else:
        risk = "منخفض مبدئياً"

    if not reasons:
        reasons = ["لم تظهر مؤشرات شائعة ضمن الفحص التجريبي."]
    advice = [
        "لا تشارك كلمة المرور أو رمز التحقق مع أي شخص.",
        "افتح الموقع الرسمي بكتابته بنفسك بدلاً من الضغط على رابط مجهول.",
        "لا تحول أموالاً قبل التحقق من الجهة عبر قناة مستقلة."
    ]
    return {
        "risk": risk, "score": score, "reasons": reasons,
        "advice": advice, "demo": True,
        "disclaimer": "نتيجة تجريبية قائمة على مؤشرات أولية وليست حكماً مؤكداً."
    }
