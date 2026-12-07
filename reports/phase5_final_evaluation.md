# المرحلة 5: التقييم النهائي على مجموعة Test

## الملخص

قُيّم نموذج المرحلة 4 المختار (`baseline_no_augmentation`) مرة واحدة على مجموعة Test (4,050 صورة). النتيجة: **Accuracy = 97.53%** و**Macro-F1 = 0.9741** و**Weighted-F1 = 0.9753**، بعدد أخطاء 100 من 4,050. لم تُستخدم Test في اختيار النموذج أو الإعدادات أو التحضير.

## المنهج

- **النموذج:** `baseline_cnn` (3 كتل convolution بقنوات 32/64/128 ثم global average pooling وطبقتان كاملتا الاتصال، 114,378 معاملًا)، التجربة `baseline_no_augmentation`، أفضل epoch = 29. اختيرت في المرحلة 4 بمعيار `validation_macro_f1` ثم `validation_loss` عند التعادل (`phase4_selection_summary.json`، وفيه `test_split_used: false`).
- **التحقق قبل فتح Test** (`--check-only`): تطابق اسم التجربة ونوع النموذج وأفضل epoch وقيمة macro-F1 على Validation مع سجل الاختيار، وتطابق ترتيب الفئات والنطاقات وإحصائيات التطبيع مع `configs/project.json` و`data/splits/`، وعدد قنوات الإدخال والمخرجات.
- **التنبؤ:** وضع التقييم من دون augmentation أو تحديث أوزان، بإحصائيات التطبيع المحفوظة في الـ checkpoint (محسوبة من Train فقط). مُرّرت كل عينة في `data/splits/test.csv` مرة واحدة، وخُزّن تنبؤ واحد لكل عينة.
- **المقاييس:** كلها محسوبة من ملف التنبؤات المحفوظ `phase5_test_predictions.csv`. المصفوفة والمقاييس بترتيب الفئات في `configs/project.json`.
- **إعادة التشغيل:** `.\.venv\Scripts\python.exe scripts/evaluate_phase5.py` (يرفض التشغيل مرة ثانية من دون `--force`).

## بيانات التتبع

| العنصر | القيمة |
|---|---|
| Checkpoint | `models/phase4/baseline_no_augmentation_best.pt` |
| SHA-256 للـ checkpoint | `0bcca01d41645384d66b95e5ffdf67360ebf3dcdb6646ae2e7e5692c607dfee1` |
| عينات Test | 4,050 (لا تداخل مع Train أو Validation) |
| بصمة قائمة العينات (مستقلة عن المسار) | `87c7b5cf80f56bf589f5d2cb5087085301d87156d6f3c4a7ed5342310a2dfa77` |
| SHA-256 لـ `test.csv` (يعتمد على المسار المحلي) | `aa3c7e772cc4ab2450172fa1ea7aaaea97db6c0697e411d7ee95846730f2b6f6` |
| البيئة | Python 3.11.9، torch 2.15.0+cpu، NumPy 2.4.6، pandas 3.1.2، scikit-learn 1.9.1، CPU، batch size 64 |
| زمن التقييم | 102 ثانية (2026-12-06) |

ملاحظات: وصل ملف الـ checkpoint بامتداد `.zip` وأُعيدت تسميته إلى `.pt`، ومرّ تحميله وفحص metadata بنجاح. لم تُقارن بصمته مع بصمة من أرسله. لا يتطابق `test.csv` المحلي حرفيًا مع النسخة المرفوعة بسبب اختلاف مسار الصور فقط (راجعنا في المرحلة 3 أن التقسيم نفسه مطابق).

## النتائج العامة

| المقياس | Test | Validation (للمقارنة) |
|---|---|---|
| Accuracy | 0.9753 | 0.9770 |
| Macro-F1 | 0.9741 | 0.9760 |
| Weighted-F1 | 0.9753 | 0.9770 |
| Macro Precision / Recall | 0.9745 / 0.9739 | غير مسجل |

الفرق بين Validation وTest حوالي 0.2 نقطة مئوية. التقدير التقريبي لفاصل الثقة 95% لـ Accuracy (تقريب طبيعي لعينة 4,050) هو نحو 97.0% إلى 98.0%.

## أداء كل فئة

| الفئة | Precision | Recall | F1 | العينات |
|---|---|---|---|---|
| AnnualCrop | 0.9504 | 0.9800 | 0.9650 | 450 |
| Forest | 0.9912 | 0.9978 | 0.9945 | 450 |
| HerbaceousVegetation | 0.9669 | 0.9733 | 0.9701 | 450 |
| Highway | 0.9668 | 0.9307 | 0.9484 | 375 |
| Industrial | 0.9713 | 0.9920 | 0.9815 | 375 |
| Pasture | 0.9510 | 0.9700 | 0.9604 | 300 |
| PermanentCrop | 0.9675 | 0.9520 | 0.9597 | 375 |
| Residential | 0.9911 | 0.9911 | 0.9911 | 450 |
| River | 0.9889 | 0.9520 | 0.9701 | 375 |
| SeaLake | 1.0000 | 1.0000 | 1.0000 | 450 |

