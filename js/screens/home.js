/* ==========================================================================
   screens/home.js — الصفحة الرئيسية
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var progress = N.progress;

  function lessonCard(lesson, state, lessons) {
    var isReady = !!lesson.ready;
    var stats = progress.lessonStats(state, lesson.id);
    var status = isReady ? stats.status : 'unavailable';
    var title = lesson.title || 'الدرس ' + U.toArabicDigits(lesson.id);
    var access = isReady
      ? progress.lessonAccess(state, lessons, lesson.id)
      : { locked: true, reason: 'unavailable' };

    var content = [
      ui.el('div', { class: 'lesson-card__top' }, [
        ui.el('span', { class: 'lesson-card__num', text: U.toArabicDigits(lesson.id) }),
        ui.el('span', { class: 'lesson-card__title', text: title }),
        isReady ? ui.statusChip(status) : null
      ]),
      isReady
        ? ui.levelMeter(stats.levels)
        : ui.el('div', { class: 'lesson-card__meta' }, [ui.icon('lock', { size: 15 }), 'قيد الإعداد'])
    ];

    if (isReady) {
      content.push(
        ui.el('div', { class: 'lesson-card__meta' }, [
          ui.icon('star', { size: 15 }),
          elText(
            'أفضل نتيجة: ' +
              U.toArabicDigits(stats.best) +
              '٪ · ' +
              U.toArabicDigits(stats.passedCount) +
              ' من ' +
              U.toArabicDigits(progress.LEVELS.length) +
              ' مستويات'
          )
        ])
      );
    }

    if (!isReady) {
      return ui.el(
        'div',
        {
          class: 'lesson-card lesson-card--locked',
          'aria-disabled': 'true'
        },
        content
      );
    }

    if (access.locked && access.reason === 'sequence') {
      var lockedCard = ui.el(
        'div',
        {
          class: 'lesson-card lesson-card--locked',
          'aria-disabled': 'true',
          'aria-label': title + ' — مقفل بالقفل التسلسلي'
        },
        content
      );
      lockedCard.appendChild(
        ui.el('div', { class: 'lesson-card__meta' }, [
          ui.icon('lock', { size: 15 }),
          elText('يُفتح بعد إتقان الدرس ' + U.toArabicDigits(access.previous.id))
        ])
      );
      lockedCard.appendChild(
        ui.el(
          'a',
          {
            class: 'btn btn--sm btn--ghost lesson-card__unlock',
            href: '#/lesson/' + access.previous.id + '/levels'
          },
          [ui.icon('arrow', { size: 15 }), 'إلى الدرس ' + U.toArabicDigits(access.previous.id)]
        )
      );
      return lockedCard;
    }

    return ui.el(
      'a',
      {
        class: 'lesson-card',
        href: '#/lesson/' + lesson.id,
        'aria-label': title + ' — ' + progress.statusLabel(status)
      },
      content
    );
  }

  function elText(value) {
    return ui.el('span', { text: value });
  }

  function sectionAccordion(group, state, openFirst, lessons) {
    var readyCount = group.readyCount;
    var range =
      U.toArabicDigits(group.section.from) +
      ' – ' +
      U.toArabicDigits(group.section.to);

    var summary = ui.el('summary', { class: 'accordion__summary' }, [
      ui.el('h2', { class: 'section-block__title', text: group.section.name }),
      ui.el('span', { class: 'section-block__range', text: 'الدرس ' + range }),
      ui.el('span', {
        class: 'accordion__count',
        text: readyCount
          ? U.toArabicDigits(readyCount) + ' جاهز'
          : U.toArabicDigits(group.lessons.length) + ' درسًا'
      })
    ]);

    var grid = ui.el('div', { class: 'lesson-grid' });
    group.lessons.forEach(function (lesson) {
      grid.appendChild(lessonCard(lesson, state, lessons));
    });

    var details = ui.el(
      'details',
      { class: 'accordion', open: openFirst ? true : null, dataset: { section: group.section.id } },
      [summary, ui.el('div', { class: 'accordion__body' }, [grid])]
    );

    return details;
  }

  function build(state, lessons) {
    var readyLessons = lessons.filter(function (lesson) {
      return lesson.ready;
    });
    var overall = progress.overallPercent(readyLessons, state);
    var streak = progress.effectiveStreak(state);
    var solvedStats = progress.solvedStats(readyLessons, state);
    var groups = data.groupBySection(lessons);

    var last = state.lastActivity;
    var continueLesson = null;
    if (last && last.lessonId) {
      var candidate = data.findLesson(lessons, last.lessonId);
      if (candidate && candidate.ready && !progress.lessonAccess(state, lessons, candidate.id).locked) {
        continueLesson = candidate;
      }
    }
    if (!continueLesson) {
      continueLesson =
        readyLessons.filter(function (lesson) {
          return !progress.lessonAccess(state, lessons, lesson.id).locked;
        })[0] || null;
    }

    var fragment = document.createDocumentFragment();

    /* ----------------------------- الواجهة ----------------------------- */
    var hero = ui.el('section', { class: 'home-hero', 'aria-labelledby': 'home-title' });
    hero.appendChild(
      ui.el('div', { class: 'home-hero__top' }, [
        ui.el('div', {}, [
          ui.el('p', { class: 'home-hero__greeting', text: progress.greeting() }),
          ui.el('h1', { class: 'home-hero__title', id: 'home-title', text: 'أهلًا بك في منصة النحو' }),
          ui.el('p', {
            class: 'home-hero__lead',
            text: 'خطوة صغيرة كل يوم نحو إعرابٍ واثق: شرح واضح، وأمثلة معربة، وتدريبات متدرجة.'
          })
        ]),
        ui.el('span', { class: 'home-hero__streak' }, [
          ui.icon('flame', { size: 17 }),
          'سلسلة ' +
            U.toArabicDigits(streak.current || 0) +
            ' ' +
            ((streak.current || 0) >= 3 && (streak.current || 0) <= 10 ? 'أيام' : 'يوم')
        ])
      ])
    );

    var progressWrap = ui.el('div', { class: 'home-hero__progress' }, [
      ui.el('div', { class: 'home-hero__progress-row' }, [
        ui.el('span', { text: 'تقدّمك العام في الدروس الجاهزة' }),
        ui.el('strong', { text: U.toArabicDigits(overall) + '٪' })
      ]),
      ui.progressBar(overall, { label: 'نسبة التقدم العام', size: 'lg' }),
      ui.el('div', { class: 'home-hero__progress-row' }, [
        ui.el('span', {
          text: readyLessons.length
            ? U.toArabicDigits(progress.masteredCount(readyLessons, state)) +
              ' درسًا متقنًا من ' +
              U.toArabicDigits(readyLessons.length)
            : 'ستُفتح الدروس تِباعًا مع إضافة المحتوى'
        }),
        ui.el('span', {
          text: U.toArabicDigits(solvedStats.solved) + ' قطعة محلولة'
        })
      ])
    ]);
    hero.appendChild(progressWrap);

    var heroActions = ui.el('div', { class: 'home-hero__actions' });
    if (continueLesson) {
      heroActions.appendChild(
        ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/lesson/' + continueLesson.id }, [
          ui.icon('play', { size: 18 }),
          last && last.lessonId === continueLesson.id ? 'تابع من حيث توقفت' : 'ابدأ أول درس'
        ])
      );
    }
    heroActions.appendChild(
      ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/dashboard' }, [
        ui.icon('chart', { size: 18 }),
        'لوحة تقدمي'
      ])
    );
    hero.appendChild(heroActions);
    fragment.appendChild(hero);

    /* -------------------------- إجراءات سريعة -------------------------- */
    var mistakes = progress.mistakeCount(state);
    var dailyDone = state.daily && state.daily.lastDay === U.dayKey();
    var quick = ui.el('section', { class: 'quick-grid', 'aria-label': 'اختصارات' }, [
      quickCard('exam', 'الاختبارات', U.toArabicDigits(N.examEngine.kindCount) + ' أنواع بمؤقتاتها', '#/exam'),
      quickCard('flame', 'تحدي اليوم', dailyDone ? 'أكملت تحدي اليوم' : U.toArabicDigits(N.examEngine.facts('daily').questions) + ' أسئلة في ' + U.toArabicDigits(N.examEngine.facts('daily').minutes) + ' دقائق', '#/daily'),
      quickCard('alert', 'مراجعة الأخطاء', mistakes ? U.toArabicDigits(mistakes) + ' خطأ للمراجعة' : 'لا أخطاء محفوظة', '#/mistakes'),
      quickCard('chart', 'تقدّمي', 'إحصاءاتك وسلسلتك', '#/dashboard')
    ]);
    fragment.appendChild(quick);

    if (state.settings && state.settings.sequenceLock) {
      fragment.appendChild(
        ui.el('div', { class: 'banner' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'القفل التسلسلي مفعّل' }),
            ui.el('span', {
              class: 'text-sm',
              text: 'يُفتح كل درس بعد إتقان الدرس السابق، ويمكنك إيقافه من الإعدادات.'
            })
          ]),
          ui.el('a', { class: 'btn btn--sm btn--ghost', href: '#/settings' }, ['الإعدادات'])
        ])
      );
    }

    /* --------------------------- حالة المحتوى --------------------------- */
    if (!readyLessons.length) {
      fragment.appendChild(
        ui.el('div', { class: 'banner banner--accent' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('book', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'المحتوى قيد التجهيز' }),
            ui.el('span', {
              class: 'text-sm',
              text:
                'أقسام الدروس الـ' + U.toArabicDigits(groups.length) + ' ودروسها الـ' + U.toArabicDigits(lessons.length) + ' معروضة أدناه. تُفتح الدروس مع إضافة شرحها وأمثلتها وقطع التدريب.'
            })
          ])
        ])
      );
    }

    /* --------------------------- الأقسام التسعة --------------------------- */
    var sectionsWrap = ui.el('section', { class: 'section-block', 'aria-label': 'أقسام الدروس' }, [
      ui.el('div', { class: 'section-block__head' }, [
        ui.el('h2', { class: 'section-block__title', text: 'أقسام المنهج' }),
        ui.el('span', {
          class: 'chip chip--muted',
          text: U.toArabicDigits(groups.length) + ' أقسام · ' + U.toArabicDigits(lessons.length) + ' درسًا'
        })
      ])
    ]);

    var lastSection = last && last.lessonId ? data.sectionFor(last.lessonId) : null;
    var opened = false;
    groups.forEach(function (group) {
      var isOpen = false;
      if (!opened && group.readyCount) {
        if (lastSection && lastSection.id === group.section.id) {
          isOpen = true;
          opened = true;
        }
      }
      sectionsWrap.appendChild(sectionAccordion(group, state, isOpen, lessons));
    });

    if (!opened) {
      var first = sectionsWrap.querySelector('details');
      if (first) first.open = true;
    }

    fragment.appendChild(sectionsWrap);

    fragment.appendChild(
      ui.el('p', {
        class: 'text-center text-xs text-muted',
        text: 'التقدم يُحفظ على هذا الجهاز فقط، ويعمل التطبيق دون إنترنت.'
      })
    );

    return fragment;
  }

  function quickCard(iconName, label, hint, href) {
    return ui.el('a', { class: 'quick-card', href: href }, [
      ui.el('span', { class: 'quick-card__icon' }, [ui.icon(iconName, { size: 20 })]),
      ui.el('span', { class: 'quick-card__label', text: label }),
      ui.el('span', { class: 'quick-card__hint', text: hint })
    ]);
  }

  function render() {
    var state = N.store.get();
    return data.loadLessons().then(function (lessons) {
      return ui.el('div', { class: 'stack' }, [build(state, lessons)]);
    });
  }

  N.screens = N.screens || {};
  N.screens.home = { render: render };
})(window.Nahw = window.Nahw || {});
