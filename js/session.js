/* ==========================================================================
   session.js — محرك جلسة التدريب
   يبني الجلسة من بنك القطع، ويخلط الخيارات، ويصحّح الإجابات،
   ثم يحفظ النتيجة والتقدم والأخطاء في store.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var RESULT_KEY = 'nahw.lastResult';

  var MODES = {
    practice: 'practice',
    review: 'review',
    exam: 'exam'
  };

  /** أسماء المستويات وألوانها وطابعها — احتياطي إن غابت بيانات السلّم */
  var LEVEL_INFO = [
    {
      level: 1,
      name: 'سهل (تأسيسي)',
      symbol: '●',
      tagline: 'جملة قصيرة، وسؤال مباشر بخيار واضح.'
    },
    {
      level: 2,
      name: 'سهل متوسط',
      symbol: '◆',
      tagline: 'جملتان قصيرتان، وتحديد مع إعراب مبسط.'
    },
    {
      level: 3,
      name: 'متوسط',
      symbol: '▲',
      tagline: 'جملتان، وتحديد وإعراب وعلامة الإعراب.'
    },
    {
      level: 4,
      name: 'صعب متوسط',
      symbol: '■',
      tagline: 'قطعة من جملتين أو ثلاث: فراغ وتحويل ودروس سابقة.'
    },
    {
      level: 5,
      name: 'صعب',
      symbol: '★',
      tagline: 'قطعة أطول: إعراب كامل وتصحيح خطأ وتعليل.'
    },
    {
      level: 6,
      name: 'تحدي متوسط',
      symbol: '✚',
      tagline: 'الدرس مع درس أو درسين سابقين: موقع إعرابي وإعراب وفراغ مركّب.'
    },
    {
      level: 7,
      name: 'تحدي صعب',
      symbol: '✦',
      tagline: 'ثلاثة دروس سابقة: إعراب كامل وتصحيح خطأين وتحويل وتعليل.'
    }
  ];

  /** الأنواع الستة المدعومة في محرك التدريب (plan v2 · البند ٦.٢) */
  var QUESTION_TYPES = ['mcq', 'tap', 'fill', 'transform', 'parse', 'correct'];

  var DIACRITICS_RE = /[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]/g;
  var TATWEEL_RE = /\u0640/g;
  var NON_ARABIC_RE = /[^\u0621-\u064A]+/g;
  var LETTER_MAP = {
    'أ': 'ا',
    'إ': 'ا',
    'آ': 'ا',
    'ٱ': 'ا',
    'ؤ': 'و',
    'ئ': 'ي',
    'ى': 'ي',
    'ة': 'ه'
  };

  var current = null; // الجلسة الجارية
  var lastResult = null; // آخر نتيجة معروضة
  var lastResultLoaded = false;

  var sessionSeq = 0;

  /* ------------------------------ تطبيع النص ----------------------------- */

  /**
   * تطبيع كلمة للمقارنة: حذف التشكيل والتطويل والترقيم، وتوحيد الهمزات.
   * مطابق لقاعدة التحقق في tools/content_lib.py.
   */
  function normalizeToken(word) {
    var value = String(word == null ? '' : word)
      .replace(DIACRITICS_RE, '')
      .replace(TATWEEL_RE, '')
      .replace(NON_ARABIC_RE, ' ')
      .trim();
    if (!value) return '';
    value = value.split(/\s+/)[0];
    return value.replace(/[أإآٱؤئىة]/g, function (letter) {
      return LETTER_MAP[letter] || letter;
    });
  }

  /** هل الكلمتان متطابقتان، مع قبول اختلاف «ال» التعريف وحده؟ */
  function tokensMatch(first, second) {
    if (!first || !second) return false;
    if (first === second) return true;
    if (first === 'ال' + second) return true;
    if (second === 'ال' + first) return true;
    return false;
  }

  function tokenize(text) {
    return String(text == null ? '' : text)
      .split(/\s+/)
      .filter(function (word) {
        return word.length > 0;
      })
      .map(function (word) {
        var normalized = normalizeToken(word);
        return { text: word, normalized: normalized, clickable: !!normalized };
      });
  }

  /** معلومات المستوى: الاسم والرمز والطابع من سلّم البيانات أولًا */
  function levelInfo(level) {
    var value = Number(level);
    var meta =
      N.data && typeof N.data.levelMeta === 'function' ? N.data.levelMeta(value) : null;
    var fallback = null;
    for (var i = 0; i < LEVEL_INFO.length; i += 1) {
      if (LEVEL_INFO[i].level === value) fallback = LEVEL_INFO[i];
    }

    if (meta) {
      return {
        level: value,
        name: meta.name || (fallback ? fallback.name : 'المستوى ' + value),
        symbol: meta.symbol || (fallback ? fallback.symbol : ''),
        tone: meta.tone || '',
        tagline: meta.tagline || (fallback ? fallback.tagline : ''),
        questions: Number(meta.questions) || 0,
        gate: meta.gate == null ? null : Number(meta.gate),
        focus: Array.isArray(meta.focus) ? meta.focus.slice() : []
      };
    }

    if (fallback) {
      return {
        level: value,
        name: fallback.name,
        symbol: fallback.symbol,
        tone: '',
        tagline: fallback.tagline,
        questions: 0,
        gate: null,
        focus: []
      };
    }

    return null;
  }

  /* ------------------------------ بناء الأسئلة ---------------------------- */

  function buildOptions(question) {
    var raw = Array.isArray(question.options) ? question.options : [];
    var answerIndex = Number(question.answer);
    if (raw.length < 2 || !isFinite(answerIndex)) return null;
    if (answerIndex < 0 || answerIndex >= raw.length) return null;

    var options = raw.map(function (text, index) {
      return { text: String(text), correct: index === answerIndex };
    });
    return U.shuffle(options);
  }

  /**
   * يحوّل سؤالًا إلى عنصر جلسة صالح للعرض والتصحيح.
   * الأنواع الستة: mcq · tap · fill · transform · parse · correct
   */
  function buildItem(question, passage, passageIndex, questionInPassage, passageQuestions) {
    if (!question || !question.type) return null;

    var type = String(question.type);
    if (QUESTION_TYPES.indexOf(type) === -1) return null;

    var item = {
      questionId: String(question.id || 'q' + (questionInPassage + 1)),
      passageId: String(passage.id || ''),
      passageIndex: passageIndex,
      passageText: String(passage.text || ''),
      source: passage.source ? String(passage.source) : '',
      questionInPassage: questionInPassage,
      passageQuestions: passageQuestions,
      type: type,
      prompt: String(question.prompt || ''),
      explain: String(question.explain || ''),
      word: type === 'parse' ? String(question.word || '') : '',
      wrong: type === 'correct' ? String(question.wrong || '') : '',
      answerText: '',
      answerToken: '',
      tokens: null,
      options: null,
      correctIndex: -1
    };

    if (type === 'tap') {
      item.answerText = String(question.answer || '');
      item.answerToken = normalizeToken(item.answerText);
      item.tokens = tokenize(passage.text);
      if (!item.answerToken) return null;
      return item;
    }

    var options = buildOptions(question);
    if (!options) return null;

    item.options = options;
    options.forEach(function (option, index) {
      if (option.correct) {
        item.correctIndex = index;
        item.answerText = option.text;
      }
    });
    if (!item.answerText) return null;
    return item;
  }

  function buildItems(passages) {
    var items = [];
    (passages || []).forEach(function (passage, passageIndex) {
      var questions = Array.isArray(passage.questions) ? passage.questions : [];
      questions.forEach(function (question, questionIndex) {
        var item = buildItem(question, passage, passageIndex, questionIndex, questions.length);
        if (item) items.push(item);
      });
    });
    return items;
  }

  /**
   * يرتّب الأسئلة في قطع فريدة، ويضبط مؤشر القطعة لكل سؤال.
   * يعيد { items, passages } صالحًا لجلسة التدريب والمراجعة والاختبار.
   */
  function packageItems(items) {
    var passages = [];
    var indexByPassage = {};

    var packed = (items || []).map(function (item) {
      var key = String(item.passageId || item.passageText || passages.length);
      if (indexByPassage[key] == null) {
        indexByPassage[key] = passages.length;
        passages.push({
          id: String(item.passageId || ''),
          text: String(item.passageText || ''),
          source: item.source ? String(item.source) : ''
        });
      }
      item.passageIndex = indexByPassage[key];
      return item;
    });

    return { items: packed, passages: passages };
  }

  /* ------------------------------ اختيار القطع ---------------------------- */

  /**
   * يفضّل القطع غير المعروضة، ويُكمل من البنك كله عند انتهاء الدورة،
   * بلا تكرار للقطعة داخل الجلسة الواحدة.
   */
  function pickPassages(state, available, count) {
    var unseen = [];
    var rest = [];
    available.forEach(function (passage) {
      if (N.progress.hasSeenPassage(state, passage.id)) rest.push(passage);
      else unseen.push(passage);
    });

    return U.shuffle(unseen)
      .concat(U.shuffle(rest))
      .slice(0, Math.max(1, count));
  }

  /** هل يمكن لهذا المستوى أن يمنح نجاحًا ونجمة؟ (بوابات السلّم تحكم، لا فتح الكل) */
  function canEarnCredit(state, lessonId, level) {
    return N.progress.canEarnCredit(state, lessonId, level);
  }

  /* -------------------------------- الجلسة -------------------------------- */

  /**
   * start({ lessonId, level, bundle, size, mode, lessonTitle })
   * يعيد { ok: true, session } أو { ok: false, error: 'empty' | 'invalid' }.
   */
  function start(options) {
    var opts = options || {};
    var lessonId = Number(opts.lessonId);
    var level = Number(opts.level);
    var mode = opts.mode === MODES.review || opts.mode === MODES.exam ? opts.mode : MODES.practice;

    if (
      !isFinite(lessonId) ||
      lessonId < 1 ||
      !isFinite(level) ||
      level < 1 ||
      level > N.progress.MAX_LEVEL
    ) {
      return { ok: false, error: 'invalid' };
    }

    var state = N.store.get();
    var available = N.data.passagesForLevel(opts.bundle, level);
    if (!available.length) return { ok: false, error: 'empty' };

    var requested = Number(opts.size) || Number(state.settings.sessionSize) || 5;
    var size = U.clamp(requested, 1, Math.min(10, available.length));
    var picked = pickPassages(state, available, size);
    var packed = packageItems(buildItems(picked));
    if (!packed.items.length) return { ok: false, error: 'empty' };

    sessionSeq += 1;

    current = {
      id: 's' + Date.now() + '-' + sessionSeq,
      mode: mode,
      lessonId: lessonId,
      lessonTitle: String(opts.lessonTitle || ''),
      level: level,
      credit: mode === MODES.practice ? canEarnCredit(state, lessonId, level) : false,
      size: packed.passages.length,
      passages: packed.passages,
      items: packed.items,
      cursor: 0,
      answers: {},
      answered: 0,
      correct: 0,
      startedAt: new Date().toISOString(),
      finishedAt: null,
      streakTouched: false,
      result: null
    };

    N.store.update(function (s) {
      current.passages.forEach(function (passage) {
        N.progress.markPassageSeen(s, passage.id);
      });
      s.lastActivity = {
        lessonId: lessonId,
        level: level,
        at: new Date().toISOString()
      };
    });

    return { ok: true, session: current };
  }

  function get() {
    return current;
  }

  /** معلومات شريط التقدم للسؤال الحالي */
  function progressInfo() {
    if (!current) return null;
    var item = current.items[current.cursor] || null;
    return {
      index: current.cursor + 1,
      total: current.items.length,
      answered: current.answered,
      correct: current.correct,
      percent: U.percent(current.answered, current.items.length),
      passageIndex: item ? item.passageIndex + 1 : 1,
      passageCount: current.passages.length,
      passagePosition: item ? item.questionInPassage + 1 : 1,
      passageQuestions: item ? item.passageQuestions : 1,
      item: item
    };
  }

  function currentItem() {
    return current ? current.items[current.cursor] || null : null;
  }

  function currentAnswer() {
    return current ? current.answers[current.cursor] || null : null;
  }

  /**
   * answer(value): قيمة رقمية لخيار MCQ، أو نص كلمة لسؤال tap.
   * يعيد { ok, correct, explain, answerText, chosenText }.
   */
  function answer(value) {
    if (!current) return { ok: false };
    var item = currentItem();
    if (!item) return { ok: false };
    if (current.answers[current.cursor]) return { ok: false };

    var chosenText = '';
    var isCorrect = false;

    if (item.type === 'tap') {
      chosenText = String(value == null ? '' : value);
      isCorrect = tokensMatch(normalizeToken(chosenText), item.answerToken);
    } else {
      var index = Number(value);
      var option = item.options && item.options[index];
      if (!option) return { ok: false };
      chosenText = option.text;
      isCorrect = !!option.correct;
    }

    current.answers[current.cursor] = {
      chosenText: chosenText,
      chosenIndex: item.type === 'tap' ? null : Number(value),
      correct: isCorrect
    };
    current.answered += 1;
    if (isCorrect) current.correct += 1;

    if (!current.streakTouched) {
      current.streakTouched = true;
      N.store.update(function (s) {
        N.progress.touchStreak(s);
      });
    }

    return {
      ok: true,
      correct: isCorrect,
      explain: item.explain,
      answerText: item.answerText,
      chosenText: chosenText
    };
  }

  /** ينتقل إلى السؤال التالي؛ يعيد false إذا كانت الجلسة انتهت */
  function advance() {
    if (!current) return false;
    if (current.cursor >= current.items.length - 1) return false;
    current.cursor += 1;
    return true;
  }

  /* ------------------------------- المراجعة ------------------------------ */

  /** يبحث عن قطعة داخل حزمة درس ويعيدها مع مستواها */
  function findPassage(bundle, passageId) {
    if (!bundle || !bundle.levels || !passageId) return null;
    var keys = Object.keys(bundle.levels);
    for (var i = 0; i < keys.length; i += 1) {
      var list = N.data.passagesForLevel(bundle, keys[i]);
      for (var j = 0; j < list.length; j += 1) {
        if (String(list[j].id) === String(passageId)) {
          return { passage: list[j], level: Number(keys[i]) };
        }
      }
    }
    return null;
  }

  /** يبحث عن سؤال بمعرّفه داخل قطعة */
  function findQuestion(passage, questionId) {
    var questions = (passage && passage.questions) || [];
    for (var i = 0; i < questions.length; i += 1) {
      if (String(questions[i].id) === String(questionId)) return questions[i];
    }
    return null;
  }

  /**
   * startReview({ mistakes, bundles, size })
   * يبني جلسة مراجعة من الأسئلة المحفوظة في قائمة الأخطاء.
   * يعيد { ok: true, session } أو { ok: false, error: 'empty' }.
   */
  function startReview(options) {
    var opts = options || {};
    var state = N.store.get();
    var mistakes = Array.isArray(opts.mistakes) ? opts.mistakes : state.mistakes || [];
    var bundles = opts.bundles || {};
    var picked = [];
    var seen = {};

    mistakes.forEach(function (mistake) {
      if (!mistake || !mistake.passageId || !mistake.questionId) return;
      var key = String(mistake.passageId) + '#' + String(mistake.questionId);
      if (seen[key]) return;

      var bundle = bundles[mistake.lesson] || bundles[String(mistake.lesson)];
      var found = findPassage(bundle, mistake.passageId);
      if (!found) return;
      var question = findQuestion(found.passage, mistake.questionId);
      if (!question) return;

      var questions = found.passage.questions || [];
      var item = buildItem(question, found.passage, 0, questions.indexOf(question), questions.length);
      if (!item) return;

      item.lessonId = Number(mistake.lesson) || 0;
      item.level = Number(mistake.level) || found.level;
      seen[key] = true;
      picked.push(item);
    });

    if (!picked.length) return { ok: false, error: 'empty' };

    var requested = Number(opts.size) || Number(state.settings.sessionSize) || 5;
    var size = opts.all ? picked.length : U.clamp(requested, 1, Math.min(10, picked.length));
    var packed = packageItems(U.shuffle(picked).slice(0, size));

    sessionSeq += 1;

    current = {
      id: 'r' + Date.now() + '-' + sessionSeq,
      mode: MODES.review,
      lessonId: 0,
      lessonTitle: 'مراجعة الأخطاء',
      level: 0,
      credit: false,
      size: packed.passages.length,
      passages: packed.passages,
      items: packed.items,
      cursor: 0,
      answers: {},
      answered: 0,
      correct: 0,
      startedAt: new Date().toISOString(),
      finishedAt: null,
      streakTouched: false,
      result: null
    };

    return { ok: true, session: current };
  }

  /* ------------------------------- الاختبار ------------------------------ */

  var examCurrent = null;

  function buildExamItem(candidate, questionIndex) {
    var questions = candidate.passage.questions || [];
    var question = questions[questionIndex];
    if (!question) return null;

    var item = buildItem(question, candidate.passage, 0, questionIndex, questions.length);
    if (!item) return null;
    item.lessonId = candidate.lessonId;
    item.level = candidate.level;
    return item;
  }

  /**
   * يبني أسئلة الاختبار من بنك الدروس والمستويات عبر محرك الاختبارات:
   * توزيع ٣٠/٤٠/٣٠ وتغطية كل درس بسؤالىْن على الأقل.
   */
  function buildExamItems(bundles, lessonIds, levels, count, spec) {
    if (!N.examEngine) return [];

    var source = N.examEngine.pool(bundles, lessonIds, levels);
    if (!source.length) return [];

    var picked = N.examEngine.select(source, count, {
      weights: spec && spec.weights,
      minPerLesson: spec && spec.minPerLesson
    });

    return picked
      .map(function (candidate) {
        return buildExamItem(candidate, candidate.questionIndex);
      })
      .filter(function (item) {
        return !!item;
      });
  }

  /**
   * startExam({ kind, spec, lessons, level, count, timerMin, bundles })
   * kind = quick | level | lesson | section | mixed | final | daily
   * level = 0 يعني كل المستويات. يعيد { ok, exam } أو { ok:false, error }.
   */
  function startExam(options) {
    var opts = options || {};
    var kind = opts.kind || 'mixed';
    var spec = opts.spec || N.examEngine.resolveSpec(kind, opts);

    var lessonIds = (opts.lessons || spec.lessons || [])
      .map(function (id) {
        return Number(id);
      })
      .filter(function (id) {
        return isFinite(id) && id > 0;
      });

    if (!lessonIds.length) return { ok: false, error: 'invalid' };

    var levels = spec.levels && spec.levels.length ? spec.levels : [0];
    var level = Number(opts.level) || 0;
    if (level > 0 && level <= N.progress.MAX_LEVEL) levels = [level];
    if (!level && kind === 'level' && levels.length === 1) level = Number(levels[0]) || 0;

    var requested = U.clamp(Number(spec.count) || Number(opts.count) || 10, 1, 60);
    var timerMin =
      opts.timerMin != null && Number(opts.timerMin) >= 0
        ? U.clamp(Number(opts.timerMin) || 0, 0, 120)
        : U.clamp(Number(spec.minutes) || 0, 0, 120);

    var items = buildExamItems(opts.bundles || {}, lessonIds, levels, requested, spec);
    if (!items.length) return { ok: false, error: 'empty' };

    var packed = packageItems(items);
    sessionSeq += 1;

    examCurrent = {
      id: 'e' + Date.now() + '-' + sessionSeq,
      mode: MODES.exam,
      kind: kind,
      title: spec.title || (N.examEngine.info(kind) || {}).label || 'اختبار',
      spec: spec,
      passPercent: spec.passPercent,
      lessons: lessonIds,
      level: level,
      levels: levels.slice(),
      timerMin: timerMin,
      endsAt: timerMin > 0 ? Date.now() + timerMin * 60000 : null,
      items: packed.items,
      passages: packed.passages,
      size: packed.passages.length,
      cursor: 0,
      answers: {},
      answered: 0,
      correct: 0,
      startedAt: new Date().toISOString(),
      finishedAt: null,
      streakTouched: false,
      result: null
    };

    return { ok: true, exam: examCurrent };
  }

  function exam() {
    return examCurrent;
  }

  /**
   * يسجّل إجابة في الاختبار دون كشفها. يمكن تبديل الإجابة قبل التسليم،
   * فيُعدّل العدّاد بدل إضافة إجابة جديدة.
   */
  function examAnswer(value) {
    var active = examCurrent;
    if (!active) return { ok: false };
    var item = active.items[active.cursor];
    if (!item) return { ok: false };

    var chosenText = '';
    var chosenIndex = null;
    var isCorrect = false;

    if (item.type === 'tap') {
      chosenText = String(value == null ? '' : value);
      isCorrect = tokensMatch(normalizeToken(chosenText), item.answerToken);
    } else {
      chosenIndex = Number(value);
      var option = item.options && item.options[chosenIndex];
      if (!option) return { ok: false };
      chosenText = option.text;
      isCorrect = !!option.correct;
    }

    var previous = active.answers[active.cursor];
    if (previous) {
      if (previous.correct) active.correct -= 1;
    } else {
      active.answered += 1;
    }

    active.answers[active.cursor] = {
      chosenText: chosenText,
      chosenIndex: chosenIndex,
      correct: isCorrect
    };
    if (isCorrect) active.correct += 1;

    if (!active.streakTouched) {
      active.streakTouched = true;
      N.store.update(function (state) {
        N.progress.touchStreak(state);
      });
    }

    return { ok: true, chosenText: chosenText };
  }

  function examSelected() {
    if (!examCurrent) return null;
    return examCurrent.answers[examCurrent.cursor] || null;
  }

  function examGoTo(index) {
    if (!examCurrent) return false;
    var target = Number(index);
    if (!isFinite(target) || target < 0 || target >= examCurrent.items.length) return false;
    examCurrent.cursor = target;
    return true;
  }

  function examNext() {
    return examCurrent ? examGoTo(examCurrent.cursor + 1) : false;
  }

  function examPrevious() {
    return examCurrent ? examGoTo(examCurrent.cursor - 1) : false;
  }

  function examRemaining() {
    if (!examCurrent || !examCurrent.endsAt) return null;
    return Math.max(0, Math.ceil((examCurrent.endsAt - Date.now()) / 1000));
  }

  function examExpired() {
    var remaining = examRemaining();
    return remaining !== null && remaining <= 0;
  }

  function examProgress() {
    if (!examCurrent) return null;
    return {
      index: examCurrent.cursor + 1,
      total: examCurrent.items.length,
      answered: examCurrent.answered,
      percent: U.percent(examCurrent.answered, examCurrent.items.length),
      remaining: examRemaining(),
      item: examCurrent.items[examCurrent.cursor] || null
    };
  }

  /**
   * يسلّم الاختبار: يصحّح كل الأسئلة، ويسجّل النتيجة والأخطاء والآثار الخاصة
   * بكل نوع (فتح مستوى، تاج درس، شهادة نهائية، نقاط التحدي اليومي).
   */
  function completeExam() {
    var active = examCurrent;
    if (!active) return null;
    if (active.result) return active.result;

    var kind = active.kind || 'mixed';
    var info = N.examEngine ? N.examEngine.info(kind) : { label: 'اختبار' };
    var spec = active.spec || (N.examEngine ? N.examEngine.resolveSpec(kind, {}) : {});
    var records = spec.records || (N.examEngine ? N.examEngine.recordsFor(kind) : {});
    var passPercent =
      active.passPercent != null
        ? active.passPercent
        : spec.passPercent != null
          ? spec.passPercent
          : null;

    var total = active.items.length;
    var correct = active.correct;
    var percent = U.percent(correct, total);
    var passed = passPercent == null ? null : percent >= passPercent;
    var finishedAt = new Date().toISOString();
    var durationSec = Math.max(
      0,
      Math.round((new Date(finishedAt) - new Date(active.startedAt)) / 1000)
    );
    var wrong = [];
    var primaryLesson = Number(active.lessons[0]) || 0;
    var level = Number(active.level) || 0;

    active.items.forEach(function (item, index) {
      var record = active.answers[index];
      if (record && record.correct) return;
      wrong.push({
        lessonId: item.lessonId,
        level: item.level,
        passageId: item.passageId,
        questionId: item.questionId,
        passageText: item.passageText,
        prompt: item.prompt,
        type: item.type,
        word: item.word,
        wrong: item.wrong,
        chosenText: record ? record.chosenText : '',
        answerText: item.answerText,
        explain: item.explain
      });
    });

    var stateBefore = N.store.get();
    var levelCreditApplied =
      kind === 'level' &&
      primaryLesson > 0 &&
      level > 0 &&
      N.progress.canEarnCredit(stateBefore, primaryLesson, level);
    var nextWasLocked =
      kind === 'level' &&
      primaryLesson > 0 &&
      level < N.progress.MAX_LEVEL &&
      !N.progress.isLevelUnlocked(stateBefore, primaryLesson, level + 1);

    var points = 0;
    var certificate = null;
    var crown = false;

    if (records.points) {
      points = correct * 10 + (passed ? 20 : 0);
    }

    N.store.update(function (state) {
      if (kind === 'level' && primaryLesson > 0 && level > 0) {
        var bucket = N.store.ensureLesson(primaryLesson);
        var key = String(level);
        if (!U.isPlainObject(bucket.levels[key])) bucket.levels[key] = {};
        var levelRecord = bucket.levels[key];
        levelRecord.attempts = (Number(levelRecord.attempts) || 0) + 1;
        levelRecord.lastAt = finishedAt;
        levelRecord.lastPercent = percent;
        levelRecord.examAttempts = (Number(levelRecord.examAttempts) || 0) + 1;
        if (passed && levelCreditApplied) {
          levelRecord.best = Math.max(Number(levelRecord.best) || 0, percent);
          levelRecord.passed = true;
          levelRecord.stars = Math.max(Number(levelRecord.stars) || 0, 1);
          levelRecord.examPassed = true;
          levelRecord.examBest = Math.max(Number(levelRecord.examBest) || 0, percent);
        }
        state.lastActivity = {
          lessonId: primaryLesson,
          level: level,
          at: finishedAt
        };
      }

      if (records.crown && passed && primaryLesson > 0) {
        var crownBucket = N.store.ensureLesson(primaryLesson);
        crownBucket.crown = {
          at: (crownBucket.crown && crownBucket.crown.at) || finishedAt,
          percent: Math.max(
            Number(crownBucket.crown && crownBucket.crown.percent) || 0,
            percent
          )
        };
        crown = true;
      }

      if (records.certificate && passed) {
        if (!Array.isArray(state.certificates)) state.certificates = [];
        certificate = {
          id: 'cert-' + Date.now() + '-' + active.id,
          kind: 'final',
          at: finishedAt,
          percent: percent,
          correct: correct,
          total: total,
          lessons: active.lessons.length
        };
        state.certificates.unshift(certificate);
        state.certificates = state.certificates.slice(0, 10);
      }

      if (records.points) {
        if (!U.isPlainObject(state.daily)) state.daily = {};
        state.daily.lastDay = U.dayKey();
        state.daily.attempts = (Number(state.daily.attempts) || 0) + 1;
        state.daily.bestPercent = Math.max(Number(state.daily.bestPercent) || 0, percent);
        state.daily.points = (Number(state.daily.points) || 0) + points;
        state.daily.lastResult = {
          at: finishedAt,
          correct: correct,
          total: total,
          percent: percent,
          passed: !!passed,
          points: points
        };
        state.totals.points = (Number(state.totals.points) || 0) + points;
      }

      N.progress.recordWeakness(state, active.items, active.answers);

      if (records.mistakes) {
        wrong.forEach(function (item) {
          N.progress.addMistake(state, {
            lesson: item.lessonId,
            level: item.level,
            passageId: item.passageId,
            questionId: item.questionId
          });
        });
      }

      if (kind !== 'quick') {
        state.totals.answered = (Number(state.totals.answered) || 0) + active.answered;
        state.totals.correct = (Number(state.totals.correct) || 0) + correct;
        state.totals.sessions = (Number(state.totals.sessions) || 0) + 1;
      }

      if (records.history) {
        state.examHistory.unshift({
          kind: kind,
          title: active.title || info.label,
          at: finishedAt,
          lessons: active.lessons.slice(),
          level: level,
          score: correct,
          correct: correct,
          total: total,
          percent: percent,
          passPercent: passPercent,
          passed: passed,
          minutes: Math.round(durationSec / 60),
          durationSec: durationSec
        });
        state.examHistory = state.examHistory.slice(0, 20);
      }

      N.progress.touchStreak(state);
    });

    var stateAfter = N.store.get();
    var nextUnlocked =
      levelCreditApplied &&
      primaryLesson > 0 &&
      level < N.progress.MAX_LEVEL &&
      N.progress.isLevelUnlocked(stateAfter, primaryLesson, level + 1);
    var openedLevel = passed && nextWasLocked && nextUnlocked ? level + 1 : null;

    var result = {
      sessionId: active.id,
      mode: MODES.exam,
      kind: kind,
      title: active.title || info.label,
      lessonId: primaryLesson,
      lessonTitle: active.title || info.label,
      lessons: active.lessons.slice(),
      level: level,
      levels: (active.levels || []).slice(),
      timerMin: active.timerMin,
      total: total,
      correct: correct,
      wrong: wrong.length,
      unanswered: total - active.answered,
      percent: percent,
      passPercent: passPercent,
      passed: passed,
      recorded: !!records.history,
      mistakesRecorded: !!records.mistakes,
      levelCreditApplied: levelCreditApplied,
      credit: false,
      credited: false,
      stars: 0,
      unlockedNext: !!openedLevel,
      openedLevel: openedLevel,
      nextLevel: nextUnlocked ? level + 1 : null,
      crown: crown,
      certificate: certificate,
      points: points,
      mastered: false,
      durationSec: durationSec,
      at: finishedAt,
      byType: typeBreakdown(active.items, active.answers),
      byDifficulty: N.examEngine
        ? N.examEngine.distribution(active.items)
        : { easy: 0, medium: 0, hard: 0 },
      wrongItems: wrong
    };

    active.finishedAt = finishedAt;
    active.result = result;
    examCurrent = null;
    lastResult = result;
    lastResultLoaded = true;
    persistResult(result);
    return result;
  }

  /* -------------------------------- النتيجة ------------------------------- */

  /** ملخّص دقة كل نوع سؤال: [{ type, total, correct, percent }] */
  function typeBreakdown(items, answers) {
    var order = [];
    var map = {};

    (items || []).forEach(function (item, index) {
      var type = item && item.type ? String(item.type) : 'mcq';
      if (!map[type]) {
        map[type] = { type: type, total: 0, correct: 0 };
        order.push(type);
      }
      map[type].total += 1;
      var record = answers ? answers[index] : null;
      if (record && record.correct) map[type].correct += 1;
    });

    return order.map(function (type) {
      var row = map[type];
      row.percent = U.percent(row.correct, row.total);
      return row;
    });
  }

  function persistResult(result) {
    try {
      window.sessionStorage.setItem(RESULT_KEY, JSON.stringify(result));
    } catch (e) {
      // تجاهل: النتيجة تبقى في الذاكرة داخل الجلسة الحالية
    }
  }

  /** آخر نتيجة: من الذاكرة، أو من sessionStorage بعد إعادة التحميل */
  function last() {
    if (lastResult) return lastResult;
    if (lastResultLoaded) return lastResult;
    lastResultLoaded = true;
    try {
      var raw = window.sessionStorage.getItem(RESULT_KEY);
      if (raw) lastResult = JSON.parse(raw);
    } catch (e) {
      lastResult = null;
    }
    return lastResult;
  }

  /** ينهي الجلسة، يحفظ التقدم والأخطاء، ويعيد النتيجة */
  function complete() {
    if (!current) return null;
    if (current.result) return current.result;

    var session = current;
    var total = session.items.length;
    var correct = session.correct;
    var percent = U.percent(correct, total);
    var passed = percent >= N.progress.PASS_MARK;
    var credit = session.credit;
    var credited = credit && passed;
    var finishedAt = new Date().toISOString();
    var wrong = [];

    session.items.forEach(function (item, index) {
      var answerRecord = session.answers[index];
      if (!answerRecord || answerRecord.correct) return;
      wrong.push({
        lessonId: item.lessonId || session.lessonId,
        passageId: item.passageId,
        questionId: item.questionId,
        passageText: item.passageText,
        prompt: item.prompt,
        type: item.type,
        word: item.word,
        wrong: item.wrong,
        chosenText: answerRecord.chosenText,
        answerText: item.answerText,
        explain: item.explain,
        level: item.level || session.level
      });
    });

    var stateBefore = N.store.get();
    var nextNumber = session.level + 1;
    var nextWasLocked =
      session.mode === MODES.practice &&
      nextNumber <= N.progress.MAX_LEVEL &&
      !N.progress.isLevelUnlocked(stateBefore, session.lessonId, nextNumber);

    N.store.update(function (state) {
      if (session.mode === MODES.practice) {
        var bucket = N.store.ensureLesson(session.lessonId);
        var key = String(session.level);
        if (!U.isPlainObject(bucket.levels[key])) bucket.levels[key] = {};
        var record = bucket.levels[key];

        record.attempts = (Number(record.attempts) || 0) + 1;
        record.lastAt = finishedAt;
        record.lastPercent = percent;

        if (credit) {
          record.best = Math.max(Number(record.best) || 0, percent);
          if (passed) {
            record.passed = true;
            record.stars = Math.max(Number(record.stars) || 0, 1);
          }
        }

        var addedSolved = 0;
        session.passages.forEach(function (passage) {
          if (state.solvedPassages.indexOf(String(passage.id)) === -1) addedSolved += 1;
          N.progress.markPassageSolved(state, passage.id);
        });
        record.solved = (Number(record.solved) || 0) + addedSolved;

        state.lastActivity = {
          lessonId: session.lessonId,
          level: session.level,
          at: finishedAt
        };
      } else if (session.mode === MODES.review) {
        session.items.forEach(function (item, index) {
          var answerRecord = session.answers[index];
          if (answerRecord && answerRecord.correct) {
            N.progress.removeMistake(state, item.passageId, item.questionId);
          }
        });
      }

      state.totals.answered = (Number(state.totals.answered) || 0) + session.answered;
      state.totals.correct = (Number(state.totals.correct) || 0) + correct;
      state.totals.sessions = (Number(state.totals.sessions) || 0) + 1;

      N.progress.recordWeakness(
        state,
        session.items.map(function (item) {
          return { lessonId: item.lessonId || session.lessonId, type: item.type };
        }),
        session.answers
      );

      wrong.forEach(function (item) {
        N.progress.addMistake(state, {
          lesson: item.lessonId,
          level: item.level,
          passageId: item.passageId,
          questionId: item.questionId
        });
      });
    });

    var state = N.store.get();
    var isPractice = session.mode === MODES.practice;
    var stats = isPractice ? N.progress.lessonStats(state, session.lessonId) : null;
    var nextUnlocked =
      isPractice &&
      nextNumber <= N.progress.MAX_LEVEL &&
      N.progress.isLevelUnlocked(state, session.lessonId, nextNumber);
    var nextLevel = nextUnlocked ? nextNumber : null;
    var nextGate =
      isPractice && !nextUnlocked && nextNumber <= N.progress.MAX_LEVEL
        ? N.progress.gateMessage(state, session.lessonId, nextNumber)
        : '';
    var result = {
      sessionId: session.id,
      mode: session.mode,
      lessonId: session.lessonId,
      lessonTitle: session.lessonTitle,
      level: session.level,
      total: total,
      correct: correct,
      wrong: wrong.length,
      percent: percent,
      passed: passed,
      credit: credit,
      credited: credited,
      stars: stats && stats.levels[session.level - 1] ? stats.levels[session.level - 1].stars : 0,
      unlockedNext: isPractice && credited && nextWasLocked && nextUnlocked,
      nextLevel: nextLevel,
      nextGate: nextGate,
      mastered: stats ? stats.mastered : false,
      durationSec: Math.max(
        0,
        Math.round((new Date(finishedAt) - new Date(session.startedAt)) / 1000)
      ),
      at: finishedAt,
      byType: typeBreakdown(session.items, session.answers),
      wrongItems: wrong
    };

    session.finishedAt = finishedAt;
    session.result = result;
    current = null;
    lastResult = result;
    lastResultLoaded = true;
    persistResult(result);
    return result;
  }

  function clear() {
    current = null;
    examCurrent = null;
    lastResult = null;
    lastResultLoaded = true;
    try {
      window.sessionStorage.removeItem(RESULT_KEY);
    } catch (e) {
      // لا شيء
    }
  }

  N.session = {
    MODES: MODES,
    LEVEL_INFO: LEVEL_INFO,
    QUESTION_TYPES: QUESTION_TYPES,
    typeBreakdown: typeBreakdown,
    start: start,
    startReview: startReview,
    startExam: startExam,
    exam: exam,
    examAnswer: examAnswer,
    examSelected: examSelected,
    examGoTo: examGoTo,
    examNext: examNext,
    examPrevious: examPrevious,
    examProgress: examProgress,
    examRemaining: examRemaining,
    examExpired: examExpired,
    completeExam: completeExam,
    get: get,
    current: currentItem,
    currentAnswer: currentAnswer,
    progress: progressInfo,
    answer: answer,
    advance: advance,
    complete: complete,
    last: last,
    clear: clear,
    levelInfo: levelInfo,
    normalizeToken: normalizeToken,
    tokensMatch: tokensMatch,
    tokenize: tokenize,
    findPassage: findPassage,
    findQuestion: findQuestion,
    canEarnCredit: canEarnCredit
  };
})(window.Nahw = window.Nahw || {});
