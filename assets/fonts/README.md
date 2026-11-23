# الخطوط المحلية

التطبيق يعمل دون إنترنت، ولا يحمّل أي خط من الشبكة. يُعرَّف الخطان في `css/tokens.css`
على هذا الترتيب:

- **Cairo** لواجهة التطبيق.
- **Amiri** للنصوص المشكولة والقطع.

وفي حال غياب ملفات woff2 يستخدم المتصفح أول خط عربي متاح في النظام
(`Noto Kufi Arabic`، `Segoe UI`، `Tahoma` للواجهة، و`Traditional Arabic` أو
`Noto Naskh Arabic` للنصوص)، فلا تظهر أخطاء في وحدة التحكم.

## تفعيل الخطوط المحلية

1. نزّل ملفات الخطوط بصيغة `woff2` (Cairo وAmiri، وزن 400 و700) من مصدرهما الرسمي.
2. ضعها في هذا المجلد بالأسماء التالية:

```text
assets/fonts/Cairo-Regular.woff2
assets/fonts/Cairo-Bold.woff2
assets/fonts/Amiri-Regular.woff2
assets/fonts/Amiri-Bold.woff2
assets/fonts/OFL.txt
```

3. أزل التعليق عن كتلة `@font-face` في أعلى `css/tokens.css`.
4. أعد تحميل الصفحة، وتأكد من ظهور الخطوط في تبويب الشبكة داخل أدوات المطور.

الخطان مرخّصان بترخيص SIL Open Font License؛ احتفظ بنص الترخيص في `OFL.txt` وأشِر إليه
في شاشة «عن التطبيق» عند إضافتها.
