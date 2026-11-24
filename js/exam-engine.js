/* ==========================================================================
   exam-engine.js — محرك الاختبارات الثمانية
   الحزمة ٥: تعريف الأنواع وشروط فتحها، وبناء بنك الأسئلة، واختيار متوازن
   بالصعوبة (٣٠/٤٠/٣٠) مع تغطية كل درس مشمول بسؤالىْن على الأقل.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;

  var KINDS = ['quick', 'level', 'lesson', 'section', 'mixed', 'final', 'mistakes', 'daily'];
  var QUESTION_TYPES = ['mcq', 'tap', 'fill', 'transform', 'parse', 'correct'];
  var DIFFICULTIES = ['easy', 'medium', 'hard'];
  var DEFAULT_WEIGHTS = { easy: 30, medium: 40, hard: 30 };
  var DEFAULT_LEVELS = [1, 2, 3, 4, 5, 6, 7];

  /**
   * بطاقة تعريفية لكل نوع. القيم الرقمية احتياطية فقط؛ المصدر النهائي
   * هو قوالب content/exams/exams.json المولّدة في data/exams.js.
   */
  var INFO = {
    quick: {
      kind: 'quick',
      label: 'تدريب سريع',
      icon: 'play',
      description: 'خمسة أسئلة من درس واحد، بلا مؤقت ولا تسجيل في سجل الاختبارات.',
      questions: 5,
      minutes: 0,
      passPercent: null,
      minPerLesson: 2
    },
    level: {
      kind: 'level',
      label: 'اختبار المستوى',
      icon: 'target',
      description: 'عشرة أسئلة في مستوى واحد، والنجاح ٧٠٪ يفتح المستوى التالي.',
      questions: 10,
      minutes: 10,
      passPercent: 70,
      minPerLesson: 2
    },
    lesson: {
      kind: 'lesson',
      label: 'اختبار الدرس الشامل',
      icon: 'book',
      description: 'عشرون سؤالًا من مستويات الدرس السبعة، والنجاح يمنح تاج الدرس.',
      questions: 20,
      minutes: 20,
      passPercent: 70,
      minPerLesson: 2
    },
    section: {
      kind: 'section',
      label: 'اختبار القسم',
      icon: 'chart',
      description: 'خمسة وعشرون سؤالًا من دروس قسم كامل بعد إتقان درسين فيه.',
      questions: 25,
      minutes: 25,
      passPercent: 65,
      minPerLesson: 2
    },
    mixed: {
      kind: 'mixed',
      label: 'الاختبار المختلط',
      icon: 'exam',
      description: 'تختار الدروس والمستوى والعدد والمؤقت، والنجاح ٦٠٪.',
      questions: 20,
      minutes: 0,
      passPercent: 60,
      minPerLesson: 2
    },
    final: {
      kind: 'final',
      label: 'الاختبار النهائي',
      icon: 'trophy',
      description: 'محاكاة من ٤٠ سؤالًا في ٦٠ دقيقة من الدروس المتقنة، مع شهادة داخلية.',
      questions: 40,
      minutes: 60,
      passPercent: 60,
      minPerLesson: 2,
      maxLessons: 20
    },
    mistakes: {
      kind: 'mistakes',
      label: 'مراجعة الأخطاء',
      icon: 'alert',
      description: 'كل الأخطاء المحفوظة، بلا مؤقت، ويُزال الخطأ عند الإصابة.',
      questions: 0,
      minutes: 0,
      passPercent: null,
      minPerLesson: 1
    },
    daily: {
      kind: 'daily',
      label: 'تحدي اليوم',
      icon: 'flame',
      description: 'سبعة أسئلة في خمس دقائق، والنجاح ٥٠٪، مع نقاط وسلسلة يومية.',
      questions: 7,
      minutes: 5,
      passPercent: 50,
      minPerLesson: 2
    }
  };

  function info(kind) {
    return INFO[kind] || INFO.mixed;
  }

  /** أرقام النوع (عدد الأسئلة والدقائق) من data/exams.js، وإلا من القيم الاحتياطية */
  function facts(kind) {
    var base = info(kind) || {};
    var out = { questions: base.questions, minutes: base.minutes };
    var exams = N.data && N.data.examsSync ? N.data.examsSync() : null;
    var list = exams && Array.isArray(exams.kinds) ? exams.kinds : [];
    for (var i = 0; i < list.length; i++) {
      if (list[i].kind === kind) {
        if (Array.isArray(list[i].questions) && list[i].questions.length) out.questions = Number(list[i].questions[0]);
        if (Array.isArray(list[i].minutes) && list[i].minutes.length) out.minutes = Number(list[i].minutes[0]);
        break;
      }
    }
    return out;
  }

  function isKind(kind) {
    return KINDS.indexOf(kind) !== -1;
  }

  function templates(kind, payload) {
    if (!N.data || typeof N.data.examTemplates !== 'function') return [];
    return N.data.examTemplates(kind, payload || null);
  }

  function templateFor(kind, payload) {
    var list = templates(kind, payload);
    return list.length ? list[0] : null;
  }

  /** إعدادات التسجيل لكل نوع كما في جدول الأنواع الثمانية (plan v2 · البند ٩) */
  function recordsFor(kind) {
    return {
      history: kind === 'level' || kind === 'lesson' || kind === 'section' ||
        kind === 'mixed' || kind === 'final',
      mistakes: kind === 'level' || kind === 'lesson' || kind === 'section' || kind === 'mixed',
      levelCredit: kind === 'level',
      crown: kind === 'lesson',
      certificate: kind === 'final',
      points: kind === 'daily',
      streak: kind === 'quick' || kind === 'daily' || kind === 'mixed' ||
        kind === 'level' || kind === 'lesson' || kind === 'section' || kind === 'final'
    };
  }

  function normalizeWeights(weights) {
    var out = {};
    var total = 0;
    DIFFICULTIES.forEach(function (key) {
      var value = Number(weights && weights[key]);
      out[key] = isFinite(value) && value > 0 ? value : 0;
      total += out[key];
    });
    if (!total) return { easy: 30, medium: 40, hard: 30 };
    return out;
  }

  /** صعوبة السؤال مشتقة من مستوى القطعة: ١–٢ سهل، ٣–٤ متوسط، ٥–٧ صعب */
  function difficultyOfLevel(level) {
    var n = Number(level);
    if (!isFinite(n) || n <= 2) return 'easy';
    if (n <= 4) return 'medium';
    return 'hard';
  }

  function difficultyLabel(difficulty) {
    if (difficulty === 'easy') return 'سهل';
    if (difficulty === 'medium') return 'متوسط';
    if (difficulty === 'hard') return 'صعب';
    return '';
  }

  /**
   * يبني مواصفة اختبار من نوعه، مدموجة مع القالب المولّد والخيارات الوقتية.
   * الأولوية: خيارات الشاشة ← قالب data/exams.js ← القيم الاحتياطية.
   */
  function resolveSpec(kind, options) {
    var opts = options || {};
    var normalizedKind = isKind(kind) ? kind : 'mixed';
    var fallback = info(normalizedKind);
    var template = opts.template || templateFor(normalizedKind, opts.examData) || {};

    var levels = opts.levels;
    if (!levels) levels = template.levels;
    if (!levels) levels = DEFAULT_LEVELS;
    if (opts.level != null && Number(opts.level) > 0) levels = [Number(opts.level)];

    var rawCount =
      opts.count != null
        ? opts.count
        : template.questions != null
          ? template.questions
          : fallback.questions;

    var rawMinutes =
      opts.minutes != null
        ? opts.minutes
        : template.minutes != null
          ? template.minutes
          : fallback.minutes;

    var passPercent =
      opts.passPercent !== undefined
        ? opts.passPercent
        : template.passPercent != null
          ? template.passPercent
          : fallback.passPercent;

    return {
      kind: normalizedKind,
      title: opts.title || template.title || fallback.label,
      lessons: (opts.lessons || template.lessons || [])
        .map(Number)
        .filter(function (id) {
          return isFinite(id) && id > 0;
        }),
      levels: (levels || DEFAULT_LEVELS)
        .map(Number)
        .filter(function (level) {
          return isFinite(level) && level >= 1 && level <= N.progress.MAX_LEVEL;
        }),
      count: Math.max(0, Math.round(Number(rawCount) || 0)),
      minutes: Math.max(0, Math.round(Number(rawMinutes) || 0)),
      passPercent: passPercent == null ? null : U.clamp(Number(passPercent) || 0, 0, 100),
      weights: normalizeWeights(opts.weights || template.weights || DEFAULT_WEIGHTS),
      minPerLesson: Math.max(1, Number(opts.minPerLesson || template.minPerLesson || fallback.minPerLesson || 2)),
      maxLessons: Math.max(1, Number(opts.maxLessons || template.maxLessons || fallback.maxLessons || 0)),
      feedback: false,
      records: recordsFor(normalizedKind)
    };
  }

  function levelHasContent(lesson, level) {
    if (!lesson || !lesson.counts) return false;
    var byLevel = lesson.counts.byLevel;
    if (U.isPlainObject(byLevel) && byLevel[String(level)]) {
      return Number(byLevel[String(level)].questions) > 0;
    }
    return Number(lesson.counts.passages) > 0;
  }

  function contentLessons(lessons) {
    return (lessons || []).filter(function (lesson) {
      return lesson && lesson.ready && lesson.counts && Number(lesson.counts.passages) > 0;
    });
  }

  function masteredLessonIds(lessons, state) {
    return contentLessons(lessons)
      .filter(function (lesson) {
        return N.progress.isMastered(state, lesson.id);
      })
      .map(function (lesson) {
        return Number(lesson.id);
      });
  }

  /** شروط فتح نوع اختبار، مع رسالة صريحة وخطوات ناقصة */
  function availability(kind, options) {
    var opts = options || {};
    var state = opts.state || N.store.get();
    var lessons = opts.lessons || [];
    var content = contentLessons(lessons);
    var lessonId = Number(opts.lessonId) || 0;
    var level = Number(opts.level) || 0;
    var lesson = N.data.findLesson(lessons, lessonId);

    if (kind === 'quick') {
      return {
        available: content.length > 0,
        reason: content.length ? '' : 'لا توجد قطع وأسئلة مبنية بعد. أضف محتوى الدروس أولًا.',
        lessons: content.map(function (item) {
          return item.id;
        })
      };
    }

    if (kind === 'level') {
      if (!lesson || !N.data.hasPassages(lesson)) {
        return {
          available: false,
          reason: 'لا يوجد بنك أسئلة لهذا الدرس بعد.',
          lessons: []
        };
      }
      if (level < 1 || level > N.progress.MAX_LEVEL) {
        return { available: false, reason: 'اختر مستوى بين ١ و٧.', lessons: [lessonId] };
      }
      if (!levelHasContent(lesson, level)) {
        return {
          available: false,
          reason: 'لا توجد أسئلة مبنية للمستوى ' + U.toArabicDigits(level) + ' بعد.',
          lessons: [lessonId]
        };
      }
      var stats = N.progress.levelStats(state, lessonId, level);
      if (!stats.attempts) {
        return {
          available: false,
          reason:
            'أكمل تدريب المستوى ' +
            U.toArabicDigits(level) +
            ' أولًا، ثم يمكنك الاختبار لفتح المستوى التالي.',
          lessons: [lessonId]
        };
      }
      return { available: true, reason: '', lessons: [lessonId] };
    }

    if (kind === 'lesson') {
      if (!lesson || !N.data.hasPassages(lesson)) {
        return { available: false, reason: 'لا يوجد بنك أسئلة لهذا الدرس بعد.', lessons: [] };
      }
      var lessonStats = N.progress.lessonStats(state, lessonId);
      if (lessonStats.passedCount < 3) {
        return {
          available: false,
          reason:
            'اجتز ثلاثة مستويات في هذا الدرس أولًا (أنجزت ' +
            U.toArabicDigits(lessonStats.passedCount) +
            ' من ٣).',
          lessons: [lessonId],
          progress: { passed: lessonStats.passedCount, required: 3 }
        };
      }
      return { available: true, reason: '', lessons: [lessonId] };
    }

    if (kind === 'section') {
      var section = opts.section || (opts.sectionId ? N.data.sectionById(opts.sectionId) : null);
      if (!section) return { available: false, reason: 'قسم غير معروف.', lessons: [] };
      var sectionLessons = content.filter(function (item) {
        return Number(item.id) >= section.from && Number(item.id) <= section.to;
      });
      var mastered = sectionLessons.filter(function (item) {
        return N.progress.isMastered(state, item.id);
      });
      if (!sectionLessons.length) {
        return {
          available: false,
          reason: 'لا توجد دروس مبنية في هذا القسم بعد.',
          lessons: [],
          progress: { mastered: 0, required: 2 }
        };
      }
      if (mastered.length < 2) {
        return {
          available: false,
          reason:
            'أتقن درسين في قسم «' +
            section.name +
            '» أولًا (أتقنت ' +
            U.toArabicDigits(mastered.length) +
            ' من ٢).',
          lessons: sectionLessons.map(function (item) {
            return item.id;
          }),
          progress: { mastered: mastered.length, required: 2 }
        };
      }
      return {
        available: true,
        reason: '',
        lessons: sectionLessons.map(function (item) {
          return item.id;
        }),
        progress: { mastered: mastered.length, required: 2 }
      };
    }

    if (kind === 'mixed') {
      return {
        available: content.length > 0,
        reason: content.length ? '' : 'لا توجد أسئلة مبنية للاختبار بعد.',
        lessons: content.map(function (item) {
          return item.id;
        })
      };
    }

    if (kind === 'final') {
      var masteredIds = masteredLessonIds(lessons, state);
      return {
        available: masteredIds.length >= 20,
        reason:
          masteredIds.length >= 20
            ? ''
            : 'أتقن ٢٠ درسًا أولًا لفتح المحاكاة النهائية (أتقنت ' +
              U.toArabicDigits(masteredIds.length) +
              ' من ٢٠).',
        lessons: masteredIds,
        progress: { mastered: masteredIds.length, required: 20 }
      };
    }

    if (kind === 'mistakes') {
      var count = N.progress.mistakeCount(state);
      return {
        available: count > 0,
        reason: count ? '' : 'لا توجد أخطاء محفوظة بعد. ابدأ بتدريب أو اختبار.',
        lessons: [],
        progress: { count: count }
      };
    }

    if (kind === 'daily') {
      var daily = state.daily || {};
      var doneToday = daily.lastDay === U.dayKey();
      return {
        available: content.length > 0 && !doneToday,
        reason: !content.length
          ? 'لا توجد أسئلة مبنية لتحدي اليوم.'
          : doneToday
            ? 'أكملت تحدي اليوم. يعود التحدي غدًا بسبعة أسئلة جديدة.'
            : '',
        lessons: content.map(function (item) {
          return item.id;
        }),
        progress: {
          doneToday: doneToday,
          bestPercent: Number(daily.bestPercent) || 0,
          points: Number(daily.points) || 0
        }
      };
    }

    return { available: false, reason: 'نوع اختبار غير معروف.', lessons: [] };
  }

  /* --------------------------- بناء بنك الأسئلة --------------------------- */

  /**
   * كل سؤال صالح في الدروس والمستويات المطلوبة.
   * العنصر: { lessonId, level, passage, question, questionIndex, difficulty, key }
   */
  function pool(bundles, lessonIds, levels) {
    var out = [];
    var seen = {};
    var levelList = (levels && levels.length ? levels : DEFAULT_LEVELS).map(Number);

    (lessonIds || []).forEach(function (lessonId) {
      var bundle = bundles[lessonId] || bundles[String(lessonId)];
      if (!bundle || !bundle.levels) return;

      levelList.forEach(function (level) {
        if (!isFinite(level) || level < 1 || level > N.progress.MAX_LEVEL) return;
        N.data.passagesForLevel(bundle, level).forEach(function (passage) {
          var questions = Array.isArray(passage.questions) ? passage.questions : [];
          questions.forEach(function (question, questionIndex) {
            if (!question || QUESTION_TYPES.indexOf(String(question.type)) === -1) return;
            var key = String(passage.id) + '#' + String(question.id || questionIndex);
            if (seen[key]) return;
            seen[key] = true;
            out.push({
              lessonId: Number(lessonId),
              level: level,
              passage: passage,
              question: question,
              questionIndex: questionIndex,
              difficulty: difficultyOfLevel(level),
              key: key
            });
          });
        });
      });
    });

    return out;
  }

  function countPool(bundles, lessonIds, levels) {
    return pool(bundles, lessonIds, levels).length;
  }

  /** توزيع العدد على الصعوبات بالأوزان مع أكبر البواقي */
  function distribute(count, weights) {
    var totalWeight = DIFFICULTIES.reduce(function (sum, key) {
      return sum + Number(weights[key] || 0);
    }, 0);
    var out = { easy: 0, medium: 0, hard: 0 };
    if (!count || !totalWeight) return out;

    var used = 0;
    var remainders = [];
    DIFFICULTIES.forEach(function (key) {
      var exact = (count * Number(weights[key] || 0)) / totalWeight;
      var base = Math.floor(exact);
      out[key] = base;
      used += base;
      remainders.push({ key: key, value: exact - base });
    });
    remainders.sort(function (a, b) {
      return b.value - a.value;
    });
    for (var i = 0; used < count; i += 1) {
      out[remainders[i % remainders.length].key] += 1;
      used += 1;
    }
    return out;
  }

  /**
   * اختيار متوازن: تغطية كل درس بسؤالىْن على الأقل، ثم توزيع ٣٠/٤٠/٣٠،
   * ثم سدّ أي نقص من بقية البنك. يعيد عناصر مخلوطة.
   */
  function select(source, count, options) {
    var opts = options || {};
    var limit = Math.min(Math.max(0, Number(count) || 0), source.length);
    if (!limit) return [];

    var available = source.slice();
    var chosen = [];
    var usedPassages = {};
    var byLesson = {};

    available.forEach(function (candidate) {
      var key = String(candidate.lessonId);
      if (!byLesson[key]) byLesson[key] = [];
      byLesson[key].push(candidate);
    });

    function take(candidate) {
      var index = available.indexOf(candidate);
      if (index === -1) return null;
      available.splice(index, 1);
      usedPassages[String(candidate.passage.id)] = true;
      chosen.push(candidate);
      return candidate;
    }

    /** يفضّل قطعة غير مستخدمة داخل الاختبار، ثم يختار عشوائيًا */
    function randomOf(list) {
      var fresh = list.filter(function (candidate) {
        return !usedPassages[String(candidate.passage.id)];
      });
      var target = fresh.length ? fresh : list;
      return target[Math.floor(Math.random() * target.length)];
    }

    var lessonKeys = Object.keys(byLesson);
    var perLesson = Math.min(
      Math.max(1, Number(opts.minPerLesson) || 2),
      Math.ceil(limit / Math.max(1, lessonKeys.length))
    );

    // تغطية الدروس المشمولة
    for (var round = 0; round < perLesson && chosen.length < limit; round += 1) {
      U.shuffle(lessonKeys).forEach(function (key) {
        if (chosen.length >= limit) return;
        var group = byLesson[key].filter(function (candidate) {
          return available.indexOf(candidate) !== -1;
        });
        if (!group.length) return;
        take(randomOf(group));
      });
    }

    // توزيع الصعوبة المطلوب
    var targets = distribute(limit, normalizeWeights(opts.weights || DEFAULT_WEIGHTS));
    var chosenByDifficulty = { easy: 0, medium: 0, hard: 0 };
    chosen.forEach(function (candidate) {
      chosenByDifficulty[candidate.difficulty] += 1;
    });

    DIFFICULTIES.forEach(function (difficulty) {
      var need = targets[difficulty] - chosenByDifficulty[difficulty];
      while (need > 0 && chosen.length < limit) {
        var bucket = available.filter(function (candidate) {
          return candidate.difficulty === difficulty;
        });
        if (!bucket.length) break;
        take(randomOf(bucket));
        need -= 1;
      }
    });

    // سدّ النقص من بقية البنك
    while (chosen.length < limit && available.length) {
      take(randomOf(available));
    }

    return U.shuffle(chosen);
  }

  /** ملخص توزيع الصعوبة لعناصر مختارة — للاختبارات والواجهة */
  function distribution(items) {
    var out = { easy: 0, medium: 0, hard: 0 };
    (items || []).forEach(function (item) {
      var key = item && item.difficulty ? item.difficulty : difficultyOfLevel(item && item.level);
      if (out[key] != null) out[key] += 1;
    });
    return out;
  }

  N.examEngine = {
    KINDS: KINDS,
    DIFFICULTIES: DIFFICULTIES,
    DEFAULT_WEIGHTS: DEFAULT_WEIGHTS,
    info: info,
    facts: facts,
    kindCount: KINDS.length,
    isKind: isKind,
    templateFor: templateFor,
    templates: templates,
    recordsFor: recordsFor,
    resolveSpec: resolveSpec,
    difficultyOfLevel: difficultyOfLevel,
    difficultyLabel: difficultyLabel,
    levelHasContent: levelHasContent,
    contentLessons: contentLessons,
    masteredLessonIds: masteredLessonIds,
    availability: availability,
    pool: pool,
    countPool: countPool,
    distribute: distribute,
    select: select,
    distribution: distribution
  };
})(window.Nahw = window.Nahw || {});
