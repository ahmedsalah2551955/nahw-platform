/* ==========================================================================
   progress.js — قواعد الفتح والتقدم والإحصاءات
   الحزمة ٣: سلّم سبعة مستويات، بوابات فتح دقيقة، وقاعدة إتقان جديدة.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;

  var LEVELS = [1, 2, 3, 4, 5, 6, 7];
  var PASS_MARK = 70; // نسبة نجاح المستوى
  var MASTERY_MARK = 80; // نسبة إتقان الدرس (المستوى ٧، أو ٥ و٦ معًا)
  var MAX_LEVEL = 7;

  var STATUS = {
    unavailable: 'unavailable',
    available: 'available',
    inProgress: 'inProgress',
    mastered: 'mastered'
  };

  /**
   * سلّم احتياطي مطابق لخطة v2 (البند ٨) — يُستخدم قبل تحميل data/lessons.js
   * أو إن غاب السلّم المولّد. المصدر النهائي هو data/lessons.js.
   */
  var FALLBACK_LADDER = [
    { level: 1, name: 'سهل (تأسيسي)', symbol: '●', tone: 'green', tagline: 'جملة قصيرة وسؤال مباشر واحد بخيار واضح.', questions: 1, gate: null },
    { level: 2, name: 'سهل متوسط', symbol: '◆', tone: 'lime', tagline: 'تحديد الكلمة المطلوبة مع إعراب مبسّط.', questions: 2, gate: 70 },
    { level: 3, name: 'متوسط', symbol: '▲', tone: 'amber', tagline: 'جملتان: تحديد وإعراب وعلامة إعراب.', questions: 3, gate: 70 },
    { level: 4, name: 'صعب متوسط', symbol: '■', tone: 'orange', tagline: 'فراغ وتحويل وقاعدة من درس سابق.', questions: 4, gate: 70 },
    { level: 5, name: 'صعب', symbol: '★', tone: 'red', tagline: 'إعراب كامل وتصحيح خطأ وتعليل.', questions: 5, gate: 70 },
    { level: 6, name: 'تحدي متوسط', symbol: '✚', tone: 'violet', tagline: 'الدرس مع درس أو درسين سابقين: موقع إعرابي وإعراب وفراغ مركّب.', questions: 5, gate: 70 },
    { level: 7, name: 'تحدي صعب', symbol: '✦', tone: 'navy', tagline: 'ثلاثة دروس سابقة: إعراب كامل وتصحيح خطأين وتحويل وتعليل.', questions: 6, gate: 75 }
  ];

  var FALLBACK_MASTERY = { level5: 80, level6: 75, level7: 80 };

  function lessonKey(lessonId) {
    return String(lessonId);
  }

  /** سلّم المستويات من بيانات البناء إن توفّرت */
  function ladder() {
    var fromData = N.data && typeof N.data.levels === 'function' ? N.data.levels() : [];
    return fromData && fromData.length ? fromData : FALLBACK_LADDER;
  }

  function levelMeta(level) {
    var n = Number(level);
    var list = ladder();
    for (var i = 0; i < list.length; i += 1) {
      if (Number(list[i].level) === n) return list[i];
    }
    return null;
  }

  /** قواعد إتقان الدرس من بيانات البناء أو القيم الاحتياطية */
  function masteryRule() {
    var fromData = N.data && typeof N.data.masteryRule === 'function' ? N.data.masteryRule() : null;
    var rule = {};
    ['level5', 'level6', 'level7'].forEach(function (key) {
      var fallback = FALLBACK_MASTERY[key];
      var value = fromData ? Number(fromData[key]) : NaN;
      rule[key] = isFinite(value) && value > 0 ? value : fallback;
    });
    return rule;
  }

  /** النسبة المطلوبة في المستوى السابق لفتح هذا المستوى */
  function gatePercent(level) {
    var n = Number(level);
    if (!isFinite(n) || n <= 1) return 0;
    var meta = levelMeta(n);
    var gate = meta ? Number(meta.gate) : NaN;
    if (isFinite(gate) && gate > 0 && gate <= 100) return gate;
    return PASS_MARK;
  }

  /**
   * شروط فتح مستوى:
   * ٢–٦: النجاح في المستوى السابق بالنسبة المحددة في السلّم (٧٠٪، و٧٥٪ للمستوى ٧).
   * ٧: يضاف إتقان المستوى ٥ (٨٠٪) إلى النجاح في المستوى ٦ (٧٥٪).
   */
  function requirementsFor(level) {
    var n = Number(level);
    if (!isFinite(n) || n <= 1) return [];
    var requirements = [{ level: n - 1, percent: gatePercent(n) }];
    if (n === MAX_LEVEL) requirements.push({ level: 5, percent: masteryRule().level5 });
    return requirements;
  }

  /** إحصاء مستوى واحد كما هو محفوظ، بلا حساب فتح */
  function rawLevel(state, lessonId, level) {
    var bucket = state.lessons[lessonKey(lessonId)];
    var raw =
      bucket && bucket.levels && U.isPlainObject(bucket.levels[String(level)])
        ? bucket.levels[String(level)]
        : {};
    var best = Number(raw.best) || 0;
    return {
      level: Number(level),
      best: best,
      bestPercent: best,
      passed: !!raw.passed,
      stars: Number(raw.stars) || 0,
      attempts: Number(raw.attempts) || 0,
      solved: Number(raw.solved) || 0,
      lastAt: raw.lastAt || null
    };
  }

  /** حالة الفتح والاحتساب لمستوى واحد */
  function levelUnlock(state, lessonId, level) {
    var n = Number(level);
    var requirements = requirementsFor(n).map(function (req) {
      var stats = rawLevel(state, lessonId, req.level);
      return {
        level: req.level,
        percent: req.percent,
        best: stats.best,
        met: stats.passed && stats.best >= req.percent
      };
    });
    var earned = requirements.every(function (req) {
      return req.met;
    });
    var forced = !earned && !!(state.settings && state.settings.unlockAll);

    return {
      level: n,
      requirements: requirements,
      earned: earned,
      forced: forced,
      unlocked: earned || forced,
      credit: earned,
      gate: gatePercent(n)
    };
  }

  /** إحصاء مستوى واحد مع حالة الفتح */
  function levelStats(state, lessonId, level) {
    var stats = rawLevel(state, lessonId, level);
    var unlock = levelUnlock(state, lessonId, level);
    stats.unlocked = unlock.unlocked;
    stats.credit = unlock.credit;
    stats.forced = unlock.forced;
    stats.gate = unlock.gate;
    stats.requirements = unlock.requirements;
    return stats;
  }

  /** المستوى الأول مفتوح دائمًا، وكل مستوى يفتح بشروط بوابته */
  function isLevelUnlocked(state, lessonId, level) {
    var n = Number(level);
    if (!isFinite(n) || n < 1 || n > MAX_LEVEL) return false;
    return levelUnlock(state, lessonId, n).unlocked;
  }

  /** هل يمنح هذا المستوى نجاحًا ونجمة؟ (فتح الكل لا يمنح شيئًا) */
  function canEarnCredit(state, lessonId, level) {
    var n = Number(level);
    if (!isFinite(n) || n < 1 || n > MAX_LEVEL) return false;
    return levelUnlock(state, lessonId, n).credit;
  }

  /** وصف شرط واحد: «المستوى ٥ بنسبة ٧٠٪» */
  function requirementLabel(req) {
    return 'المستوى ' + U.toArabicDigits(req.level) + ' بنسبة ' + U.toArabicDigits(req.percent) + '٪';
  }

  /** رسالة صريحة تشرح ما ينقص لفتح المستوى (فارغة إن كان مفتوحًا) */
  function gateMessage(state, lessonId, level) {
    var n = Number(level);
    if (!isFinite(n) || n < 2 || n > MAX_LEVEL) return '';
    var unlock = levelUnlock(state, lessonId, n);
    if (unlock.earned) return '';
    var pending = unlock.requirements.filter(function (req) {
      return !req.met;
    });
    if (!pending.length) return '';
    var meta = levelMeta(n);
    var target = meta && meta.name ? meta.name : 'المستوى ' + U.toArabicDigits(n);
    return (
      'اجتز ' +
      pending
        .map(requirementLabel)
        .join(' و') +
      ' لفتح ' +
      target +
      '.'
    );
  }

  /** المستوى التالي المفتوح، أو null إن انتهى السلّم أو بقي مقفلًا */
  function nextLevel(state, lessonId, level) {
    var n = Number(level) + 1;
    if (!isFinite(n) || n < 2 || n > MAX_LEVEL) return null;
    return isLevelUnlocked(state, lessonId, n) ? n : null;
  }

  /** إتقان الدرس: المستوى ٧ بـ٨٠٪، أو المستوى ٥ بـ٨٠٪ والمستوى ٦ بـ٧٥٪ */
  function isMastered(state, lessonId) {
    var rule = masteryRule();
    var top = rawLevel(state, lessonId, MAX_LEVEL);
    if (top.passed && top.best >= rule.level7) return true;
    var five = rawLevel(state, lessonId, 5);
    var six = rawLevel(state, lessonId, 6);
    return (
      five.passed &&
      five.best >= rule.level5 &&
      six.passed &&
      six.best >= rule.level6
    );
  }

  /** إحصاء درس كامل */
  function lessonStats(state, lessonId) {
    var levels = LEVELS.map(function (level) {
      return levelStats(state, lessonId, level);
    });

    var passedLevels = levels.filter(function (item) {
      return item.passed;
    });
    var attempted = levels.filter(function (item) {
      return item.attempts > 0;
    });
    var bestSum = attempted.reduce(function (sum, item) {
      return sum + item.best;
    }, 0);
    var best = levels.reduce(function (top, item) {
      return Math.max(top, item.best);
    }, 0);
    var mastered = isMastered(state, lessonId);

    var status = STATUS.available;
    if (mastered) {
      status = STATUS.mastered;
    } else if (attempted.length > 0) {
      status = STATUS.inProgress;
    }

    return {
      lessonId: Number(lessonId),
      levels: levels,
      passedCount: passedLevels.length,
      attemptedCount: attempted.length,
      unlockedCount: levels.filter(function (item) {
        return item.unlocked;
      }).length,
      best: best,
      bestAverage: attempted.length ? U.percent(bestSum, attempted.length * 100) : 0,
      solved: solvedPassagesForLesson(state, lessonId),
      status: status,
      mastered: mastered
    };
  }

  /** حالة الدرس كما تُعرض في الرئيسية */
  function lessonStatus(lesson, state) {
    if (!lesson || !lesson.ready) return 'unavailable';
    return lessonStats(state, lesson.id).status;
  }

  /** النسبة العامة: المستويات الناجحة ÷ (الدروس الجاهزة × ٧) */
  function overallPercent(lessons, state) {
    var ready = (lessons || []).filter(function (lesson) {
      return lesson && lesson.ready;
    });
    if (!ready.length) return 0;
    var passed = ready.reduce(function (sum, lesson) {
      return sum + lessonStats(state, lesson.id).passedCount;
    }, 0);
    return U.percent(passed, ready.length * LEVELS.length);
  }

  /** عدد الدروس المتقنة */
  function masteredCount(lessons, state) {
    return (lessons || []).filter(function (lesson) {
      return lesson && lesson.ready && lessonStats(state, lesson.id).mastered;
    }).length;
  }

  function solvedPassagesCount(state) {
    return (state.solvedPassages || []).length;
  }

  /** بادئة معرّفات قطع درس: L02-… */
  function passagePrefix(lessonId) {
    return 'L' + String(lessonId).padStart(2, '0') + '-';
  }

  /** القطع الفريدة المحلولة من درس واحد */
  function solvedPassagesForLesson(state, lessonId) {
    var prefix = passagePrefix(lessonId);
    return (state.solvedPassages || []).filter(function (id) {
      return String(id).indexOf(prefix) === 0;
    }).length;
  }

  /**
   * «حلّيت X من Y»: القطع الفريدة المحلولة ÷ القطع المتاحة فعليًا
   * في الدروس الجاهزة، مع تفصيل لكل درس كي تتطابق كل الشاشات.
   */
  function solvedStats(lessons, state) {
    var ready = (lessons || []).filter(function (lesson) {
      return lesson && lesson.ready;
    });
    var byLesson = {};
    var solved = 0;
    var available = 0;

    ready.forEach(function (lesson) {
      var total = lesson.counts ? Number(lesson.counts.passages) || 0 : 0;
      var done = solvedPassagesForLesson(state, lesson.id);
      byLesson[String(lesson.id)] = { solved: done, available: total };
      solved += done;
      available += total;
    });

    return {
      solved: solved,
      available: available,
      percent: U.percent(solved, available),
      byLesson: byLesson
    };
  }

  /** الدروس الجاهزة مرتبة بترتيب المنهج (للقفل التسلسلي) */
  function readySequence(lessons) {
    return (lessons || [])
      .filter(function (lesson) {
        return lesson && lesson.ready && Number(lesson.id) > 0;
      })
      .sort(function (a, b) {
        return Number(a.id) - Number(b.id);
      });
  }

  /** الدرس الجاهز السابق في تسلسل المنهج */
  function previousLesson(lessons, lessonId) {
    var sequence = readySequence(lessons);
    var id = Number(lessonId);
    var previous = null;
    for (var i = 0; i < sequence.length; i += 1) {
      if (Number(sequence[i].id) >= id) break;
      previous = sequence[i];
    }
    return previous;
  }

  /**
   * فتح الدرس: مع «القفل التسلسلي» لا يُفتح درس إلا بعد إتقان الدرس الجاهز السابق.
   * القفل اختياري ومغلق افتراضيًا، ولا يُفتح بـ«فتح كل المستويات» لأنه يخص المستويات فقط.
   */
  function lessonAccess(state, lessons, lessonId) {
    var id = Number(lessonId);
    var lesson = (lessons || []).filter(function (item) {
      return item && Number(item.id) === id;
    })[0];
    var sequenceLock = !!(state.settings && state.settings.sequenceLock);

    if (!lesson) {
      return { lesson: null, locked: true, sequenceLock: sequenceLock, reason: 'missing', message: '' };
    }
    if (!lesson.ready) {
      return { lesson: lesson, locked: true, sequenceLock: sequenceLock, reason: 'unavailable', message: '' };
    }
    if (!sequenceLock) {
      return { lesson: lesson, locked: false, sequenceLock: false, reason: '', previous: null, message: '' };
    }

    var previous = previousLesson(lessons, id);
    if (!previous) {
      return { lesson: lesson, locked: false, sequenceLock: true, reason: '', previous: null, message: '' };
    }
    if (isMastered(state, previous.id)) {
      return {
        lesson: lesson,
        locked: false,
        sequenceLock: true,
        reason: '',
        previous: previous,
        message: ''
      };
    }

    var rule = masteryRule();
    return {
      lesson: lesson,
      locked: true,
      sequenceLock: true,
      reason: 'sequence',
      previous: previous,
      message:
        'القفل التسلسلي مفعّل: أتقن الدرس ' +
        U.toArabicDigits(previous.id) +
        ' «' +
        (previous.title || '') +
        '» أولًا (المستوى ٧ بـ' +
        U.toArabicDigits(rule.level7) +
        '٪، أو المستوى ٥ بـ' +
        U.toArabicDigits(rule.level5) +
        '٪ والمستوى ٦ بـ' +
        U.toArabicDigits(rule.level6) +
        '٪).'
    };
  }

  /**
   * السلسلة الفعلية: تُحسب صفرًا إذا انقطع يوم كامل بعد آخر نشاط،
   * حتى قبل أن يبدأ الطالب نشاطًا جديدًا.
   */
  function effectiveStreak(state, date) {
    var streak = state.streak || {};
    var best = Number(streak.best) || 0;
    var current = Number(streak.current) || 0;
    var lastDay = streak.lastDay || null;
    var today = U.dayKey(date);

    if (!lastDay) {
      return { current: 0, best: best, lastDay: null, activeToday: false, broken: false };
    }

    var diff = U.daysBetween(lastDay, today);
    if (!isFinite(diff)) {
      return { current: current, best: Math.max(best, current), lastDay: lastDay, activeToday: false, broken: false };
    }
    if (diff > 1) {
      return {
        current: 0,
        best: best,
        lastDay: lastDay,
        activeToday: false,
        broken: current > 0
      };
    }

    return {
      current: current,
      best: Math.max(best, current),
      lastDay: lastDay,
      activeToday: diff === 0,
      broken: false
    };
  }

  /** متوسط أفضل النتائج في المستويات التي جُرّبت */
  function lessonRanking(lessons, state) {
    var entries = (lessons || [])
      .filter(function (lesson) {
        return lesson && lesson.ready;
      })
      .map(function (lesson) {
        var stats = lessonStats(state, lesson.id);
        return {
          lessonId: lesson.id,
          title: lesson.title,
          attempts: stats.attemptedCount,
          average: stats.bestAverage
        };
      })
      .filter(function (entry) {
        return entry.attempts > 0;
      });

    var sorted = entries.slice().sort(function (a, b) {
      return b.average - a.average || b.attempts - a.attempts;
    });

    return {
      strongest: sorted.slice(0, 3),
      weakest: sorted.slice(-3).reverse()
    };
  }

  /** إضافة خطأ مع منع التكرار لنفس السؤال */
  function addMistake(state, mistake) {
    if (!mistake || !mistake.passageId || !mistake.questionId) return state;
    var exists = (state.mistakes || []).some(function (item) {
      return (
        String(item.passageId) === String(mistake.passageId) &&
        String(item.questionId) === String(mistake.questionId)
      );
    });
    if (!exists) {
      state.mistakes.unshift({
        lesson: Number(mistake.lesson) || 0,
        level: Number(mistake.level) || 1,
        passageId: String(mistake.passageId),
        questionId: String(mistake.questionId),
        at: new Date().toISOString()
      });
    }
    return state;
  }

  /** إزالة الخطأ عند الإجابة الصحيحة في المراجعة */
  function removeMistake(state, passageId, questionId) {
    state.mistakes = (state.mistakes || []).filter(function (item) {
      return !(
        String(item.passageId) === String(passageId) &&
        String(item.questionId) === String(questionId)
      );
    });
    return state;
  }

  /** يسجّل نتيجة كل سؤال أُجيب عنه لكل درس ولكل نوع سؤال (لشاشة نقاط الضعف) */
  function recordWeakness(state, items, answers) {
    if (!state || !Array.isArray(items)) return state;
    if (!U.isPlainObject(state.weakness)) state.weakness = {};
    if (!U.isPlainObject(state.weakness.lessons)) state.weakness.lessons = {};
    if (!U.isPlainObject(state.weakness.types)) state.weakness.types = {};
    var now = new Date().toISOString();

    function bump(group, key, ok) {
      if (!key) return;
      var entry = group[key];
      if (!U.isPlainObject(entry)) entry = group[key] = { answered: 0, wrong: 0, lastWrongAt: null };
      entry.answered = (Number(entry.answered) || 0) + 1;
      if (!ok) {
        entry.wrong = (Number(entry.wrong) || 0) + 1;
        entry.lastWrongAt = now;
      }
    }

    items.forEach(function (item, index) {
      var record = answers && answers[index];
      if (!item || !record) return;
      var ok = !!record.correct;
      bump(state.weakness.lessons, String(Number(item.lessonId) || 0), ok);
      bump(state.weakness.types, String(item.type || ''), ok);
    });
    return state;
  }

  /** ترتيب الدروس وأنواع الأسئلة من الأضعف إلى الأقوى (حد أدنى للمحاولات) */
  function weaknessReport(state, minAnswered) {
    var min = minAnswered == null ? 3 : minAnswered;
    var data = (state && state.weakness) || {};

    function rows(group) {
      var out = [];
      Object.keys(group || {}).forEach(function (key) {
        var entry = group[key] || {};
        var answered = Number(entry.answered) || 0;
        var wrong = Number(entry.wrong) || 0;
        if (!answered || key === '0' || key === '') return;
        out.push({
          key: key,
          answered: answered,
          wrong: wrong,
          percent: U.percent(answered - wrong, answered),
          lastWrongAt: entry.lastWrongAt || null,
          enough: answered >= min
        });
      });
      out.sort(function (a, b) {
        if (a.enough !== b.enough) return a.enough ? -1 : 1;
        return a.percent - b.percent || b.wrong - a.wrong;
      });
      return out;
    }

    return { lessons: rows(data.lessons), types: rows(data.types), min: min };
  }

  function mistakeCount(state) {
    return (state.mistakes || []).length;
  }

  function hasSeenPassage(state, passageId) {
    return (state.seenPassages || []).indexOf(String(passageId)) !== -1;
  }

  function markPassageSeen(state, passageId) {
    if (!passageId) return state;
    var id = String(passageId);
    if (state.seenPassages.indexOf(id) === -1) state.seenPassages.push(id);
    return state;
  }

  function markPassageSolved(state, passageId) {
    if (!passageId) return state;
    var id = String(passageId);
    if (state.solvedPassages.indexOf(id) === -1) state.solvedPassages.push(id);
    return state;
  }

  /**
   * تحديث السلسلة اليومية:
   * أول نشاط في اليوم يزيدها، والانقطاع يومًا كاملًا يعيدها إلى ١.
   */
  function touchStreak(state, date) {
    var today = U.dayKey(date);
    var last = state.streak.lastDay;
    if (last === today) return state.streak;

    var diff = last ? U.daysBetween(last, today) : NaN;
    if (!last || !isFinite(diff) || diff > 1) {
      state.streak.current = 1;
    } else if (diff === 1) {
      state.streak.current = (Number(state.streak.current) || 0) + 1;
    } else if (diff === 0) {
      return state.streak;
    } else {
      state.streak.current = 1;
    }

    state.streak.lastDay = today;
    state.streak.best = Math.max(Number(state.streak.best) || 0, state.streak.current);
    return state.streak;
  }

  /** هل نشاط اليوم محسوب؟ (للعرض فقط) */
  function isStreakActiveToday(state) {
    return state.streak.lastDay === U.dayKey();
  }

  function greeting(date) {
    var hour = new Date(date || Date.now()).getHours();
    if (hour < 12) return 'صباح الخير';
    if (hour < 17) return 'نهارك سعيد';
    return 'مساء الخير';
  }

  function statusLabel(status) {
    if (status === STATUS.mastered) return 'متقن';
    if (status === STATUS.inProgress) return 'قيد التقدم';
    if (status === STATUS.available) return 'متاح';
    return 'قيد الإعداد';
  }

  N.progress = {
    LEVELS: LEVELS,
    MAX_LEVEL: MAX_LEVEL,
    PASS_MARK: PASS_MARK,
    MASTERY_MARK: MASTERY_MARK,
    STATUS: STATUS,
    ladder: ladder,
    levelMeta: levelMeta,
    masteryRule: masteryRule,
    gatePercent: gatePercent,
    requirementsFor: requirementsFor,
    levelUnlock: levelUnlock,
    levelStats: levelStats,
    lessonStats: lessonStats,
    lessonStatus: lessonStatus,
    isLevelUnlocked: isLevelUnlocked,
    canEarnCredit: canEarnCredit,
    gateMessage: gateMessage,
    nextLevel: nextLevel,
    isMastered: isMastered,
    overallPercent: overallPercent,
    masteredCount: masteredCount,
    solvedPassagesCount: solvedPassagesCount,
    solvedPassagesForLesson: solvedPassagesForLesson,
    solvedStats: solvedStats,
    passagePrefix: passagePrefix,
    readySequence: readySequence,
    previousLesson: previousLesson,
    lessonAccess: lessonAccess,
    effectiveStreak: effectiveStreak,
    lessonRanking: lessonRanking,
    addMistake: addMistake,
    recordWeakness: recordWeakness,
    weaknessReport: weaknessReport,
    removeMistake: removeMistake,
    mistakeCount: mistakeCount,
    hasSeenPassage: hasSeenPassage,
    markPassageSeen: markPassageSeen,
    markPassageSolved: markPassageSolved,
    touchStreak: touchStreak,
    isStreakActiveToday: isStreakActiveToday,
    greeting: greeting,
    statusLabel: statusLabel
  };
})(window.Nahw = window.Nahw || {});
