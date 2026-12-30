# تشغيل Smart University Assistant • إصدار SIS 2.0 على Mac

## لو النسخة القديمة شغالة بالفعل
1. اقفلي السيرفر القديم من الـTerminal بالضغط على Control+C.
2. فكّي ضغط الـZIP الجديد في مكان مختلف عن المجلد القديم. لا تمسحي النسخة القديمة أو .venv.
3. افتحي المجلد الجديد في VS Code (File → Open Folder)، ثم Terminal → New Terminal.
4. اكتبي `python3 upgrade_existing.py` واضغطي Enter. اكتبي المسار الكامل للمجلد القديم (مثلاً /Users/اسمك/Downloads/SmartUniversityAssistant).
5. راجعي المسار الظاهر واضغطي y للتأكيد. الأداة تحفظ نسخة احتياطية من الملفات القديمة وقاعدة البيانات وتحتفظ بالـ.venv.
6. افتحي المجلد القديم المحدّث في VS Code واكتبي `bash start.sh`. الموقع هيفتح على http://127.0.0.1:8000.

## لو أول مرة تشغّلي المشروع على Mac
افتحي فولدر SmartUniversityAssistant في VS Code، ثم Terminal → New Terminal واكتبي:
```bash
bash setup.sh
bash start.sh
```
أول تشغيل للـsetup محتاج إنترنت لتحميل المكتبات والموديلات. موديل spaCy موجود في فولدر models لتفادي مشكلة تحميل ملف الـwheel الفارغ. لتشغيل التطبيق مرة تانية اكتبي bash start.sh بس. متفتحيش ملفات BAT على Mac.

## المميزات
- Dashboard، My courses، My grades، Task & study planner.
- درجات كل مادة من 100: Midterm 10، Project 30، Final 40، Assignments + Quizzes 20 (الافتراضي 10+10 قابل للتعديل).
- حاسبة الدرجات المطلوبة للوصول لهدفك، تقرير CSV، حفظ درجاتك، ومتابعة التسليمات.
- الـConflict Center يعرض التعارض الحقيقي فقط لما التاريخ والوقت يتداخلوا، مش اليوم لوحده. ضغط اليوم والمواعيد الناقصة يظهروا في Planning insights.
- الـNLP الأصلي محفوظ: Analyze announcement، البحث بالمعنى والكلمات، عرض الـNER والـPOS والـRegex، التقويم، مقارنة النماذج والـEvaluation.
- البيانات والدرجات التجريبية ليست بيانات رسمية من الجامعة. تقدري تمسحي أو تغيّري درجات الـDemo. الأكواد CSE251 وCSE271 تجريبية.
- ملف README.md وdocs/SIS_GUIDE.md فيهما الشرح الكامل؛ docs/PROPOSAL_TRACEABILITY.md يربط كل متطلب في الـProposal بالتنفيذ والاختبارات.
