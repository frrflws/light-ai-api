# LIGHT AI API

API بسيط وجاهز للتشغيل على Railway يقدّم نموذج **LIGHT AI 3B**
([huggingface.co/kaninielmolahen/LIGHT-AI-3B](https://huggingface.co/kaninielmolahen/LIGHT-AI-3B))
خلف HTTP، مع توكنات وصول لكل طلب.

## طريقة الطلب

```
POST https://<your-app>.up.railway.app/v1/chat
Authorization: Bearer <TOKEN>
Content-Type: application/json

{"message": "اكتب دالة بايثون للأعداد الأولية"}
```

الرد:

```json
{"reply": "..."}
```

حقول اختيارية في جسم الطلب: `system` (برومبت النظام)، `max_tokens` (الافتراضي 2048، بحد أقصى 8192)، `temperature`.

### مثال curl

```bash
curl -X POST https://<your-app>.up.railway.app/v1/chat \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"message": "من انت؟"}'
```

### مثال Python

```python
import requests

r = requests.post(
    "https://<your-app>.up.railway.app/v1/chat",
    headers={"Authorization": "Bearer <TOKEN>"},
    json={"message": "من انت؟"},
)
print(r.json()["reply"])
```

## التوكنات

- كل طلب `/v1/chat` يحتاج توكن صالح في ترويسة `Authorization: Bearer ...`.
- التوكنات تُولَّد من عندنا فقط، بطريقتين:
  1. توكنات ثابتة في متغير البيئة `API_TOKENS` (مفصولة بفواصل) على Railway.
  2. توليد توكنات جديدة عبر مفتاح الإدارة `MASTER_KEY`:

```bash
curl -X POST https://<your-app>.up.railway.app/admin/mint \
  -H "X-Admin-Key: <MASTER_KEY>" \
  -H "Content-Type: application/json" \
  -d '{"count": 1, "expires_days": 30}'
```

التوكنات المولَّدة موقَّعة (HMAC) وتنتهي صلاحيتها تلقائياً بعد `expires_days` يوم.

## متغيرات البيئة (Railway)

| متغير | مطلوب | الوصف |
|---|---|---|
| `MASTER_KEY` | نعم | مفتاح الإدارة لتوليد التوكنات |
| `API_TOKENS` | لا | توكنات ثابتة مفصولة بفواصل |
| `N_THREADS` | لا | عدد الخيوط (افتراضي 4) |
| `N_CTX` | لا | حجم السياق (افتراضي 4096) |
| `DEFAULT_MAX_TOKENS` | لا | 2048 |
| `SYSTEM_PROMPT` | لا | برومبت النظام الافتراضي |

## النشر على Railway

1. اربط المستودع في Railway (New Project → Deploy from GitHub repo).
2. Railway يبني من `Dockerfile` تلقائياً ويحمّل النموذج (نسخة GGUF Q4_K_M ≈ 1.9GB) أثناء البناء.
3. أضف `MASTER_KEY` (و`API_TOKENS` لو حابب) في Variables.
4. فعّل دومين عام من Settings → Networking → Generate Domain على المنفذ 8000.

ملاحظة: التشغيل على CPU فقط. أول طلب بعد الإقلاع قد يأخذ ثوانٍ لتحميل النموذج، والتوليد أبطأ من GPU — طبيعي على خطة التجربة.

## English

FastAPI + llama.cpp server for LIGHT-AI-3B (GGUF Q4_K_M, CPU-only).
`POST /v1/chat` with `Authorization: Bearer <token>` returns `{"reply": "..."}`.
Tokens are minted only by the admin via `POST /admin/mint` (header `X-Admin-Key`)
or provisioned through the `API_TOKENS` env var. Deploys on Railway via the included Dockerfile.

## License

LIGHT AI 3B is a fine-tune of Qwen2.5-Coder-3B-Instruct by LIGHT (LIGHT is the
fine-tuner, not the creator of the Qwen base model). Built with Qwen. Improved using Qwen.

The base model is under the **Qwen RESEARCH LICENSE AGREEMENT** (non-commercial
research/evaluation use only). See `LICENSE` and `NOTICE`. For commercial use,
request a license from Alibaba Cloud. This server code is provided as-is for use
with the model under the same non-commercial terms.
