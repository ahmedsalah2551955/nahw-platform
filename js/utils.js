/* ==========================================================================
   utils.js — أدوات مساعدة عامة (بدون اعتماديات)
   يعمل التطبيق بملفات JavaScript عادية لتوافق فتح index.html مباشرة (file://)
   ========================================================================== */
(function (N) {
  'use strict';

  var ARABIC_DIGITS = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩'];

  /** يحوّل الأرقام اللاتينية إلى أرقام عربية هندية */
  function toArabicDigits(value) {
    return String(value == null ? '' : value).replace(/[0-9]/g, function (d) {
      return ARABIC_DIGITS[Number(d)];
    });
  }

  /** نسبة مئوية صحيحة (0–100) */
  function percent(part, total) {
    var p = Number(part);
    var t = Number(total);
    if (!t || t <= 0) return 0;
    return Math.max(0, Math.min(100, Math.round((p / t) * 100)));
  }

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, Number(value) || 0));
  }

  /** نسخة مخلوطة دون تعديل الأصل */
  function shuffle(list) {
    var out = Array.isArray(list) ? list.slice() : [];
    for (var i = out.length - 1; i > 0; i -= 1) {
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = out[i];
      out[i] = out[j];
      out[j] = tmp;
    }
    return out;
  }

  function escapeHtml(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  /** مفتاح اليوم المحلي بصيغة YYYY-MM-DD */
  function dayKey(date) {
    var d = date ? new Date(date) : new Date();
    if (isNaN(d.getTime())) return '';
    var m = String(d.getMonth() + 1).padStart(2, '0');
    var day = String(d.getDate()).padStart(2, '0');
    return d.getFullYear() + '-' + m + '-' + day;
  }

  /** عدد الأيام بين مفتاحَي يوم (b - a) */
  function daysBetween(a, b) {
    if (!a || !b) return NaN;
    var da = new Date(a + 'T00:00:00');
    var db = new Date(b + 'T00:00:00');
    if (isNaN(da.getTime()) || isNaN(db.getTime())) return NaN;
    return Math.round((db - da) / 86400000);
  }

  function formatDate(value) {
    var d = value ? new Date(value) : new Date();
    if (isNaN(d.getTime())) return '';
    try {
      return new Intl.DateTimeFormat('ar-EG', {
        day: 'numeric',
        month: 'long',
        year: 'numeric'
      }).format(d);
    } catch (e) {
      return toArabicDigits(dayKey(d));
    }
  }

  function formatTime(totalSeconds) {
    var s = Math.max(0, Math.floor(Number(totalSeconds) || 0));
    var m = Math.floor(s / 60);
    var rest = s % 60;
    return toArabicDigits(m) + ':' + toArabicDigits(String(rest).padStart(2, '0'));
  }

  function debounce(fn, wait) {
    var timer = null;
    return function () {
      var args = arguments;
      var self = this;
      clearTimeout(timer);
      timer = setTimeout(function () {
        fn.apply(self, args);
      }, wait);
    };
  }

  /** هل القيمة كائنًا عاديًا (وليس مصفوفة أو null) */
  function isPlainObject(value) {
    return !!value && typeof value === 'object' && !Array.isArray(value);
  }

  /** دمج عميق آمن يعيد كائنًا جديدًا */
  function deepMerge(base, extra) {
    if (Array.isArray(base)) return Array.isArray(extra) ? extra.slice() : base.slice();
    if (!isPlainObject(base)) return extra === undefined ? base : extra;
    var out = {};
    var key;
    for (key in base) {
      if (Object.prototype.hasOwnProperty.call(base, key)) out[key] = base[key];
    }
    if (isPlainObject(extra)) {
      for (key in extra) {
        if (!Object.prototype.hasOwnProperty.call(extra, key)) continue;
        if (isPlainObject(base[key]) && isPlainObject(extra[key])) {
          out[key] = deepMerge(base[key], extra[key]);
        } else if (extra[key] !== undefined) {
          out[key] = extra[key];
        }
      }
    }
    return out;
  }

  function clone(value) {
    if (value == null) return value;
    try {
      return JSON.parse(JSON.stringify(value));
    } catch (e) {
      return value;
    }
  }

  /** تنسيق رقم بمقطع عربي: ٣ / ٥ */
  function fraction(part, total) {
    return toArabicDigits(part) + ' / ' + toArabicDigits(total);
  }

  /** معرّف الدرس القياسي: 1 → "01" */
  function lessonCode(id) {
    return String(Number(id) || 0).padStart(2, '0');
  }

  /**
   * صيغة العدد العربية مع الأرقام العربية الهندية دون تكرار العدد.
   * arabicPlural(3, { few: 'دروس', many: 'درسًا' }) → "٣ دروس"
   */
  function arabicPlural(count, forms) {
    var n = Math.abs(Number(count) || 0);
    var f = forms || {};
    if (n === 1) return f.one || toArabicDigits(n);
    if (n === 2) return f.two || toArabicDigits(n);
    if (n >= 3 && n <= 10) return toArabicDigits(n) + ' ' + (f.few || '');
    return toArabicDigits(n) + ' ' + (f.many || '');
  }

  /** عدد الدروس بصيغة عربية: درس واحد، درسان، ٣ دروس، ١١ درسًا */
  function lessonCountLabel(count) {
    var n = Math.abs(Number(count) || 0);
    if (n === 1) return 'درس واحد';
    if (n === 2) return 'درسان';
    return arabicPlural(n, { few: 'دروس', many: 'درسًا' });
  }

  N.utils = {
    toArabicDigits: toArabicDigits,
    percent: percent,
    clamp: clamp,
    shuffle: shuffle,
    escapeHtml: escapeHtml,
    dayKey: dayKey,
    daysBetween: daysBetween,
    formatDate: formatDate,
    formatTime: formatTime,
    debounce: debounce,
    deepMerge: deepMerge,
    clone: clone,
    isPlainObject: isPlainObject,
    fraction: fraction,
    lessonCode: lessonCode,
    arabicPlural: arabicPlural,
    lessonCountLabel: lessonCountLabel
  };
})(window.Nahw = window.Nahw || {});
