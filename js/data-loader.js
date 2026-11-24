/* ==========================================================================
   data-loader.js — تحميل بيانات الدروس والقطع
   يعمل عبر إدراج <script> (لا fetch) ليعمل التطبيق من file:// أيضًا.
   عقد البيانات (مخطط v2):
     data/lessons.js → window.NahwData.lessons = [ ... ]
     data/L01.js     → window.NahwData.passages['01'] = { lesson, levels: { "1": [...] } }
     data/exams.js   → window.NahwData.exams = { schema, templates: [ ... ] }
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var BASE = 'data/';

  /** الأقسام التسعة بترتيب الخطة */
  var SECTIONS = [
    { id: 'basics', name: 'الأساسيات', from: 1, to: 10 },
    { id: 'marfuat', name: 'المرفوعات', from: 11, to: 14 },
    { id: 'nawasikh', name: 'النواسخ', from: 15, to: 19 },
    { id: 'mansubat', name: 'المنصوبات', from: 20, to: 28 },
    { id: 'majrurat', name: 'المجرورات', from: 29, to: 30 },
    { id: 'subsidiary', name: 'العلامات الفرعية', from: 31, to: 36 },
    { id: 'tawabi', name: 'التوابع', from: 37, to: 40 },
    { id: 'verbs', name: 'إعراب الفعل والأساليب', from: 41, to: 48 },
    { id: 'derivatives', name: 'المشتقات', from: 49, to: 53 }
  ];

  var scriptCache = {}; // url → Promise
  var lessonsCache = null;
  var passagesCache = {}; // "01" → Promise
  var examsCache = null;

  function ensureNamespace() {
    window.NahwData = window.NahwData || {};
  }

  /** إدراج سكربت مرة واحدة، مع إعادة استخدام الوعد نفسه */
  function injectScript(url) {
    if (scriptCache[url]) return scriptCache[url];

    scriptCache[url] = new Promise(function (resolve, reject) {
      var existing = document.querySelector('script[data-nahw-src="' + url + '"]');
      if (existing) {
        resolve();
        return;
      }
      var script = document.createElement('script');
      script.src = url;
      script.async = false;
      script.dataset.nahwSrc = url;
      script.onload = function () {
        resolve();
      };
      script.onerror = function () {
        delete scriptCache[url];
        reject(new Error('تعذّر تحميل ' + url));
      };
      document.head.appendChild(script);
    });

    return scriptCache[url];
  }

  /** يعيد قائمة الدروس، أو [] إن لم تُبنَ البيانات بعد */
  function loadLessons() {
    ensureNamespace();
    if (lessonsCache) return lessonsCache;

    if (Array.isArray(window.NahwData.lessons)) {
      lessonsCache = Promise.resolve(window.NahwData.lessons.slice());
      return lessonsCache;
    }

    lessonsCache = injectScript(BASE + 'lessons.js')
      .then(function () {
        return Array.isArray(window.NahwData.lessons) ? window.NahwData.lessons.slice() : [];
      })
      .catch(function (error) {
        if (window.console && console.warn) {
          console.warn('[data] دروس غير متاحة بعد:', error.message);
        }
        return [];
      });

    return lessonsCache;
  }

  /** يعيد بيانات قطع درس كامل: { lesson, levels: {...} } أو null */
  function loadLessonPassages(lessonId) {
    ensureNamespace();
    var code = U.lessonCode(lessonId);
    if (passagesCache[code]) return passagesCache[code];

    passagesCache[code] = injectScript(BASE + 'L' + code + '.js')
      .then(function () {
        var bundle = window.NahwData.passages && window.NahwData.passages[code];
        return bundle || null;
      })
      .catch(function (error) {
        if (window.console && console.warn) {
          console.warn('[data] قطع الدرس ' + code + ' غير متاحة:', error.message);
        }
        return null;
      });

    return passagesCache[code];
  }

  function passagesForLevel(bundle, level) {
    if (!bundle || !bundle.levels) return [];
    var list = bundle.levels[String(level)];
    return Array.isArray(list) ? list : [];
  }

  function sectionFor(lessonNumber) {
    var n = Number(lessonNumber);
    for (var i = 0; i < SECTIONS.length; i += 1) {
      if (n >= SECTIONS[i].from && n <= SECTIONS[i].to) return SECTIONS[i];
    }
    return null;
  }

  function sectionById(id) {
    for (var i = 0; i < SECTIONS.length; i += 1) {
      if (SECTIONS[i].id === id) return SECTIONS[i];
    }
    return null;
  }

  /** الدروس البديلة عند غياب البيانات: العناوين تُضاف مع الحزمة الثانية */
  function placeholderLessons() {
    var list = [];
    SECTIONS.forEach(function (section) {
      for (var n = section.from; n <= section.to; n += 1) {
        list.push({ id: n, title: null, section: section.id, ready: false, placeholder: true });
      }
    });
    return list;
  }

  /** يرتّب الدروس داخل أقسامها؛ يكمل الناقص بعناصر بديلة */
  function groupBySection(lessons) {
    var byId = {};
    (lessons || []).forEach(function (lesson) {
      if (!lesson || lesson.id == null) return;
      byId[Number(lesson.id)] = lesson;
    });

    var fallbacks = placeholderLessons();
    fallbacks.forEach(function (item) {
      if (!byId[item.id]) byId[item.id] = item;
    });

    return SECTIONS.map(function (section) {
      var items = [];
      for (var n = section.from; n <= section.to; n += 1) {
        if (byId[n]) items.push(byId[n]);
      }
      return {
        section: section,
        lessons: items,
        readyCount: items.filter(function (item) {
          return item.ready;
        }).length
      };
    });
  }

  function findLesson(lessons, id) {
    var n = Number(id);
    for (var i = 0; i < (lessons || []).length; i += 1) {
      if (Number(lessons[i].id) === n) return lessons[i];
    }
    return null;
  }

  /** درس واحد بكامل بياناته (يُستخدم في صفحة الدرس) */
  function loadLesson(lessonId) {
    return loadLessons().then(function (lessons) {
      return findLesson(lessons, lessonId);
    });
  }

  /** قطع عدة دروس دفعة واحدة (يُستخدم في الاختبار المختلط) */
  function loadBundles(lessonIds) {
    var ids = (lessonIds || [])
      .map(function (id) {
        return Number(id);
      })
      .filter(function (id) {
        return isFinite(id) && id > 0;
      });

    return Promise.all(
      ids.map(function (id) {
        return loadLessonPassages(id).then(function (bundle) {
          return { id: id, bundle: bundle };
        });
      })
    ).then(function (entries) {
      var map = {};
      entries.forEach(function (entry) {
        if (entry.bundle) map[entry.id] = entry.bundle;
      });
      return map;
    });
  }

  /** إحصاءات بنك القطع لدرس (مضافة من build_data.py) */
  function bundleCounts(bundle) {    var counts = bundle && bundle.counts;
    if (counts && typeof counts === 'object') {
      return {
        passages: Number(counts.passages) || 0,
        questions: Number(counts.questions) || 0,
        levels: Array.isArray(counts.levels) ? counts.levels : []
      };
    }
    var levels = bundle && bundle.levels ? Object.keys(bundle.levels) : [];
    var passages = 0;
    levels.forEach(function (level) {
      passages += passagesForLevel(bundle, level).length;
    });
    return { passages: passages, questions: 0, levels: levels.map(Number) };
  }

  /** هل للدرس قطع مبنية؟ يمنع طلب ملف بيانات غير موجود */
  function hasPassages(lesson) {
    return !!(lesson && lesson.counts && Number(lesson.counts.passages) > 0);
  }

  /** قوالب الاختبارات إن كانت محمّلة بالفعل (بلا انتظار) */
  function examsSync() {
    ensureNamespace();
    return window.NahwData.exams || null;
  }

  /** معلومات البناء إن وُجدت */
  function buildInfo() {
    ensureNamespace();
    return window.NahwData.build || null;
  }

  /** قوالب الاختبارات الثمانية: { schema, templates: [...] } أو null */
  function loadExams() {
    ensureNamespace();
    if (examsCache) return examsCache;

    if (window.NahwData.exams) {
      examsCache = Promise.resolve(window.NahwData.exams);
      return examsCache;
    }

    examsCache = injectScript(BASE + 'exams.js')
      .then(function () {
        return window.NahwData.exams || null;
      })
      .catch(function (error) {
        if (window.console && console.warn) {
          console.warn('[data] قوالب الاختبارات غير متاحة:', error.message);
        }
        return null;
      });

    return examsCache;
  }

  /** مجموعات قوالب نوع اختبار معيّن (قد تكون عدة أقسام) */
  function examTemplates(kind, payload) {
    var data = payload || window.NahwData.exams;
    var templates = data && Array.isArray(data.templates) ? data.templates : [];
    return templates.filter(function (template) {
      return template && template.kind === kind;
    });
  }

  /** سلّم المستويات السبعة (مضاف من build_data.py) أو [] */
  function levels() {
    ensureNamespace();
    return Array.isArray(window.NahwData.levels) ? window.NahwData.levels.slice() : [];
  }

  /** بوابة كل مستوى ونسب الإتقان، أو {} */
  function levelMeta(level) {
    var n = Number(level);
    var list = levels();
    for (var i = 0; i < list.length; i += 1) {
      if (Number(list[i].level) === n) return list[i];
    }
    return null;
  }

  /** قواعد إتقان الدرس: المستوى ٧ بـ٨٠٪ أو ٥ بـ٨٠٪ و٦ بـ٧٥٪ */
  function masteryRule() {
    ensureNamespace();
    return window.NahwData.mastery || null;
  }

  N.data = {
    BASE: BASE,
    SECTIONS: SECTIONS,
    loadLessons: loadLessons,
    loadLesson: loadLesson,
    loadLessonPassages: loadLessonPassages,
    loadBundles: loadBundles,
    loadExams: loadExams,
    examTemplates: examTemplates,
    levels: levels,
    levelMeta: levelMeta,
    masteryRule: masteryRule,
    passagesForLevel: passagesForLevel,
    bundleCounts: bundleCounts,
    hasPassages: hasPassages,
    buildInfo: buildInfo,
    examsSync: examsSync,
    sectionCount: SECTIONS.length,
    sectionFor: sectionFor,
    sectionById: sectionById,
    placeholderLessons: placeholderLessons,
    groupBySection: groupBySection,
    findLesson: findLesson
  };
})(window.Nahw = window.Nahw || {});
