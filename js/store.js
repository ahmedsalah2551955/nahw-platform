/* ==========================================================================
   store.js — الحالة المحفوظة في localStorage
   المفتاح: nahw.v2 (مطابق للنص المضمّن في index.html لمنع وميض الوضع الليلي)
   ترحيل آمن من nahw.v1: تُنقل المستويات ١–٥، ويبدأ المستويان ٦–٧ بلا بيانات.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var STORAGE_KEY = 'nahw.v2';
  var LEGACY_KEY = 'nahw.v1';
  var SCHEMA_VERSION = 2;
  var LEGACY_MAX_LEVEL = 5;

  function defaultState() {
    return {
      version: SCHEMA_VERSION,
      settings: {
        theme: 'system', // light | dark | system
        unlockAll: false,
        sessionSize: 5,
        defaultTimer: 0, // مؤقت الاختبار الافتراضي بالدقائق؛ 0 = بدون مؤقت
        examCount: 20,
        sequenceLock: false, // قفل تسلسلي اختياري بين الدروس
        fontScale: 'normal', // normal | large | xlarge: حجم الخط
        highContrast: false // تباين ألوان أعلى
      },
      lessons: {}, // { "1": { levels: { "1": {best, passed, attempts, solved, stars} }, crown } }
      mistakes: [], // [{ lesson, level, passageId, questionId, at }]
      seenPassages: [], // معرّفات القطع التي عُرضت
      solvedPassages: [], // معرّفات القطع التي أُكملت
      streak: { current: 0, best: 0, lastDay: null },
      examHistory: [], // [{ kind, title, at, lessons, level, correct, total, percent, passed }]
      totals: { answered: 0, correct: 0, sessions: 0, points: 0 },
      daily: { lastDay: null, attempts: 0, bestPercent: 0, points: 0, lastResult: null },
      weakness: { lessons: {}, types: {} }, // { lessons: {id: {answered, wrong, lastWrongAt}}, types: {...} }
      certificates: [], // شهادات الاختبار النهائي الناجحة
      lastActivity: null, // { lessonId, level, at }
      meta: { createdAt: null, updatedAt: null }
    };
  }

  var state = null;
  var listeners = [];
  var persistTimer = null;
  var storageOk = true;
  var memoryOnlyWarned = false;

  function canUseStorage() {
    try {
      var probe = '__nahw_probe__';
      window.localStorage.setItem(probe, '1');
      window.localStorage.removeItem(probe);
      return true;
    } catch (e) {
      return false;
    }
  }

  function mergeSaved(saved) {
    var base = defaultState();
    if (!U.isPlainObject(saved)) return base;
    var merged = U.deepMerge(base, saved);
    merged.version = SCHEMA_VERSION;
    // حماية من أنواع غير متوقعة
    if (!U.isPlainObject(merged.settings)) merged.settings = base.settings;
    if (!U.isPlainObject(merged.lessons)) merged.lessons = {};
    if (!Array.isArray(merged.mistakes)) merged.mistakes = [];
    if (!Array.isArray(merged.seenPassages)) merged.seenPassages = [];
    if (!Array.isArray(merged.solvedPassages)) merged.solvedPassages = [];
    if (!Array.isArray(merged.examHistory)) merged.examHistory = [];
    if (!Array.isArray(merged.certificates)) merged.certificates = [];
    if (!U.isPlainObject(merged.streak)) merged.streak = base.streak;
    if (!U.isPlainObject(merged.totals)) merged.totals = base.totals;
    if (!U.isPlainObject(merged.daily)) merged.daily = base.daily;
    if (!U.isPlainObject(merged.meta)) merged.meta = base.meta;
    if (!U.isPlainObject(merged.weakness)) merged.weakness = base.weakness;
    if (!U.isPlainObject(merged.weakness.lessons)) merged.weakness.lessons = {};
    if (!U.isPlainObject(merged.weakness.types)) merged.weakness.types = {};
    // توافق v1/v2 المبكر: كان اسم المؤقت examTimer
    if ('examTimer' in merged.settings) {
      merged.settings.defaultTimer = Number(merged.settings.examTimer) || 0;
    }
    merged.settings.defaultTimer = Number(merged.settings.defaultTimer) || 0;
    delete merged.settings.examTimer;
    if (['normal', 'large', 'xlarge'].indexOf(merged.settings.fontScale) < 0) merged.settings.fontScale = 'normal';
    merged.settings.highContrast = merged.settings.highContrast === true;
    return merged;
  }

  function readKey(key) {
    if (!storageOk) return null;
    try {
      return window.localStorage.getItem(key);
    } catch (e) {
      storageOk = false;
      return null;
    }
  }

  function parseRaw(raw) {
    if (!raw) return null;
    try {
      var parsed = JSON.parse(raw);
      return U.isPlainObject(parsed) ? parsed : null;
    } catch (e) {
      return null;
    }
  }

  /**
   * ترحيل حالة v1 إلى v2:
   * الإعدادات والتقدم والأخطاء والسلسلة تُنقل كما هي، والمستويان ٦ و٧ يبدآن بلا بيانات.
   * تُترك نسخة v1 في مكانها كنسخة احتياطية، ولا تُقرأ بعد نجاح الترحيل.
   */
  function migrateLegacy(legacy) {
    var migrated = mergeSaved(legacy);
    migrated.version = SCHEMA_VERSION;

    Object.keys(migrated.lessons).forEach(function (key) {
      var bucket = migrated.lessons[key];
      if (!U.isPlainObject(bucket)) {
        delete migrated.lessons[key];
        return;
      }
      if (!U.isPlainObject(bucket.levels)) bucket.levels = {};
      Object.keys(bucket.levels).forEach(function (levelKey) {
        var level = Number(levelKey);
        if (!isFinite(level) || level < 1 || level > LEGACY_MAX_LEVEL) {
          delete bucket.levels[levelKey];
        }
      });
    });

    // إعدادات v2 الجديدة تبدأ بقيمها الافتراضية إن لم تكن في v1
    if (typeof migrated.settings.sequenceLock !== 'boolean') {
      migrated.settings.sequenceLock = false;
    }

    migrated.meta.migratedFrom = LEGACY_KEY;
    migrated.meta.migratedAt = new Date().toISOString();
    return migrated;
  }

  function load() {
    storageOk = canUseStorage();

    var raw = readKey(STORAGE_KEY);
    var parsed = parseRaw(raw);
    var migrated = false;

    if (!parsed) {
      var legacy = parseRaw(readKey(LEGACY_KEY));
      if (legacy) {
        parsed = migrateLegacy(legacy);
        // لا نكتب فوق حالة v2 سليمة: الترحيل يحدث فقط عند غيابها
        migrated = true;
      }
    }

    state = mergeSaved(parsed);

    var now = new Date().toISOString();
    if (!state.meta.createdAt) state.meta.createdAt = now;
    state.meta.updatedAt = now;

    if (migrated) persistNow();

    return state;
  }

  function persistNow() {
    if (!state) return;
    state.meta.updatedAt = new Date().toISOString();
    if (!storageOk) return;
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {
      storageOk = false;
    }
  }

  function schedulePersist() {
    clearTimeout(persistTimer);
    persistTimer = setTimeout(persistNow, 120);
  }

  function emit() {
    for (var i = 0; i < listeners.length; i += 1) {
      try {
        listeners[i](state);
      } catch (e) {
        if (window.console && console.error) console.error('[store] listener', e);
      }
    }
  }

  function get() {
    return state || load();
  }

  /**
   * يعدّل الحالة عبر دالة تحويل، ثم يحفظ ويبلّغ المشتركين.
   * update(function (state) { state.settings.sessionSize = 10; });
   */
  function update(mutator) {
    var current = get();
    if (typeof mutator === 'function') mutator(current);
    schedulePersist();
    emit();
    return current;
  }

  function setSetting(key, value) {
    return update(function (s) {
      s.settings[key] = value;
    });
  }

  function subscribe(fn) {
    if (typeof fn !== 'function') return function () {};
    listeners.push(fn);
    return function unsubscribe() {
      listeners = listeners.filter(function (item) {
        return item !== fn;
      });
    };
  }

  /** مسح التقدم مع الإبقاء على الإعدادات */
  function resetProgress() {
    update(function (s) {
      var fresh = defaultState();
      s.lessons = fresh.lessons;
      s.mistakes = fresh.mistakes;
      s.seenPassages = fresh.seenPassages;
      s.solvedPassages = fresh.solvedPassages;
      s.streak = fresh.streak;
      s.examHistory = fresh.examHistory;
      s.totals = fresh.totals;
      s.daily = fresh.daily;
      s.certificates = fresh.certificates;
      s.weakness = fresh.weakness;
      s.lastActivity = null;
    });
    persistNow();
    return state;
  }

  /** يصدّر التقدم كاملًا كنص JSON قابل للحفظ في ملف */
  function exportJson() {
    var s = get();
    return JSON.stringify(
      { app: 'nahw', version: SCHEMA_VERSION, exportedAt: new Date().toISOString(), state: s },
      null,
      2
    );
  }

  /** يستورد ملف تقدم سبق تصديره ويستبدل الحالة الحالية. يعيد { ok, error } */
  function importJson(text) {
    var obj;
    try {
      obj = JSON.parse(text);
    } catch (e) {
      return { ok: false, error: 'الملف ليس بصيغة صحيحة.' };
    }
    if (!U.isPlainObject(obj) || obj.app !== 'nahw' || !U.isPlainObject(obj.state)) {
      return { ok: false, error: 'هذا ليس ملف تقدم من منصة النحو.' };
    }
    var incoming = obj.state;
    // ملفات الإصدار الأول تمر عبر الترحيل نفسه
    state = Number(obj.version) < SCHEMA_VERSION ? migrateLegacy(incoming) : mergeSaved(incoming);
    if (!state.meta.createdAt) state.meta.createdAt = new Date().toISOString();
    persistNow();
    emit();
    return { ok: true };
  }

  /** يضمن وجود بنية الدرس داخل الحالة ويعيدها */
  function ensureLesson(lessonId) {
    var s = get();
    var key = String(lessonId);
    if (!U.isPlainObject(s.lessons[key])) s.lessons[key] = { levels: {} };
    if (!U.isPlainObject(s.lessons[key].levels)) s.lessons[key].levels = {};
    return s.lessons[key];
  }

  /** هل التخزين الدائم متاح؟ (المتصفح في وضع خاص قد يمنعه) */
  function isPersistent() {
    get();
    return storageOk;
  }

  function warnIfMemoryOnly() {
    if (storageOk || memoryOnlyWarned) return;
    memoryOnlyWarned = true;
    if (N.ui && N.ui.toast) {
      N.ui.toast('المتصفح يمنع الحفظ المحلي، لن يُحفظ تقدّمك بعد الإغلاق.', {
        type: 'danger',
        duration: 6000
      });
    }
  }

  N.store = {
    STORAGE_KEY: STORAGE_KEY,
    LEGACY_KEY: LEGACY_KEY,
    SCHEMA_VERSION: SCHEMA_VERSION,
    defaults: defaultState,
    load: load,
    get: get,
    update: update,
    setSetting: setSetting,
    subscribe: subscribe,
    resetProgress: resetProgress,
    exportJson: exportJson,
    importJson: importJson,
    ensureLesson: ensureLesson,
    saveNow: persistNow,
    isPersistent: isPersistent,
    warnIfMemoryOnly: warnIfMemoryOnly
  };
})(window.Nahw = window.Nahw || {});

