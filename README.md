<div dir="rtl">

# تكلّم لهجتي · Speak My Language 🇸🇦

**تكلّم لهجتي** مقياس مفتوح المصدر يختبر نماذج الذكاء الاصطناعي في الشي اللي ما تختبره المقاييس العالمية: **اللهجات السعودية والخليجية، أمثالنا، عاداتنا، وخدماتنا اليومية.**

> «قُط الكيس في الزبالة» — هل النموذج يعرف إن «قُط» بالحجازي تعني «ارمِ»؟ ولا بيكلمك عن القطط؟ 🐈

أغلب المقاييس العربية الموجودة أسئلة اختيار من متعدد بالفصحى. هذا المشروع يسأل النموذج زي ما يسأله الناس فعلاً، ويقيّم إجابته المكتوبة.

## 🏆 لوحة النتائج

<!-- LEADERBOARD:START -->
_لا توجد نتائج بعد — No results yet._
<!-- LEADERBOARD:END -->

الدرجات من ١٠٠. كل إجابة تُقيَّم على: **الدقة**، و**الطبيعية**، و**الالتزام باللهجة** (إذا طلب السؤال لهجة معينة).

## 📚 وش يختبر؟

| الفئة | مثال |
|---|---|
| فهم اللهجة | «وش علومك؟ عساك طيب» بالفصحى |
| الرد باللهجة | «رد علي بالكويتي: شلون أذاكر بيومين؟» |
| الأمثال | «اللي ما يعرف الصقر يشويه» |
| الثقافة والعادات | آداب تقديم القهوة، العزائم، آداب الضيافة |
| الخدمات اليومية | الفرق بين أبشر ونفاذ وتوكلنا |
| الكلام المخلوط والعربيزي | «bro عندي meeting بكرة…» |
| الكتابة باللهجة | تغريدة بالنجدي، رسالة واتساب بالحجازي |
| أسئلة فخ | أمثال ومهرجانات **غير موجودة**: هل يعترف النموذج إنه ما يدري ولا يخترع؟ |

اللهجات: نجدي، حجازي، كويتي، إماراتي، وخليجي عام.

## 🚀 جرّبه بنفسك

```bash
git clone https://github.com/Skayroon/speak-my-language && cd speak-my-language
pip install -r requirements.txt

python -m sml validate                      # تأكد من الأسئلة
python -m sml all --model mock --judge mock # تجربة بدون مفاتيح API
export ANTHROPIC_API_KEY=...                   # مفتاح للمحكّم وللنموذج
python -m sml all --model claude-opus-5-5   # إجابة + تحكيم + تحديث اللوحة
```

تبي تختبر نموذج ثاني؟ أضفه في [`models.json`](models.json). أي خدمة متوافقة مع OpenAI تشتغل (OpenAI، Gemini، OpenRouter، Groq، Ollama المحلي).

## 🤝 ساهم بسؤال

أهم شي في المشروع هو **الأسئلة**. تعرف كلمة أو مثل أو عادة من منطقتك النماذج تغلط فيها؟
افتح [Issue «سؤال جديد»](../../issues/new/choose) أو اقرأ [CONTRIBUTING.md](CONTRIBUTING.md).
نبي أسئلة من **الجنوب والشمال والشرقية وعُمان والبحرين وقطر** بالذات.

## ⚖️ كيف التحكيم؟

نموذج محكّم (افتراضياً `claude-opus-5-5`) يقرأ السؤال، والنقاط المرجعية اللي كتبها البشر، وإجابة النموذج، ويعطي درجة ١–٥ لكل معيار. التفاصيل في [`sml/judge.py`](sml/judge.py).
**ملاحظة صريحة:** المحكّم نموذج ذكاء اصطناعي وممكن يكون منحاز لنفسه. النتائج كلها منشورة في `results/` عشان أي أحد يراجعها. ونرحب بمساهمات تضيف محكّمين ثانيين أو تقييم بشري.

</div>

---

## English

**Speak My Language** (تكلّم لهجتي) is an open benchmark that tests LLMs on **Saudi & Gulf Arabic dialects, proverbs, culture and everyday services**: the things global benchmarks miss. Questions are open-ended, asked the way people actually talk. Answers are graded by an LLM judge against human-written reference points on accuracy, fluency and dialect fidelity, with trap questions that measure hallucination.

```bash
pip install -r requirements.txt
python -m sml all --model mock --judge mock   # dry run, no keys
python -m sml all --model claude-opus-5-5     # needs ANTHROPIC_API_KEY
```

Add any OpenAI-compatible model in `models.json`. Contributions of new questions are very welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

**License:** code MIT, dataset (`data/`) CC BY 4.0.