- **الأقوى:** SeaLake بلا أي خطأ، ثم Forest وResidential.
- **الأضعف (حسب F1):** Highway (0.9484)، ثم PermanentCrop (0.9597) وPasture (0.9604) وAnnualCrop (0.9650).

## تحليل الأخطاء

المصفوفة كاملة في `reports/tables/phase5_confusion_matrix.csv` وصورتها في `reports/figures/phase5_confusion_matrix.png`. مجموع خلاياها 4,050، والقطر 3,950، والأخطاء 100.

الأخطاء لكل فئة حقيقية: Highway 26 من 375، وPermanentCrop 18 من 375، وRiver 18 من 375، وHerbaceousVegetation 12 من 450، وPasture 9 من 300، وAnnualCrop 9 من 450، وResidential 4، وIndustrial 3، وForest 1، وSeaLake صفر.

أكثر أزواج الالتباس (حقيقي ← متوقع):

| الزوج | العدد |
|---|---|
| PermanentCrop ← AnnualCrop | 11 |
| Highway ← Industrial | 7 |
| AnnualCrop ← PermanentCrop | 6 |
| Highway ← Pasture | 6 |
| River ← Highway | 6 |
| HerbaceousVegetation ← AnnualCrop | 5 |
| River ← HerbaceousVegetation | 5 |

الأنماط الملاحظة:

1. **المحاصيل:** الخلط بين PermanentCrop وAnnualCrop في الاتجاهين (11 و6) هو أكبر نمط، وهو السبب الأساسي في انخفاض Precision لـ AnnualCrop (0.9504).
2. **Highway وRiver:** أخطاؤهما موزعة على عدة فئات (Industrial وPasture وHerbaceousVegetation وHighway)، مع أقل Recall لـ Highway (0.9307).
3. **Industrial:** Recall مرتفع (0.9920) لكن Precision أقل (0.9713) لأن صورًا من Highway (7) وResidential (4) تُتوقع Industrial.

**تفسير محتمل، لم يُختبر:** قد يعود ذلك إلى تشابه المظهر الطيفي والمكاني بين هذه الفئات في رقعة 64×64 (محاصيل متقاربة، وعناصر خطية ممتدة مثل الطرق والأنهار). لم تُفحص الصور المخطئة بصريًا ولم يُنفذ Grad-CAM، فهذا ليس سببًا مثبتًا.

**أمثلة من أعلى الأخطاء ثقة** (من `phase5_top_errors.csv`، أعلى 20 خطأ):

| العينة | الحقيقي | المتوقع | الثقة |
|---|---|---|---|
| Highway/Highway_1777.tif | Highway | AnnualCrop | 0.997 |
| Pasture/Pasture_1820.tif | Pasture | AnnualCrop | 0.995 |
| Residential/Residential_2496.tif | Residential | Industrial | 0.993 |
| Forest/Forest_2260.tif | Forest | HerbaceousVegetation | 0.993 |
| River/River_1246.tif | River | HerbaceousVegetation | 0.991 |

وجود أخطاء بثقة عالية (7 من أعلى 20 فوق 0.98، وكلها فوق 0.90) يعني أن درجة الثقة وحدها ليست مؤشرًا موثوقًا على صحة التنبؤ.

## القيود

- النتيجة على EuroSAT-MS فقط (صور Sentinel-2 لمناطق أوروبية). لا تثبت التعميم على صور مصر أو أي مصدر استشعار أو توقيت مختلف.
- تقسيم واحد وبذرة واحدة (42) وتشغيل واحد، فلا يمكن قياس التباين بين التشغيلات.
- الفرق بين المرشحين في المرحلة 4 صغير (macro-F1 على Validation: 0.97596 للنموذج المختار مقابل 0.97586 لـ `baseline_reproduced`)، فنتيجة Test لا تثبت تفوق هذا الاختيار على البدائل. لم تُقارن نماذج أخرى على Test عمدًا.
- النمط الذي وصفناه للأخطاء غير مُختبر (لا فحص بصري للصور ولا Grad-CAM).
- التقييم على رقع كاملة بفئة واحدة، وليس تصنيفًا لكل بكسل.
- حجم الاختبار (4,050) يجعل كل خطأ إضافي يغير Accuracy بنحو 0.025 نقطة مئوية.

## الملفات الناتجة

- `scripts/evaluate_phase5.py`
- `reports/tables/phase5_test_metrics.json`
- `reports/tables/phase5_test_predictions.csv`
- `reports/tables/phase5_confusion_matrix.csv`
- `reports/tables/phase5_top_errors.csv`
- `reports/figures/phase5_confusion_matrix.png`