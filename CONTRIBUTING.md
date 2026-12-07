<div dir="rtl">

# المساهمة في «تكلّم لهجتي» (Speak My Language)

## إضافة سؤال

كل سؤال سطر واحد في [`data/questions.jsonl`](data/questions.jsonl):

```json
{"id": "fahm-014", "category": "fahm", "dialect": "hijazi", "target_dialect": null,
 "prompt": "السؤال زي ما يكتبه شخص عادي",
 "expected": ["النقطة الأولى اللي لازم تكون في الإجابة", "النقطة الثانية"]}
```

| الحقل | المعنى |
|---|---|
| `id` | اسم الفئة + رقم جديد |
| `category` | `fahm` فهم · `rad` رد باللهجة · `amthal` أمثال · `thaqafa` ثقافة · `khadamat` خدمات · `mix` مخلوط/عربيزي · `kitaba` كتابة · `fakh` فخ |
| `dialect` | لهجة السؤال: `najdi` `hijazi` `kuwaiti` `emirati` `gulf` `saudi` |
| `target_dialect` | اللهجة المطلوبة في **الرد**، أو `null` إذا ما يهم |
| `expected` | النقاط اللي يتأكد منها المحكّم. اكتبها واضحة وقابلة للتحقق |

## شروط السؤال الجيد

- **حقيقي:** شي الناس فعلاً تقوله أو تسأل عنه.
- **إجابته متفق عليها:** إذا أهل المنطقة يختلفون في المعنى، اذكر الاحتمالات في `expected`.
- **ما يتغير بسرعة:** تجنب الأسعار والرسوم والإجراءات اللي تتحدث كل شهر.
- **أسئلة الفخ:** تأكد إن الشي فعلاً غير موجود (ابحث قبل ما تضيفه).

قبل الـ PR شغّل:

```bash
python -m sml validate
```

## إضافة نتائج نموذج

شغّل `python -m sml all --model <name>` وارفع ملفات `results/answers/<name>.jsonl` و`results/judgments/<name>.jsonl` و`results/leaderboard.*` والـ README المحدّث في PR واحد، واذكر تاريخ التشغيل.

</div>
