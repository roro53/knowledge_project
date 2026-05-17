# 🎓 MovieLens Knowledge Graph Project

مشروع عملي لبناء شبكة معرفية (Knowledge Graph) من بيانات فيلم MovieLens باستخدام Python و RDF و SPARQL و Streamlit.

يهدف المشروع إلى:
- تحويل بيانات الأفلام والتقييمات من CSV إلى تمثيل RDF.
- تعريف كائنات وعلاقات بين المستخدمين والأفلام والأنواع والتقييمات.
- توفير واجهة تفاعلية لعرض تقييمات المستخدمين باستخدام Streamlit.

---

## 📁 هيكل الملفات

```
knowledge_project/
├── ml-latest-small/              # البيانات الأصلية من MovieLens
│   ├── movies.csv
│   ├── ratings.csv
│   ├── tags.csv
│   └── README.txt
├── clean/                        # البيانات المنظفة والمهيأة
│   ├── movies_clean.csv
│   ├── ratings_clean.csv
│   └── tags_clean.csv
├── Preprocess Movielens.py      # كود تنظيف البيانات وإعادة حفظها
├── build_knowledge_graph.py     # بناء RDF graph وتشغيل واجهة Streamlit
├── movies_ontology.rdf          # ملف RDF الناتج بصيغة XML
└── README.md                    # وثائق المشروع
```

---

## 🧩 وصف المكونات

### 1. `Preprocess Movielens.py`

ملف تنظيف البيانات يقوم بـ:
- قراءة ملفات `movies.csv`, `ratings.csv`, `tags.csv` من مجلد `ml-latest-small/`
- تنظيف عناوين الفيلم وإزالة السنوات وإزالة الأحرف غير الضرورية
- تحويل خانة الأنواع (`genres`) إلى قائمة من الأنواع لكل فيلم
- حذف الصفوف التي تحتوي على قيم مفقودة أو بيانات غير صالحة
- التأكد من أن قيم التقييم ضمن النطاق الصحيح `0.5` إلى `5.0`
- تنظيف التاجز (`tags`) وتحويلها إلى حروف صغيرة وإزالة الفراغات الزائدة
- حفظ النتائج في مجلد `clean/`

### 2. `build_knowledge_graph.py`

ملف بناء الرسم المعرفي يقوم بـ:
- تحميل البيانات النظيفة من `clean/movies_clean.csv` و `clean/ratings_clean.csv`
- إنشاء `Graph` باستخدام مكتبة `rdflib`
- تعريف الأنواع (Classes): `Movie`, `Genre`, `User`, `Rating`
- تعريف الخصائص (Properties):
  - `hasTitle` كخاصية بيانات (DatatypeProperty)
  - `hasGenre` كخاصية كائن (ObjectProperty)
  - `ratedBy` كخاصية كائن تربط التقييم بالمستخدم
  - `ratesMovie` كخاصية كائن تربط التقييم بالفيلم
  - `hasRatingValue` كخاصية بيانات للقيمة العددية للتقييم
- تحويل كل فيلم ومستخدم وتقييم إلى URI فريد
- إضافة العلاقات بين الكيانات إلى الرسم
- حفظ الرسم الناتج في `movies_ontology.rdf`
- تشغيل واجهة تفاعلية باستخدام Streamlit لعرض التقييمات

### 3. `movies_ontology.rdf`

هو الملف الناتج من بناء الرسم المعرفي. يحفظ جميع الـ triples في صيغة RDF/XML ويمكن استخدامه لاحقًا لاستعلامات SPARQL أو المشاركة في تطبيقات أخرى.

---

## 🚀 كيفية التشغيل

### الخطوة 1: تنظيف البيانات

افتح الطرفية داخل المجلد ثم شغل:

```bash
python "Preprocess Movielens.py"
```

سيتم إنشاء ملفات البيانات النظيفة في مجلد `clean/`.

### الخطوة 2: تشغيل واجهة Streamlit

```bash
streamlit run build_knowledge_graph.py
```

سيفتح المتصفح واجهة تفاعلية تسمح لك باختيار مستخدم وعرض قائمة الأفلام التي قيّمها.

---

## 🧠 تعريف الرسم المعرفي (Ontology)

### الكائنات (Classes)
- `Movie` : يمثل فيلمًا.
- `Genre` : يمثل نوعًا أو صنف فيلم.
- `User` : يمثل مستخدمًا قام بالتقييم.
- `Rating` : يمثل سجل تقييم مستخدم لفيلم.

### خصائص البيانات (Datatype Properties)
- `hasTitle` : اسم الفيلم.
- `hasRatingValue` : قيمة التقييم كرقم عشري.

### خصائص الكائنات (Object Properties)
- `hasGenre` : يربط الفيلم بنوعه.
- `ratedBy` : يربط التقييم بالمستخدم.
- `ratesMovie` : يربط التقييم بالفيلم.

### أمثلة على URIs
- `http://example.org/movies#movie1`
- `http://example.org/movies#user4`
- `http://example.org/movies#rating_1_31`

---

## 🔎 مثال استعلام SPARQL

هذا الاستعلام يعرض عناوين الأفلام وقيم التقييم التي قام بها مستخدم محدد:

```sparql
PREFIX ex: <http://example.org/movies#>
SELECT ?title ?rating
WHERE {
  ?ratingInst a ex:Rating ;
              ex:ratedBy ?user ;
              ex:ratesMovie ?movie ;
              ex:hasRatingValue ?rating .
  ?movie ex:hasTitle ?title .
}
```

---

## ✅ ماذا يقدم المشروع

- تحويل بيانات فيلم MovieLens إلى شكل بياني معرفي.
- بناء نموذج RDF للعلاقات بين المستخدمين والأفلام والأنواع والتقييمات.
- تجربة عملية مع `rdflib` و `SPARQL` و `Streamlit`.
- إمكانية توسعة النموذج لاحقًا بإضافة `tags`, `director`, `actors`, أو تفضيلات المستخدم.

---

## 💡 اقتراحات تطوير لاحقة

- إدراج بيانات `tags_clean.csv` في الرسم المعرفي.
- إضافة كيان `Director` أو `Actor` وربطهم بالأفلام.
- دعم توصية أفلام بناءً على نوع الفيلم أو تقييمات المستخدمين المشابهين.
- تطوير واجهة Streamlit لإظهار تحليل تفاعل المستخدم وتصفية الأفلام.

---

## 📌 ملاحظات

- يعتمد المشروع على نسخة `ml-latest-small` من بيانات MovieLens.
- يمكن تعديل `EX = Namespace("http://example.org/movies#")` إلى أي اسم مساحة URI خاص بالمشروع.
- إذا أردت، أستطيع أيضًا أضيف وصفًا أكبر للكود داخل ملف `build_knowledge_graph.py` و `Preprocess Movielens.py`.
