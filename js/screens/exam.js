/* ==========================================================================
   screens/exam.js — مركز الاختبارات الثمانية ومحرك تشغيلها
   الحزمة ٥: تدريب سريع، اختبار المستوى، اختبار الدرس، اختبار القسم،
   الاختبار المختلط، الاختبار النهائي، مراجعة الأخطاء، وتحدي اليوم.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var view = N.questionView;
  var engine = N.examEngine;

  var COUNT_OPTIONS = [10, 20, 30];
  var TIMER_OPTIONS = [0, 10, 20, 30];
  var LEVEL_OPTIONS = [0].concat(N.progress ? N.progress.LEVELS : [1, 2, 3, 4, 5, 6, 7]);

  var selection = null; // اختيارات آخر زيارة لشاشة الاختبار المختلط
  var ticker = null; // مؤقت العد التنازلي

  function stopTicker() {
    if (ticker) {
      window.clearInterval(ticker);
      ticker = null;
    }
  }

  window.addEventListener('hashchange', stopTicker);

  /* -------------------------------- أدوات -------------------------------- */

  function lessonsWithContent(lessons) {
    return engine.contentLessons(lessons);
  }

  function questionsLabel(count) {
    if (!count) return 'بلا أسئلة محددة';
    return U.arabicPlural(count, {
      one: 'سؤال واحد',
      two: 'سؤالان',
      few: 'أسئلة',
      many: 'سؤالًا'
    });
  }

  function minutesLabel(minutes) {
    return minutes ? 'مؤقت ' + U.toArabicDigits(minutes) + ' دقيقة' : 'بلا مؤقت';
  }

  function passLabel(percent) {
    return percent == null ? 'بلا نسبة نجاح' : 'النجاح ' + U.toArabicDigits(percent) + '٪';
  }

  function levelName(level) {
    var info = N.session.levelInfo(level);
    return info ? info.name : 'المستوى ' + U.toArabicDigits(level);
  }

  function context() {
    return data.loadLessons().then(function (lessons) {
      return data.loadExams().then(function (exams) {
        return {
          state: N.store.get(),
          lessons: lessons.filter(function (lesson) {
            return !!lesson.ready;
          }),
          exams: exams
        };
      });
    });
  }

  function specFor(kind, options) {
    var opts = options || {};
    return engine.resolveSpec(kind, {
      examData: opts.exams,
      lessons: opts.lessons,
      levels: opts.levels,
      level: opts.level,
      count: opts.count,
      minutes: opts.minutes,
      passPercent: opts.passPercent,
      title: opts.title
    });
  }

  function startSpec(spec, lessonIds) {
    var ids = (lessonIds && lessonIds.length ? lessonIds : spec.lessons).map(Number);
    if (!ids.length) {
      ui.toast('اختر درسًا واحدًا على الأقل.', { type: 'danger' });
      return Promise.resolve(false);
    }

    return data.loadBundles(ids).then(function (bundles) {
      var started = N.session.startExam({
        kind: spec.kind,
        spec: spec,
        lessons: ids,
        bundles: bundles
      });

      if (!started.ok) {
        ui.toast(
          started.error === 'empty'
            ? 'لا توجد أسئلة متاحة لهذا الاختبار. جرّب مستوى أو درسًا آخر.'
            : 'تعذّر تجهيز الاختبار.',
          { type: 'danger' }
        );
        return false;
      }

      N.router.navigate('/exam/run');
      return true;
    });
  }

  function startButton(label, onclick, options) {
    var opts = options || {};
    return ui.el(
      'button',
      {
        type: 'button',
        class: 'btn ' + (opts.primary === false ? 'btn--ghost' : 'btn--primary') + ' btn--block',
        disabled: !!opts.disabled,
        onclick: onclick
      },
      [ui.icon(opts.icon || 'play', { size: 18 }), label]
    );
  }

  function availabilityBanner(avail) {
    if (avail.available) {
      return ui.el('div', { class: 'banner banner--success' }, [
        ui.el('span', { class: 'banner__icon' }, [ui.icon('check', { size: 20 })]),
        ui.el('div', {}, [
          ui.el('strong', { class: 'banner__title', text: 'الاختبار متاح' }),
          ui.el('span', { class: 'text-sm', text: 'استوفيت شروط هذا النوع، ويمكنك البدء الآن.' })
        ])
      ]);
    }

    return ui.el('div', { class: 'banner banner--accent' }, [
      ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
      ui.el('div', {}, [
        ui.el('strong', { class: 'banner__title', text: 'الاختبار مقفل' }),
        ui.el('span', { class: 'text-sm', text: avail.reason || 'أكمل الشروط المطلوبة أولًا.' })
      ])
    ]);
  }

  function specChips(spec) {
    return ui.el('div', { class: 'exam-type__meta' }, [
      ui.el('span', { class: 'chip', text: questionsLabel(spec.count) }),
      ui.el('span', { class: 'chip' }, [ui.icon('clock', { size: 14 }), minutesLabel(spec.minutes)]),
      ui.el('span', {
        class: 'chip ' + (spec.passPercent == null ? 'chip--muted' : 'chip--primary'),
        text: passLabel(spec.passPercent)
      })
    ]);
  }

  /* ------------------------------ مركز الاختبارات ------------------------------ */

  function hubAvailability(kind, ctx) {
    var state = ctx.state;
    var lessons = ctx.lessons;
    var content = lessonsWithContent(lessons);

    if (kind === 'level') {
      var levelReady = content.some(function (lesson) {
        return N.progress.LEVELS.some(function (level) {
          return engine.levelHasContent(lesson, level) &&
            N.progress.levelStats(state, lesson.id, level).attempts > 0;
        });
      });
      return {
        available: levelReady,
        reason: content.length
          ? levelReady
            ? ''
            : 'أكمل تدريب مستوى واحد على الأقل، ثم عُد لاختبار المستوى.'
          : 'لا توجد دروس مبنية بعد.'
      };
    }

    if (kind === 'lesson') {
      var lessonReady = content.some(function (lesson) {
        return N.progress.lessonStats(state, lesson.id).passedCount >= 3;
      });
      return {
        available: lessonReady,
        reason: content.length
          ? lessonReady
            ? ''
            : 'اجتز ثلاثة مستويات في درس واحد على الأقل لفتح اختبار الدرس الشامل.'
          : 'لا توجد دروس مبنية بعد.'
      };
    }

    if (kind === 'section') {
      var sectionRows = data.SECTIONS.map(function (section) {
        return {
          section: section,
          lessons: content.filter(function (lesson) {
            return Number(lesson.id) >= section.from && Number(lesson.id) <= section.to;
          })
        };
      }).filter(function (row) {
        return row.lessons.length > 0;
      });
      var sectionReady = sectionRows.some(function (row) {
        return engine.availability('section', {
          state: state,
          lessons: lessons,
          section: row.section
        }).available;
      });
      return {
        available: sectionReady,
        reason: sectionRows.length
          ? sectionReady
            ? ''
            : 'أتقن درسين في قسم واحد على الأقل لفتح اختبار القسم.'
          : 'لا توجد دروس مبنية في الأقسام بعد.'
      };
    }

    return engine.availability(kind, { state: state, lessons: lessons });
  }

  function typeCard(kind, ctx, options) {
    var opts = options || {};
    var info = engine.info(kind);
    var spec = specFor(kind, { exams: ctx.exams });
    var avail = opts.availability || hubAvailability(kind, ctx);
    var locked = !avail.available;

    var card = ui.el('article', {
      class: 'exam-type' + (locked ? ' exam-type--locked' : ' exam-type--ready')
    });

    card.appendChild(
      ui.el('div', { class: 'exam-type__head' }, [
        ui.el('span', { class: 'exam-type__icon' }, [ui.icon(info.icon, { size: 22 })]),
        ui.el('div', { class: 'exam-type__title-wrap' }, [
          ui.el('h2', { class: 'exam-type__title', text: opts.title || info.label }),
          ui.el('p', { class: 'exam-type__description', text: opts.description || info.description })
        ])
      ])
    );

    card.appendChild(specChips(spec));

    if (locked) {
      card.appendChild(
        ui.el('p', { class: 'exam-type__note exam-type__note--locked' }, [
          ui.icon('lock', { size: 14 }),
          ui.el('span', { text: avail.reason })
        ])
      );
    } else if (opts.note) {
      card.appendChild(ui.el('p', { class: 'exam-type__note', text: opts.note }));
    }

    card.appendChild(
      ui.el('a', {
        class: 'btn ' + (locked ? 'btn--ghost' : 'btn--primary') + ' btn--block',
        href: opts.href,
        text: locked ? 'عرض الشروط' : opts.action || 'ابدأ'
      })
    );

    return card;
  }

  function historyRows(state) {
    var history = Array.isArray(state.examHistory) ? state.examHistory.slice(0, 5) : [];
    if (!history.length) {
      return ui.el('div', { class: 'empty-state' }, [
        ui.el('span', { class: 'empty-state__icon' }, [ui.icon('exam', { size: 26 })]),
        ui.el('h3', { class: 'empty-state__title', text: 'لا اختبارات مسجلة بعد' }),
        ui.el('p', {
          class: 'empty-state__text',
          text: 'ابدأ بأي نوع من الأنواع الـ' + U.toArabicDigits(engine.kindCount) + '، وستظهر نتيجته هنا وفي لوحة التقدم.'
        })
      ]);
    }

    var list = ui.el('div', { class: 'history-list' });
    history.forEach(function (entry) {
      var percent = Number(entry.percent) || 0;
      var pass = entry.passPercent != null ? Number(entry.passPercent) : null;
      var tone =
        pass == null ? 'chip--primary' : percent >= pass ? 'chip--success' : 'chip--warning';
      list.appendChild(
        ui.el('div', { class: 'history-row' }, [
          ui.el('div', { class: 'history-row__main' }, [
            ui.el('span', {
              class: 'history-row__title',
              text: entry.title || (engine.info(entry.kind) || {}).label || 'اختبار'
            }),
            ui.el('span', {
              class: 'history-row__meta',
              text:
                U.formatDate(entry.at) +
                ' · ' +
                U.toArabicDigits(entry.correct) +
                ' من ' +
                U.toArabicDigits(entry.total) +
                ' · ' +
                U.lessonCountLabel((entry.lessons || []).length)
            })
          ]),
          ui.el('span', {
            class: 'chip ' + tone,
            text: U.toArabicDigits(percent) + '٪'
          }),
          entry.durationSec != null
            ? ui.el('span', { class: 'history-row__time', text: U.formatTime(entry.durationSec) })
            : null
        ])
      );
    });
    return list;
  }

  function hubScreen(root, ctx) {
    root.appendChild(
      ui.pageHead({
        eyebrow: 'مركز الاختبارات',
        title: U.toArabicDigits(engine.kindCount) + ' أنواع من الاختبارات',
        subtitle:
          'كل نوع له شروطه وعدد أسئلته ومؤقته ونسبته. النتائج المسجلة تظهر في لوحة التقدم،'
          + ' والاختبارات لا تفتح المستويات إلا اختبار المستوى.'
      })
    );

    var running = N.session.exam();
    if (running) {
      root.appendChild(
        ui.el('div', { class: 'banner banner--accent' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('play', { size: 20 })]),
          ui.el('div', { class: 'banner__grow' }, [
            ui.el('strong', { class: 'banner__title', text: 'لديك اختبار جارٍ' }),
            ui.el('span', {
              class: 'text-sm',
              text: running.title + ' · ' + questionsLabel(running.items.length)
            })
          ]),
          ui.el('a', {
            class: 'btn btn--sm btn--primary',
            href: '#/exam/run',
            text: 'تابع الاختبار'
          })
        ])
      );
    }

    var mistakes = N.progress.mistakeCount(ctx.state);
    var daily = engine.availability('daily', ctx);
    var grid = ui.el('div', { class: 'exam-types' });

    grid.appendChild(
      typeCard('quick', ctx, {
        href: '#/exam/quick',
        note: 'لا يُسجَّل في سجل الاختبارات، ويكفي لحفظ السلسلة اليومية.'
      })
    );
    grid.appendChild(
      typeCard('level', ctx, {
        href: '#/exam/level',
        note: 'بعد إتمام تدريب المستوى، ونجاحه يفتح المستوى التالي.'
      })
    );
    grid.appendChild(
      typeCard('lesson', ctx, {
        href: '#/exam/lesson',
        note: 'بعد اجتياز ثلاثة مستويات، ونجاحه يمنح تاج الدرس.'
      })
    );
    grid.appendChild(
      typeCard('section', ctx, {
        href: '#/exam/section',
        note: 'بعد إتقان درسين في القسم، ويغطي دروسه المبنية.'
      })
    );
    grid.appendChild(
      typeCard('mixed', ctx, {
        href: '#/exam/mixed',
        note: 'اختيار حر للدروس والمستوى وعدد الأسئلة والمؤقت.'
      })
    );
    grid.appendChild(
      typeCard('final', ctx, {
        href: '#/final',
        note: 'محاكاة كاملة من الدروس المتقنة، مع شهادة داخلية عند النجاح.'
      })
    );
    grid.appendChild(
      typeCard('mistakes', ctx, {
        href: '#/review',
        availability: {
          available: mistakes > 0,
          reason: mistakes ? '' : 'لا توجد أخطاء محفوظة بعد.'
        },
        note: mistakes ? U.toArabicDigits(mistakes) + ' خطأ محفوظ للمراجعة.' : ''
      })
    );
    grid.appendChild(
      typeCard('daily', ctx, {
        href: '#/daily',
        availability: daily,
        note: daily.available
          ? 'تحدٍّ جديد اليوم: ' + questionsLabel(engine.facts('daily').questions) + ' في ' + U.toArabicDigits(engine.facts('daily').minutes) + ' دقائق.'
          : daily.reason
      })
    );

    root.appendChild(grid);

    root.appendChild(
      ui.card(
        {
          title: 'آخر الاختبارات',
          subtitle: 'الأنواع المسجلة في سجل النتائج (لا يشمل التدريب السريع وتحدي اليوم).',
          icon: 'chart',
          action: ui.el('a', { class: 'btn btn--sm btn--soft', href: '#/dashboard' }, ['لوحة التقدم'])
        },
        [historyRows(ctx.state)]
      )
    );
  }

  /* ------------------------- اختيار الدروس للاختبار ------------------------- */

  function lessonRow(lesson, meta, actionLabel, onclick) {
    return ui.el('div', { class: 'exam-lesson' }, [
      ui.el('div', { class: 'exam-lesson__main' }, [
        ui.el('span', { class: 'exam-lesson__id', text: U.toArabicDigits(lesson.id) }),
        ui.el('div', {}, [
          ui.el('span', {
            class: 'exam-lesson__title',
            text: lesson.title || 'الدرس ' + U.toArabicDigits(lesson.id)
          }),
          ui.el('span', { class: 'exam-lesson__meta', text: meta })
        ])
      ]),
      ui.el(
        'button',
        {
          type: 'button',
          class: 'btn btn--sm btn--soft',
          onclick: onclick
        },
        [actionLabel]
      )
    ]);
  }

  function lessonListCard(lessons, renderRow, options) {
    var opts = options || {};
    var list = ui.el('div', { class: 'exam-lesson-list' });
    lessons.forEach(function (lesson) {
      list.appendChild(renderRow(lesson));
    });
    return ui.card(
      {
        title: opts.title || 'اختر الدرس',
        subtitle: opts.subtitle || 'الدروس المبنية فقط تظهر هنا.',
        icon: 'book'
      },
      [list]
    );
  }

  /* ----------------------------- تدريب سريع ----------------------------- */

  function quickScreen(root, ctx) {
    root.appendChild(
      ui.pageHead({
        eyebrow: 'تدريب سريع',
        title: 'خمسة أسئلة، بلا ضغط',
        subtitle:
          'اختر درسًا وسنعرض خمسة أسئلة من مستوياته. لا مؤقت ولا تسجيل في سجل الاختبارات،'
          + ' ولكن السلسلة اليومية تُحفظ.'
      })
    );

    var content = lessonsWithContent(ctx.lessons);
    if (!content.length) {
      root.appendChild(
        ui.comingSoon({
          icon: 'exam',
          title: 'لا أسئلة مبنية بعد',
          text: 'تُضاف أسئلة التدريب مع حزم المحتوى. يمكنك قراءة الشرح والأمثلة الآن.',
          backLabel: 'مركز الاختبارات',
          backHref: '#/exam'
        })
      );
      return;
    }

    root.appendChild(
      lessonListCard(
        content,
        function (lesson) {
          var total = Number(lesson.counts && lesson.counts.questions) || 0;
          return lessonRow(
            lesson,
            questionsLabel(total) + ' متاحة · ' + U.arabicPlural(N.progress.LEVELS.length, { few: 'مستويات', many: 'مستوى' }),
            'ابدأ',
            function () {
              var spec = specFor('quick', { exams: ctx.exams, lessons: [lesson.id] });
              startSpec(spec, [lesson.id]);
            }
          );
        },
        {
          title: 'اختر درسًا للتدريب السريع',
          subtitle: 'خمسة أسئلة عشوائية متوازنة من مستويات الدرس.'
        }
      )
    );
  }

  /* ---------------------------- اختبار المستوى ---------------------------- */

  function levelScreen(root, ctx) {
    var content = lessonsWithContent(ctx.lessons);
    root.appendChild(
      ui.pageHead({
        eyebrow: 'اختبار المستوى',
        title: 'اختبر مستوى واحدًا',
        subtitle:
          'عشرة أسئلة من المستوى المختار بعد إتمام تدريبه. النجاح بنسبة ٧٠٪ يفتح المستوى التالي،'
          + ' وهو بديل معتمد عن النجاح في التدريب.'
      })
    );

    if (!content.length) {
      root.appendChild(
        ui.comingSoon({
          icon: 'exam',
          title: 'لا أسئلة مبنية بعد',
          text: 'تُضاف أسئلة الاختبار مع حزم المحتوى.',
          backLabel: 'مركز الاختبارات',
          backHref: '#/exam'
        })
      );
      return;
    }

    var chosenLesson = content[0];
    var chosenLevel = 1;
    var currentStats = null;

    function firstLevelWithContent(lesson) {
      var levels = (N.progress.LEVELS || []).filter(function (level) {
        return engine.levelHasContent(lesson, level);
      });
      return levels.length ? levels[0] : 1;
    }

    chosenLevel = firstLevelWithContent(chosenLesson);

    var lessonWrap = ui.el('div', { class: 'exam-pickers' });
    var levelWrap = ui.el('div', { class: 'exam-level-pickers' });
    var detail = ui.el('div', { class: 'exam-picker-detail' });
    var startHost = ui.el('div', { class: 'exam-start' });

    function refresh() {
      ui.clear(levelWrap);
      (N.progress.LEVELS || []).forEach(function (level) {
        var hasContent = engine.levelHasContent(chosenLesson, level);
        var stats = N.progress.levelStats(ctx.state, chosenLesson.id, level);
        var active = level === chosenLevel;
        var button = ui.el(
          'button',
          {
            type: 'button',
            class:
              'exam-level-pick level-card--' +
              level +
              (active ? ' exam-level-pick--active' : '') +
              (hasContent ? '' : ' exam-level-pick--empty'),
            'aria-pressed': active ? 'true' : 'false',
            onclick: function () {
              chosenLevel = level;
              refresh();
            }
          },
          [
            ui.el('span', { class: 'level-badge', dataset: { level: String(level) } }, [
              'المستوى ' + U.toArabicDigits(level)
            ]),
            ui.el('span', { class: 'exam-level-pick__name', text: levelName(level) }),
            ui.el('span', {
              class: 'exam-level-pick__meta',
              text: hasContent
                ? stats.passed
                  ? 'أفضل ' + U.toArabicDigits(stats.best) + '٪ · اجتزته'
                  : stats.attempts
                    ? 'أفضل ' + U.toArabicDigits(stats.best) + '٪ · جرّبته'
                    : 'لم تُجرّبه بعد'
                : 'بانتظار القطع'
            })
          ]
        );
        levelWrap.appendChild(button);
      });

      var avail = engine.availability('level', {
        state: ctx.state,
        lessons: ctx.lessons,
        lessonId: chosenLesson.id,
        level: chosenLevel
      });
      currentStats = avail;

      ui.clear(detail);
      detail.appendChild(availabilityBanner(avail));

      ui.clear(startHost);
      var spec = specFor('level', {
        exams: ctx.exams,
        lessons: [chosenLesson.id],
        level: chosenLevel
      });
      startHost.appendChild(
        startButton(
          'ابدأ اختبار المستوى ' + U.toArabicDigits(chosenLevel),
          function () {
            startSpec(spec, [chosenLesson.id]);
          },
          { disabled: !avail.available, icon: 'target' }
        )
      );
    }

    content.forEach(function (lesson) {
      var button = ui.el(
        'button',
        {
          type: 'button',
          class: 'option exam-pick',
          'aria-pressed': lesson.id === chosenLesson.id ? 'true' : 'false',
          onclick: function () {
            chosenLesson = lesson;
            chosenLevel = firstLevelWithContent(lesson);
            var picks = lessonWrap.querySelectorAll('.exam-pick');
            for (var i = 0; i < picks.length; i += 1) {
              picks[i].setAttribute('aria-pressed', 'false');
            }
            button.setAttribute('aria-pressed', 'true');
            refresh();
          }
        },
        [
          ui.el('span', { class: 'option__key', 'aria-hidden': 'true' }, [
            U.toArabicDigits(lesson.id)
          ]),
          ui.el('span', {
            class: 'option__text',
            text: lesson.title || 'الدرس ' + U.toArabicDigits(lesson.id)
          }),
          ui.el('span', { class: 'exam-pick__hint', text: questionsLabel(lesson.counts.questions) })
        ]
      );
      lessonWrap.appendChild(button);
    });

    root.appendChild(
      ui.card(
        {
          title: 'الدرس والمستوى',
          subtitle: 'اختر درسًا ثم مستوى. الشرط مكتوب أسفل المستويات.',
          icon: 'target'
        },
        [lessonWrap, levelWrap]
      )
    );
    root.appendChild(detail);
    root.appendChild(startHost);

    var unpassed = content.filter(function (lesson) {
      return N.progress.levelStats(ctx.state, lesson.id, 1).attempts === 0;
    });
    if (unpassed.length) {
      root.appendChild(
        ui.el('p', {
          class: 'text-xs text-muted',
          text:
            'لم تُجرّب المستوى الأول بعد في: ' +
            unpassed
              .map(function (lesson) {
                return lesson.title || 'الدرس ' + U.toArabicDigits(lesson.id);
              })
              .join('، ') +
            '. أكمل تدريب المستوى أولًا ثم عُد للاختبار.'
        })
      );
    }

    refresh();
  }

  /* ------------------------- اختبار الدرس الشامل ------------------------- */

  function lessonScreen(root, ctx) {
    var content = lessonsWithContent(ctx.lessons);
    root.appendChild(
      ui.pageHead({
        eyebrow: 'اختبار الدرس الشامل',
        title: 'عشرون سؤالًا من الدرس',
        subtitle:
          'بعد اجتياز ثلاثة مستويات على الأقل، اختبر الدرس كاملًا. النجاح بنسبة ٧٠٪ يمنح تاج الدرس'
          + ' ويُسجَّل في لوحة التقدم.'
      })
    );

    if (!content.length) {
      root.appendChild(
        ui.comingSoon({
          icon: 'exam',
          title: 'لا أسئلة مبنية بعد',
          text: 'تُضاف أسئلة الاختبار مع حزم المحتوى.',
          backLabel: 'مركز الاختبارات',
          backHref: '#/exam'
        })
      );
      return;
    }

    root.appendChild(
      lessonListCard(
        content,
        function (lesson) {
          var stats = N.progress.lessonStats(ctx.state, lesson.id);
          var crown = !!(ctx.state.lessons[String(lesson.id)] || {}).crown;
          return lessonRow(
            lesson,
            U.toArabicDigits(stats.passedCount) +
              ' من ٧ مستويات مجتازة' +
              (crown ? ' · تاج الدرس محقق' : ''),
            stats.passedCount >= 3 ? 'ابدأ' : 'الشروط',
            function () {
              N.router.navigate('/exam/lesson/' + lesson.id);
            }
          );
        },
        {
          title: 'اختر درسًا',
          subtitle: 'يظهر عدد المستويات المجتازة لكل درس؛ المطلوب ثلاثة.'
        }
      )
    );
  }

  function lessonConfirmScreen(root, ctx, routeCtx) {
    var lessonId = Number(routeCtx.params.lesson);
    var lesson = data.findLesson(ctx.lessons, lessonId);

    if (!lesson || !data.hasPassages(lesson)) {
      root.appendChild(
        ui.comingSoon({
          icon: 'alert',
          title: 'الدرس غير متاح',
          text: 'لا يوجد بنك أسئلة لهذا الدرس بعد.',
          backHref: '#/exam/lesson',
          backLabel: 'اختبارات الدروس'
        })
      );
      return;
    }

    var stats = N.progress.lessonStats(ctx.state, lessonId);
    var avail = engine.availability('lesson', {
      state: ctx.state,
      lessons: ctx.lessons,
      lessonId: lessonId
    });
    var spec = specFor('lesson', {
      exams: ctx.exams,
      lessons: [lessonId],
      title: lesson.title || 'الدرس ' + U.toArabicDigits(lessonId)
    });

    root.appendChild(
      ui.pageHead({
        eyebrow: 'اختبار الدرس الشامل',
        title: lesson.title || 'الدرس ' + U.toArabicDigits(lessonId),
        subtitle: 'أسئلة من مستويات الدرس السبعة بترتيب عشوائي وتوازن صعوبة.'
      })
    );

    root.appendChild(
      ui.card(
        {
          title: 'ملخص الاختبار',
          subtitle: 'النتيجة تُسجَّل، والأخطاء تُضاف إلى قائمة المراجعة.',
          icon: 'exam'
        },
        [
          specChips(spec),
          ui.el('div', { class: 'exam-progress-row' }, [
            ui.el('span', { text: 'المستويات المجتازة' }),
            ui.el('strong', {
              text: U.toArabicDigits(stats.passedCount) + ' من ' + U.toArabicDigits(N.progress.LEVELS.length)
            })
          ]),
          ui.levelMeter(stats.levels),
          availabilityBanner(avail),
          startButton(
            'ابدأ اختبار الدرس',
            function () {
              startSpec(spec, [lessonId]);
            },
            { disabled: !avail.available, icon: 'book' }
          )
        ]
      )
    );
  }

  /* ------------------------------ اختبار القسم ------------------------------ */

  function sectionRows(ctx) {
    return data.SECTIONS.map(function (section) {
      var sectionLessons = ctx.lessons.filter(function (lesson) {
        return Number(lesson.id) >= section.from && Number(lesson.id) <= section.to;
      });
      var content = sectionLessons.filter(function (lesson) {
        return data.hasPassages(lesson);
      });
      var mastered = content.filter(function (lesson) {
        return N.progress.isMastered(ctx.state, lesson.id);
      });
      var avail = engine.availability('section', {
        state: ctx.state,
        lessons: ctx.lessons,
        section: section
      });
      return {
        section: section,
        content: content,
        mastered: mastered,
        availability: avail
      };
    });
  }

  function sectionListScreen(root, ctx) {
    root.appendChild(
      ui.pageHead({
        eyebrow: 'اختبار القسم',
        title: 'اختر القسم',
        subtitle:
          'خمسة وعشرون سؤالًا من دروس القسم المبنية، بعد إتقان درسين فيه على الأقل.'
      })
    );

    var rows = sectionRows(ctx);
    var list = ui.el('div', { class: 'exam-section-list' });

    rows.forEach(function (row) {
      var section = row.section;
      var contentCount = row.content.length;
      var masteredCount = row.mastered.length;
      var ready = row.availability.available;

      list.appendChild(
        ui.el('div', { class: 'exam-section-row' + (ready ? '' : ' exam-section-row--locked') }, [
          ui.el('div', { class: 'exam-section-row__main' }, [
            ui.el('span', {
              class: 'exam-section-row__name',
              text: section.name
            }),
            ui.el('span', {
              class: 'exam-section-row__meta',
              text:
                (contentCount
                  ? U.toArabicDigits(contentCount) + ' دروس مبنية'
                  : 'لا دروس مبنية') +
                ' · ' +
                U.toArabicDigits(masteredCount) +
                ' من ٢ متقنة'
            }),
            !ready ? ui.el('span', { class: 'exam-section-row__note', text: row.availability.reason }) : null
          ]),
          ui.el('a', {
            class: 'btn btn--sm ' + (ready ? 'btn--primary' : 'btn--ghost'),
            href: '#/exam/section/' + section.id,
            text: ready ? 'ابدأ' : 'الشروط'
          })
        ])
      );
    });

    root.appendChild(ui.card({ title: 'الأقسام التسعة', icon: 'chart' }, [list]));
  }

  function sectionConfirmScreen(root, ctx, routeCtx) {
    var section = data.sectionById(routeCtx.params.id);
    if (!section) {
      root.appendChild(
        ui.comingSoon({
          icon: 'alert',
          title: 'قسم غير معروف',
          text: 'اختر قسمًا من قائمة الأقسام التسعة.',
          backHref: '#/exam/section',
          backLabel: 'اختبارات الأقسام'
        })
      );
      return;
    }

    var avail = engine.availability('section', {
      state: ctx.state,
      lessons: ctx.lessons,
      section: section
    });
    var ids = avail.lessons && avail.lessons.length
      ? avail.lessons
      : ctx.lessons
          .filter(function (lesson) {
            return Number(lesson.id) >= section.from && Number(lesson.id) <= section.to;
          })
          .map(function (lesson) {
            return lesson.id;
          });
    var spec = specFor('section', {
      exams: ctx.exams,
      lessons: ids,
      levels: [3, 4, 5, 6, 7],
      title: section.name
    });

    var lessonNames = ctx.lessons
      .filter(function (lesson) {
        return Number(lesson.id) >= section.from && Number(lesson.id) <= section.to;
      })
      .map(function (lesson) {
        return lesson.title || 'الدرس ' + U.toArabicDigits(lesson.id);
      });

    root.appendChild(
      ui.pageHead({
        eyebrow: 'اختبار القسم',
        title: section.name,
        subtitle: 'أسئلة من المستويات ٣–٧ في دروس القسم المبنية، بتوازن صعوبة وتغطية كل درس.'
      })
    );

    root.appendChild(
      ui.card(
        {
          title: 'ملخص الاختبار',
          subtitle: 'النجاح ٦٥٪، والنتيجة تُسجَّل دون تاج أو فتح مستويات.',
          icon: 'chart'
        },
        [
          specChips(spec),
          ui.el('p', {
            class: 'text-sm',
            text: lessonNames.length
              ? 'الدروس المشمولة: ' + lessonNames.join('، ') + '.'
              : 'لا توجد دروس مبنية في هذا القسم بعد.'
          }),
          availabilityBanner(avail),
          startButton(
            'ابدأ اختبار القسم',
            function () {
              startSpec(spec, ids);
            },
            { disabled: !avail.available, icon: 'chart' }
          )
        ]
      )
    );
  }

  /* ---------------------------- الاختبار المختلط ---------------------------- */

  function questionCount(bundle, level) {
    if (!bundle || !bundle.levels) return 0;
    var keys = level > 0 ? [String(level)] : Object.keys(bundle.levels);
    return keys.reduce(function (sum, key) {
      return (
        sum +
        data.passagesForLevel(bundle, key).reduce(function (inner, passage) {
          return inner + (Array.isArray(passage.questions) ? passage.questions.length : 0);
        }, 0)
      );
    }, 0);
  }

  function availableQuestions(lessonIds, bundles, level) {
    return lessonIds.reduce(function (sum, id) {
      return sum + questionCount(bundles[id] || bundles[String(id)], level);
    }, 0);
  }

  function levelLabel(level) {
    return level ? 'المستوى ' + U.toArabicDigits(level) : 'كل المستويات';
  }

  function defaultSelection(state, lessons) {
    var ids = lessons.map(function (lesson) {
      return lesson.id;
    });

    if (!selection) {
      selection = {
        lessonIds: ids,
        level: 0,
        count: U.clamp(Number(state.settings.examCount) || 20, 5, 30),
        timerMin: U.clamp(Number(state.settings.defaultTimer) || 0, 0, 60)
      };
      return selection;
    }

    var kept = selection.lessonIds.filter(function (id) {
      return ids.indexOf(id) !== -1;
    });
    selection.lessonIds = kept.length ? kept : ids;
    selection.level = LEVEL_OPTIONS.indexOf(Number(selection.level)) >= 0 ? Number(selection.level) : 0;
    selection.count = U.clamp(Number(selection.count) || 20, 5, 30);
    selection.timerMin = U.clamp(Number(selection.timerMin) || 0, 0, 60);
    return selection;
  }

  function mixedScreen(root, ctx) {
    var state = ctx.state;
    var bundles = ctx.bundles;
    var ready = ctx.lessons;

    root.appendChild(
      ui.pageHead({
        eyebrow: 'اختبار',
        title: 'اختبار مختلط',
        subtitle: 'أسئلة من عدة دروس ومستويات، مع مؤقت اختياري ومراجعة كاملة بعد التسليم.'
      })
    );

    var withContent = ready.filter(function (lesson) {
      return questionCount(bundles[lesson.id], 0) > 0;
    });
    var withoutContent = ready.filter(function (lesson) {
      return withContent.indexOf(lesson) === -1;
    });

    if (!withContent.length) {
      root.appendChild(
        ui.comingSoon({
          icon: 'exam',
          title: 'بنك الأسئلة لم يُضف بعد',
          text:
            'يُبنى الاختبار المختلط من أسئلة القطع، وقطع التدريب تُضاف في حزمة المحتوى. '
            + 'يمكنك قراءة الشرح والأمثلة ثم العودة للاختبار لاحقًا.',
          backLabel: 'العودة إلى مركز الاختبارات',
          backHref: '#/exam',
          secondary: { href: '#/dashboard', label: 'لوحة التقدم' }
        })
      );
      return;
    }

    var current = defaultSelection(state, withContent);

    var summaryText = ui.el('p', { class: 'exam-summary__text' });
    var start = startButton(
      'ابدأ الاختبار',
      function () {
        beginMixed(root, ctx);
      },
      { icon: 'play' }
    );

    function refreshSummary() {
      var available = availableQuestions(current.lessonIds, bundles, current.level);
      var effective = Math.min(current.count, available);

      summaryText.textContent = !current.lessonIds.length
        ? 'اختر درسًا واحدًا على الأقل.'
        : available
          ? 'سيُعرض ' +
            questionsLabel(effective) +
            ' من ' +
            U.arabicPlural(available, { few: 'أسئلة متاحة', many: 'سؤالًا متاحًا' }) +
            ' · ' +
            levelLabel(current.level) +
            (current.timerMin
              ? ' · مؤقت ' + U.toArabicDigits(current.timerMin) + ' دقيقة'
              : ' · بلا مؤقت')
          : 'لا أسئلة في الدروس والمستوى المحددين. غيّر الاختيار أو أضف مستويات أخرى.';

      start.disabled = !available;
    }

    var lessonList = ui.el('div', { class: 'exam-pickers' });

    withContent.forEach(function (lesson) {
      var button = ui.el(
        'button',
        {
          type: 'button',
          class: 'option exam-pick',
          'aria-pressed': current.lessonIds.indexOf(lesson.id) !== -1 ? 'true' : 'false',
          onclick: function () {
            var index = current.lessonIds.indexOf(lesson.id);
            if (index === -1) current.lessonIds.push(lesson.id);
            else current.lessonIds.splice(index, 1);
            button.setAttribute(
              'aria-pressed',
              current.lessonIds.indexOf(lesson.id) !== -1 ? 'true' : 'false'
            );
            refreshSummary();
          }
        },
        [
          ui.el('span', { class: 'option__key', 'aria-hidden': 'true' }, [
            U.toArabicDigits(lesson.id)
          ]),
          ui.el('span', {
            class: 'option__text',
            text: lesson.title || 'الدرس ' + U.toArabicDigits(lesson.id)
          }),
          ui.el('span', {
            class: 'exam-pick__hint',
            text: U.arabicPlural(questionCount(bundles[lesson.id], 0), {
              few: 'أسئلة',
              many: 'سؤالًا'
            })
          })
        ]
      );
      lessonList.appendChild(button);
    });

    var lessonsCard = ui.card(
      {
        title: 'الدروس',
        subtitle: 'اختر درسًا أو أكثر، وتؤخذ الأسئلة من الدروس السابقة المختارة فقط.',
        icon: 'book',
        action: ui.el('div', { class: 'row' }, [
          ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--sm btn--ghost',
              onclick: function () {
                current.lessonIds = withContent.map(function (lesson) {
                  return lesson.id;
                });
                var picks = lessonList.querySelectorAll('.exam-pick');
                for (var i = 0; i < picks.length; i += 1) picks[i].setAttribute('aria-pressed', 'true');
                refreshSummary();
              }
            },
            ['تحديد الكل']
          ),
          ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--sm btn--ghost',
              onclick: function () {
                current.lessonIds = [];
                var picks = lessonList.querySelectorAll('.exam-pick');
                for (var i = 0; i < picks.length; i += 1) picks[i].setAttribute('aria-pressed', 'false');
                refreshSummary();
              }
            },
            ['إلغاء التحديد']
          )
        ])
      },
      [lessonList]
    );
    root.appendChild(lessonsCard);

    if (withoutContent.length) {
      root.appendChild(
        ui.el('p', {
          class: 'text-xs text-muted',
          text:
            'دروس قيد الإعداد ولن تدخل الاختبار: ' +
            withoutContent
              .map(function (lesson) {
                return 'الدرس ' + U.toArabicDigits(lesson.id);
              })
              .join('، ')
        })
      );
    }

    var levelGroup = ui.segmented(
      LEVEL_OPTIONS.map(function (level) {
        return { value: level, label: level ? U.toArabicDigits(level) : 'كل المستويات' };
      }),
      current.level,
      function (value) {
        current.level = value;
        ui.markSegmented(levelGroup, value);
        refreshSummary();
      },
      'اختيار مستويات الأسئلة'
    );

    root.appendChild(
      ui.card(
        {
          title: 'المستوى',
          subtitle: '«كل المستويات» يخلط الأسئلة من المستويات السبعة.',
          icon: 'target'
        },
        [levelGroup]
      )
    );

    var countGroup = ui.segmented(
      COUNT_OPTIONS.map(function (value) {
        return {
          value: value,
          label: U.arabicPlural(value, { few: 'أسئلة', many: 'سؤالًا' })
        };
      }),
      current.count,
      function (value) {
        current.count = value;
        ui.markSegmented(countGroup, value);
        refreshSummary();
      },
      'عدد أسئلة الاختبار'
    );

    var timerGroup = ui.segmented(
      TIMER_OPTIONS.map(function (value) {
        return {
          value: value,
          label: value ? U.toArabicDigits(value) + ' دقيقة' : 'بدون مؤقت'
        };
      }),
      current.timerMin,
      function (value) {
        current.timerMin = value;
        ui.markSegmented(timerGroup, value);
        refreshSummary();
      },
      'مؤقت الاختبار'
    );

    root.appendChild(
      ui.card(
        {
          title: 'عدد الأسئلة والمؤقت',
          subtitle: 'يُقتصر العدد على الأسئلة المتاحة فعلًا، وينهي المؤقت الاختبار تلقائيًا.',
          icon: 'clock'
        },
        [
          ui.el('div', { class: 'exam-field' }, [
            ui.el('span', { class: 'exam-field__label', text: 'عدد الأسئلة' }),
            countGroup
          ]),
          ui.el('div', { class: 'exam-field' }, [
            ui.el('span', { class: 'exam-field__label', text: 'المؤقت' }),
            timerGroup
          ])
        ]
      )
    );

    root.appendChild(
      ui.el('section', { class: 'card exam-summary' }, [
        ui.el('div', { class: 'exam-summary__head' }, [
          ui.icon('sparkles', { size: 20 }),
          ui.el('h2', { class: 'card__title', text: 'ملخص الاختبار' })
        ]),
        summaryText,
        start,
        ui.el('p', {
          class: 'text-xs text-muted',
          text: 'لا تظهر الإجابة الصحيحة أثناء الاختبار، والنتيجة تُسجَّل دون فتح مستويات.'
        })
      ])
    );

    refreshSummary();
  }

  function beginMixed(root, ctx) {
    var available = availableQuestions(selection.lessonIds, ctx.bundles, selection.level);
    if (!available) return;

    var spec = specFor('mixed', {
      exams: ctx.exams,
      lessons: selection.lessonIds,
      count: Math.min(selection.count, available),
      timerMin: selection.timerMin,
      minutes: selection.timerMin
    });
    spec.levels = selection.level > 0 ? [selection.level] : [1, 2, 3, 4, 5, 6, 7];
    spec.lessons = selection.lessonIds.slice();

    N.store.update(function (state) {
      state.settings.examCount = selection.count;
      state.settings.defaultTimer = selection.timerMin;
    });

    startSpec(spec, selection.lessonIds);
  }

  /* ----------------------------- شاشة الاختبار ---------------------------- */

  function examHeading(exam) {
    var info = engine.info(exam.kind);
    if (exam.kind === 'level') {
      return 'اختبار المستوى ' + U.toArabicDigits(exam.level) + ' — ' + (exam.title || info.label);
    }
    if (exam.kind === 'section' || exam.kind === 'lesson') {
      return exam.title || info.label;
    }
    if (exam.kind === 'quick') return 'تدريب سريع';
    if (exam.kind === 'daily') return 'تحدي اليوم';
    if (exam.kind === 'final') return 'الاختبار النهائي';
    return exam.lessons.length === 1
      ? 'اختبار من درس واحد'
      : 'اختبار من ' + U.lessonCountLabel(exam.lessons.length);
  }

  function examScreen(root, ctx, exam) {
    stopTicker();
    ui.clear(root);

    var info = engine.info(exam.kind);
    var timerEl = ui.el('span', { class: 'exam-timer', role: 'timer', 'aria-live': 'off' });
    var progressLabel = ui.el('span', { class: 'practice-bar__position' });
    var answeredLabel = ui.el('span', { class: 'practice-bar__points' });
    var barProgress = ui.progressBar(0, { label: 'تقدم الاختبار' });
    var passageCard = ui.el('section', { class: 'card practice-passage' });
    var questionCard = ui.el('section', { class: 'card practice-question' });
    var nav = ui.el('div', { class: 'exam-nav' });
    var confirmHost = ui.el('div', { class: 'exam-confirm', 'aria-live': 'polite' });

    var head = ui.pageHead({
      eyebrow: info.label,
      title: examHeading(exam),
      subtitle:
        'أجب بلا تغذية راجعة، ويمكنك تبديل إجابتك قبل التسليم. ' +
        (exam.kind === 'level'
          ? 'المستوى ' + U.toArabicDigits(exam.level)
          : exam.levels && exam.levels.length === 1
            ? 'المستوى ' + U.toArabicDigits(exam.levels[0])
            : 'كل المستويات') +
        ' · ' +
        (exam.passPercent == null ? 'بلا نسبة نجاح' : 'النجاح ' + U.toArabicDigits(exam.passPercent) + '٪')
    });

    var bar = ui.el('section', { class: 'practice-bar exam-bar', 'aria-label': 'حالة الاختبار' });
    var barTop = ui.el('div', { class: 'practice-bar__top' }, [
      ui.el('span', { class: 'chip chip--primary', text: 'قيد الاختبار' }),
      exam.endsAt ? timerEl : ui.el('span', { class: 'chip chip--muted', text: 'بلا مؤقت' }),
      answeredLabel,
      ui.el(
        'button',
        {
          type: 'button',
          class: 'btn btn--sm btn--ghost practice-bar__exit',
          onclick: function () {
            askSubmit();
          }
        },
        ['إنهاء الاختبار']
      )
    ]);
    var barLabel = ui.el('div', { class: 'progress__label' }, [
      progressLabel,
      ui.el('span', {
        class: 'progress__value',
        text: questionsLabel(exam.items.length)
      })
    ]);
    bar.appendChild(barTop);
    bar.appendChild(barLabel);
    bar.appendChild(barProgress);

    root.appendChild(head);
    root.appendChild(bar);
    root.appendChild(passageCard);
    root.appendChild(questionCard);
    root.appendChild(nav);
    root.appendChild(confirmHost);

    function updateBar() {
      var progress = N.session.examProgress();
      if (!progress) return;
      progressLabel.textContent =
        'السؤال ' + U.toArabicDigits(progress.index) + ' من ' + U.toArabicDigits(progress.total);
      answeredLabel.textContent = U.arabicPlural(progress.answered, {
        one: 'إجابة واحدة مسجلة',
        two: 'إجابتان مسجلتان',
        few: 'إجابات مسجلة',
        many: 'إجابة مسجلة'
      });
      barProgress.setAttribute('aria-valuenow', String(progress.percent));
      barProgress.querySelector('.progress__bar').style.width = progress.percent + '%';
    }

    function paintPassage(item) {
      view.renderPassage(passageCard, item, { onChoose: choose });
    }

    function paintQuestion(item) {
      var progress = N.session.examProgress();
      view.renderQuestion(questionCard, item, {
        onChoose: choose,
        position: progress ? { index: progress.index, total: progress.total } : null,
        showHint: false
      });
    }

    function markChoice() {
      var progress = N.session.examProgress();
      if (!progress || !progress.item) return;
      var selected = N.session.examSelected();

      if (progress.item.type === 'tap') {
        view.markPassage(passageCard, progress.item, {
          chosenText: selected ? selected.chosenText : '',
          reveal: false
        });
        return;
      }

      view.markOptions(questionCard, progress.item, {
        chosenIndex: selected ? selected.chosenIndex : null,
        reveal: false
      });
    }

    function paintNav() {
      ui.clear(nav);
      var progress = N.session.examProgress();
      var isFirst = progress.index === 1;
      var isLast = progress.index === progress.total;

      var back = ui.el(
        'button',
        {
          type: 'button',
          class: 'btn btn--ghost',
          disabled: isFirst,
          onclick: function () {
            if (N.session.examPrevious()) paintAll();
          }
        },
        [ui.icon('arrow', { size: 18 }), 'السابق']
      );

      var forward = isLast
        ? ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--primary',
              onclick: function () {
                askSubmit();
              }
            },
            [ui.icon('check', { size: 18 }), 'تسليم الاختبار']
          )
        : ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--primary',
              onclick: function () {
                if (N.session.examNext()) paintAll();
              }
            },
            ['السؤال التالي', ui.icon('arrow', { size: 18 })]
          );

      nav.appendChild(back);
      nav.appendChild(forward);
    }

    function paintAll() {
      var progress = N.session.examProgress();
      if (!progress || !progress.item) return;
      ui.clear(confirmHost);
      paintPassage(progress.item);
      paintQuestion(progress.item);
      paintNav();
      markChoice();
      updateBar();

      var prompt = questionCard.querySelector('.practice-question__prompt');
      if (prompt) {
        try {
          prompt.focus({ preventScroll: true });
        } catch (e) {
          prompt.focus();
        }
      }
    }

    function choose(value) {
      var recorded = N.session.examAnswer(value);
      if (!recorded.ok) return;
      markChoice();
      updateBar();
      ui.announce('سُجّلت إجابتك، ويمكنك تبديلها قبل التسليم.');
    }

    function askSubmit() {
      ui.clear(confirmHost);

      var progress = N.session.examProgress();
      var unanswered = progress.total - progress.answered;

      var submit = ui.el(
        'button',
        {
          type: 'button',
          class: 'btn btn--primary',
          onclick: function () {
            finish('سُلّم الاختبار، وهذه نتيجتك.');
          }
        },
        [ui.icon('check', { size: 18 }), 'تسليم الآن']
      );

      var cancel = ui.el(
        'button',
        {
          type: 'button',
          class: 'btn btn--ghost',
          onclick: function () {
            ui.clear(confirmHost);
            var prompt = questionCard.querySelector('.practice-question__prompt');
            if (prompt) prompt.focus({ preventScroll: true });
          }
        },
        ['متابعة الحل']
      );

      confirmHost.appendChild(
        ui.el('div', { class: 'card exam-confirm__box' }, [
          ui.el('div', { class: 'exam-confirm__head' }, [
            ui.icon('alert', { size: 20 }),
            ui.el('strong', { text: 'تسليم الاختبار؟' })
          ]),
          ui.el('p', {
            class: 'text-sm',
            text: unanswered
              ? 'لديك ' +
                U.arabicPlural(unanswered, {
                  one: 'سؤال واحد',
                  two: 'سؤالان',
                  few: 'أسئلة',
                  many: 'سؤالًا'
                }) +
                ' دون إجابة، وستُحسب غير صحيحة. يمكنك المتابعة أولًا.'
              : 'أجبت على كل الأسئلة. بعد التسليم تظهر النتيجة والمراجعة.'
          }),
          ui.el('div', { class: 'row' }, [submit, cancel])
        ])
      );

      try {
        submit.focus({ preventScroll: true });
      } catch (e) {
        submit.focus();
      }
    }

    function finish(message) {
      stopTicker();
      var result = N.session.completeExam();
      if (!result) {
        ui.toast('تعذّر تسليم الاختبار، أعد المحاولة.', { type: 'danger' });
        return;
      }
      ui.toast(message || 'سُلّم الاختبار.', { type: 'success', duration: 3200 });
      N.router.navigate('/result');
    }

    function updateTimer() {
      var remaining = N.session.examRemaining();
      if (remaining === null) return;
      timerEl.textContent = U.formatTime(remaining);
      timerEl.classList.toggle('exam-timer--low', remaining <= 60);
    }

    var finished = false;
    function startTicker() {
      stopTicker();
      if (!exam.endsAt || finished) return;
      updateTimer();

      ticker = window.setInterval(function () {
        updateTimer();
        if (N.session.examExpired()) {
          finished = true;
          stopTicker();
          finish('انتهى الوقت، وسُلّم الاختبار تلقائيًا.');
        }
      }, 1000);
    }

    if (N.session.examExpired()) {
      finished = true;
      finish('انتهى الوقت، وسُلّم الاختبار تلقائيًا.');
      ui.clear(root);
      root.appendChild(
        ui.el('div', { class: 'empty-state' }, [
          ui.el('span', { class: 'empty-state__icon' }, [ui.icon('clock', { size: 26 })]),
          ui.el('p', { class: 'text-sm text-muted', text: 'انتهى وقت الاختبار، جارٍ عرض النتيجة…' })
        ])
      );
      return;
    }

    paintAll();
    startTicker();
  }

  function runScreen(root, ctx) {
    var exam = N.session.exam();
    if (!exam) {
      root.appendChild(
        ui.comingSoon({
          icon: 'exam',
          title: 'لا اختبار جارٍ',
          text: 'ابدأ اختبارًا من مركز الاختبارات، وستظهر شاشة الأسئلة هنا.',
          backHref: '#/exam',
          backLabel: 'مركز الاختبارات'
        })
      );
      return;
    }
    examScreen(root, ctx, exam);
  }

  /* -------------------------------- المسارات -------------------------------- */

  function mixedRender(ctx) {
    return context().then(function (base) {
      if (!base.lessons.length) {
        return ui.comingSoon({
          icon: 'exam',
          title: 'لا دروس مبنية بعد',
          text: 'تُضاف الدروس والقطع مع حزم المحتوى.',
          backHref: '#/exam',
          backLabel: 'مركز الاختبارات'
        });
      }
      var withData = base.lessons.filter(function (lesson) {
        return data.hasPassages(lesson);
      });
      return data
        .loadBundles(
          withData.map(function (lesson) {
            return lesson.id;
          })
        )
        .then(function (bundles) {
          var root = ui.el('div', { class: 'stack exam' });
          mixedScreen(root, Object.assign({}, base, { bundles: bundles }));
          return root;
        });
    });
  }

  function hubRender() {
    return context().then(function (base) {
      var root = ui.el('div', { class: 'stack exam' });
      hubScreen(root, base);
      return root;
    });
  }

  function quickRender() {
    return context().then(function (base) {
      var root = ui.el('div', { class: 'stack exam' });
      quickScreen(root, base);
      return root;
    });
  }

  function levelRender() {
    return context().then(function (base) {
      var root = ui.el('div', { class: 'stack exam' });
      levelScreen(root, base);
      return root;
    });
  }

  function lessonListRender() {
    return context().then(function (base) {
      var root = ui.el('div', { class: 'stack exam' });
      lessonScreen(root, base);
      return root;
    });
  }

  function lessonConfirmRender(ctx) {
    return context().then(function (base) {
      var root = ui.el('div', { class: 'stack exam' });
      lessonConfirmScreen(root, base, ctx);
      return root;
    });
  }

  function sectionListRender() {
    return context().then(function (base) {
      var root = ui.el('div', { class: 'stack exam' });
      sectionListScreen(root, base);
      return root;
    });
  }

  function sectionConfirmRender(ctx) {
    return context().then(function (base) {
      var root = ui.el('div', { class: 'stack exam' });
      sectionConfirmScreen(root, base, ctx);
      return root;
    });
  }

  function render(ctx) {
    var path = ctx.path;

    if (path === '/exam') return hubRender();
    if (path === '/exam/run') {
      var root = ui.el('div', { class: 'stack exam' });
      runScreen(root, ctx);
      return root;
    }
    if (path === '/exam/mixed') return mixedRender(ctx);
    if (path === '/exam/quick') return quickRender(ctx);
    if (path === '/exam/level') return levelRender(ctx);
    if (path === '/exam/lesson') return lessonListRender(ctx);
    if (path === '/exam/section') return sectionListRender(ctx);
    if (ctx.params.lesson && path.indexOf('/exam/lesson/') === 0) {
      return lessonConfirmRender(ctx);
    }
    if (ctx.params.id && path.indexOf('/exam/section/') === 0) {
      return sectionConfirmRender(ctx);
    }
    if (ctx.params.lesson && ctx.params.level) {
      return levelConfirmRender(ctx);
    }

    return hubRender();
  }

  function levelConfirmRender(ctx) {
    var lessonId = Number(ctx.params.lesson);
    var level = Number(ctx.params.level);

    return context().then(function (base) {
      var root = ui.el('div', { class: 'stack exam' });
      var lesson = data.findLesson(base.lessons, lessonId);
      if (!lesson || !data.hasPassages(lesson) || level < 1 || level > N.progress.MAX_LEVEL) {
        root.appendChild(
          ui.comingSoon({
            icon: 'alert',
            title: 'اختبار غير متاح',
            text: 'الدرس أو المستوى غير موجود، أو لا توجد أسئلة مبنية له بعد.',
            backHref: '#/exam/level',
            backLabel: 'اختبارات المستويات'
          })
        );
        return root;
      }

      var avail = engine.availability('level', {
        state: base.state,
        lessons: base.lessons,
        lessonId: lessonId,
        level: level
      });
      var spec = specFor('level', {
        exams: base.exams,
        lessons: [lessonId],
        level: level,
        title: lesson.title || 'الدرس ' + U.toArabicDigits(lessonId)
      });
      var stats = N.progress.levelStats(base.state, lessonId, level);
      var credit = N.progress.canEarnCredit(base.state, lessonId, level);

      root.appendChild(
        ui.pageHead({
          eyebrow: 'اختبار المستوى',
          title: 'المستوى ' + U.toArabicDigits(level) + ' — ' + (lesson.title || ''),
          subtitle: 'عشرة أسئلة من هذا المستوى، والنجاح ٧٠٪ يفتح المستوى التالي.'
        })
      );

      root.appendChild(
        ui.card(
          {
            title: 'ملخص الاختبار',
            subtitle: 'بديل معتمد عن التدريب لفتح المستوى، والنتيجة تُسجَّل مع الأخطاء.',
            icon: 'target'
          },
          [
            specChips(spec),
            ui.el('div', { class: 'exam-progress-row' }, [
              ui.el('span', { text: 'أفضل نتيجة في المستوى' }),
              ui.el('strong', { text: U.toArabicDigits(stats.best) + '٪' })
            ]),
            availabilityBanner(avail),
            avail.available && !credit
              ? ui.el('div', { class: 'banner banner--accent' }, [
                  ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
                  ui.el('div', {}, [
                    ui.el('strong', { class: 'banner__title', text: 'محاولة غير محتسبة' }),
                    ui.el('span', {
                      class: 'text-sm',
                      text:
                        'دخلت هذا المستوى من «فتح كل المستويات»، فلن تُحتسب نتيجته نجاحًا ولا تفتح المستوى التالي.'
                    })
                  ])
                ])
              : null,
            startButton(
              'ابدأ الاختبار',
              function () {
                startSpec(spec, [lessonId]);
              },
              { disabled: !avail.available, icon: 'target' }
            ),
            ui.el('a', {
              class: 'btn btn--ghost btn--block',
              href: '#/lesson/' + lessonId + '/levels',
              text: 'كل مستويات الدرس'
            })
          ]
        )
      );

      return root;
    });
  }

  N.screens = N.screens || {};
  N.screens.exam = { render: render };
})(window.Nahw = window.Nahw || {});
