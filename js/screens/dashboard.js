/* ==========================================================================
   screens/dashboard.js — لوحة التقدم
   النسبة العامة، السلسلة، القطع المحلولة، الدروس المتقنة،
   حالة كل درس ومستوياته، أقوى الدروس وأضعفها، وسجل الاختبارات.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var progress = N.progress;

  function levelLabel(level) {
    return level ? 'المستوى ' + U.toArabicDigits(level) : 'كل المستويات';
  }

  function passageCount(lesson) {
    return lesson && lesson.counts ? Number(lesson.counts.passages) || 0 : 0;
  }

  /* ------------------------------ الترويسة ------------------------------- */

  function hero(state, readyLessons) {
    var overall = progress.overallPercent(readyLessons, state);
    var mastered = progress.masteredCount(readyLessons, state);
    var solvedStats = progress.solvedStats(readyLessons, state);
    var solved = solvedStats.solved;
    var total = solvedStats.available;
    var streak = progress.effectiveStreak(state);
    var answered = Number(state.totals.answered) || 0;
    var correct = Number(state.totals.correct) || 0;
    var accuracy = U.percent(correct, answered);

    var card = ui.el('section', { class: 'card dash-hero', 'aria-labelledby': 'dash-overall' });

    card.appendChild(
      ui.el('div', { class: 'dash-hero__top' }, [
        ui.el('div', { class: 'dash-hero__score' }, [
          ui.el('span', {
            class: 'dash-hero__percent',
            text: U.toArabicDigits(overall) + '٪'
          }),
          ui.el('div', { class: 'dash-hero__score-text' }, [
            ui.el('h2', { class: 'dash-hero__title', id: 'dash-overall', text: 'تقدّمك العام' }),
            ui.el('p', {
              class: 'text-sm text-muted',
              text:
                readyLessons.length
                  ? 'نسبة المستويات الناجحة من مستويات الدروس الجاهزة (' +
                    U.toArabicDigits(readyLessons.length * progress.LEVELS.length) +
                    ' مستوى).'
                  : 'ستُحسب النسبة بعد إضافة الدروس الجاهزة.'
            })
          ])
        ]),
        ui.el('span', { class: 'home-hero__streak dash-hero__streak' }, [
          ui.icon('flame', { size: 17 }),
          'سلسلة ' + U.toArabicDigits(streak.current || 0) + ' يوم'
        ])
      ])
    );

    card.appendChild(ui.progressBar(overall, { size: 'lg', label: 'نسبة التقدم العام' }));

    card.appendChild(
      ui.el('div', { class: 'result-stats' }, [
        stat(
          U.toArabicDigits(solved) + ' / ' + U.toArabicDigits(total),
          'قطعة محلولة',
          total ? U.percent(solved, total) : 0
        ),
        stat(U.toArabicDigits(mastered), 'درس متقن', null, 'من ' + U.toArabicDigits(readyLessons.length)),
        stat(
          U.toArabicDigits(streak.current || 0),
          'سلسلة حالية',
          null,
          streak.broken ? 'انقطعت — ابدأ اليوم من جديد' : 'أفضل: ' + U.toArabicDigits(streak.best || 0)
        ),
        stat(U.toArabicDigits(accuracy) + '٪', 'دقة الإجابات', accuracy, U.toArabicDigits(answered) + ' إجابة')
      ])
    );

    var actions = ui.el('div', { class: 'dash-hero__actions' });
    var mistakes = progress.mistakeCount(state);
    actions.appendChild(
      ui.el(
        'a',
        {
          class: 'btn ' + (mistakes ? 'btn--primary' : 'btn--ghost') + ' btn--lg',
          href: '#/mistakes'
        },
        [
          ui.icon('alert', { size: 18 }),
          mistakes ? 'راجع أخطائي (' + U.toArabicDigits(mistakes) + ')' : 'لا أخطاء محفوظة'
        ]
      )
    );
    actions.appendChild(
      ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/exam' }, [
        ui.icon('exam', { size: 18 }),
        'اختبار مختلط'
      ])
    );
    card.appendChild(actions);

    return card;
  }

  function stat(value, label, barPercent, hint) {
    var node = ui.el('div', { class: 'stat' }, [
      ui.el('span', { class: 'stat__value', text: value }),
      ui.el('span', { class: 'stat__label', text: label })
    ]);
    if (barPercent != null) {
      node.appendChild(ui.progressBar(barPercent, { size: 'sm', label: label }));
    }
    if (hint) node.appendChild(ui.el('span', { class: 'stat__hint', text: hint }));
    return node;
  }

  /* --------------------------- حالة كل درس ---------------------------- */

  function lessonRow(lesson, state) {
    var stats = progress.lessonStats(state, lesson.id);
    var available = passageCount(lesson);
    var solved = progress.solvedPassagesForLesson(state, lesson.id);
    var row = ui.el('div', { class: 'dash-lesson' });

    row.appendChild(
      ui.el('div', { class: 'dash-lesson__top' }, [
        ui.el('a', {
          class: 'dash-lesson__title',
          href: '#/lesson/' + lesson.id + '/levels',
          text: lesson.title || 'الدرس ' + U.toArabicDigits(lesson.id)
        }),
        ui.statusChip(stats.status),
        ui.el('span', {
          class: 'dash-lesson__score',
          text: U.toArabicDigits(stats.best) + '٪'
        })
      ])
    );

    row.appendChild(ui.levelMeter(stats.levels));

    row.appendChild(
      ui.el('div', { class: 'dash-lesson__meta' }, [
        ui.el('span', {
          text:
            'الدرس ' + U.toArabicDigits(lesson.id) + ' · ' +
            U.toArabicDigits(stats.passedCount) +
              ' من ' +
              U.toArabicDigits(progress.LEVELS.length) +
              ' مستويات مكتملة'
        }),
        ui.el('span', {
          text: available
            ? 'حليت ' + U.toArabicDigits(solved) + ' من ' + U.toArabicDigits(available) + ' قطعة'
            : 'بانتظار القطع'
        })
      ])
    );

    return row;
  }

  function lessonsCard(state, readyLessons) {
    var card = ui.card(
      {
        title: 'الدروس ومستوياتها',
        subtitle: 'كل درس بمقاطع ملوّنة بحسب المستويات الناجحة (سبعة مستويات).',
        icon: 'book'
      },
      []
    );

    if (!readyLessons.length) {
      card.appendChild(
        ui.el('div', { class: 'empty-state' }, [
          ui.el('span', { class: 'empty-state__icon' }, [ui.icon('book', { size: 26 })]),
          ui.el('h3', { class: 'empty-state__title', text: 'لا دروس جاهزة بعد' }),
          ui.el('p', { class: 'empty-state__text', text: 'تُضاف الدروس مع اكتمال محتواها.' })
        ])
      );
      return card;
    }

    var list = ui.el('div', { class: 'dash-lessons' });
    readyLessons.forEach(function (lesson) {
      list.appendChild(lessonRow(lesson, state));
    });
    card.appendChild(list);
    return card;
  }

  /* --------------------------- أقوى وأضعف ---------------------------- */

  function rankCard(title, entries, iconName, hint) {
    var card = ui.card({ title: title, icon: iconName, subtitle: hint }, []);
    if (!entries.length) {
      card.appendChild(
        ui.el('p', { class: 'text-sm text-muted', text: 'ابدأ مستوى واحدًا على الأقل لتظهر هذه القائمة.' })
      );
      return card;
    }

    var list = ui.el('div', { class: 'rank-list' });
    entries.forEach(function (entry) {
      list.appendChild(
        ui.el('a', { class: 'rank-item', href: '#/lesson/' + entry.lessonId + '/levels' }, [
          ui.el('span', { class: 'rank-item__title', text: entry.title }),
          ui.el('span', { class: 'rank-item__meta' }, [
            ui.el('strong', { text: U.toArabicDigits(entry.average) + '٪' }),
            ui.el('span', {
              text: U.toArabicDigits(entry.attempts) + ' مستوى'
            })
          ])
        ])
      );
    });
    card.appendChild(list);
    return card;
  }

  function ranking(state, readyLessons) {
    var ranking = progress.lessonRanking(readyLessons, state);
    var wrap = ui.el('div', { class: 'dash-ranks' }, [
      rankCard('أقوى الدروس', ranking.strongest, 'trophy', 'متوسط أفضل نتائجك في المستويات التي جرّبتها.'),
      rankCard('تحتاج تثبيتًا', ranking.weakest, 'target', 'ابدأ منها في جلستك القادمة.')
    ]);
    return wrap;
  }

  /* ---------------------------- سجل الاختبارات ---------------------------- */

  function examHistory(state) {
    var history = Array.isArray(state.examHistory) ? state.examHistory.slice(0, 5) : [];
    var card = ui.card(
      {
        title: 'آخر الاختبارات',
        subtitle: 'نتائج الاختبارات المسجلة بأنواعها الثمانية.',
        icon: 'exam',
        action: ui.el('a', { class: 'btn btn--sm btn--soft', href: '#/exam' }, ['اختبار جديد'])
      },
      []
    );

    if (!history.length) {
      card.appendChild(
        ui.el('div', { class: 'empty-state' }, [
          ui.el('span', { class: 'empty-state__icon' }, [ui.icon('exam', { size: 26 })]),
          ui.el('h3', { class: 'empty-state__title', text: 'لا اختبارات بعد' }),
          ui.el('p', {
            class: 'empty-state__text',
            text: 'اجمع أسئلة من عدة دروس ومستويات في اختبار واحد، وستُسجَّل نتيجته هنا.'
          })
        ])
      );
      return card;
    }

    var list = ui.el('div', { class: 'history-list' });
    history.forEach(function (entry) {
      var lessons = Array.isArray(entry.lessons) ? entry.lessons : [];
      var percent = Number(entry.percent);
      list.appendChild(
        ui.el('div', { class: 'history-row' }, [
          ui.el('div', { class: 'history-row__main' }, [
            ui.el('span', {
              class: 'history-row__title',
              text:
                (entry.title ||
                  (N.examEngine ? N.examEngine.info(entry.kind || 'mixed').label : 'اختبار')) +
                ' · ' +
                U.toArabicDigits(entry.correct) +
                ' من ' +
                U.toArabicDigits(entry.total)
            }),
            ui.el('span', {
              class: 'history-row__meta',
              text:
                U.formatDate(entry.at) +
                ' · ' +
                U.lessonCountLabel(lessons.length) +
                ' · ' +
                levelLabel(entry.level)
            })
          ]),
          ui.el('span', {
            class:
              'chip ' +
              (entry.passed == null
                ? 'chip--primary'
                : entry.passed
                  ? 'chip--success'
                  : 'chip--warning'),
            text: U.toArabicDigits(percent) + '٪'
          }),
          entry.durationSec != null
            ? ui.el('span', { class: 'history-row__time', text: U.formatTime(entry.durationSec) })
            : null
        ])
      );
    });
    card.appendChild(list);
    return card;
  }

  /* -------------------------------- البناء -------------------------------- */

  function build(state, lessons) {
    var readyLessons = lessons.filter(function (lesson) {
      return !!lesson.ready;
    });

    var root = ui.el('div', { class: 'stack dashboard' });
    root.appendChild(
      ui.pageHead({
        eyebrow: 'إحصاءاتك',
        title: 'لوحة التقدم',
        subtitle: 'نسبة الإنجاز، والسلسلة اليومية، وحالة كل درس ومستوياته، وسجل الاختبارات.'
      })
    );
    root.appendChild(hero(state, readyLessons));
    root.appendChild(ranking(state, readyLessons));
    root.appendChild(lessonsCard(state, readyLessons));
    root.appendChild(examHistory(state));

    root.appendChild(
      ui.el('div', { class: 'row row-between' }, [
        ui.el('a', { class: 'btn btn--ghost', href: '#/' }, [
          ui.icon('home', { size: 18 }),
          'العودة إلى الدروس'
        ]),
        ui.el('a', { class: 'btn btn--ghost', href: '#/settings' }, [
          ui.icon('gear', { size: 18 }),
          'الإعدادات'
        ])
      ])
    );

    return root;
  }

  function render() {
    var state = N.store.get();
    return data.loadLessons().then(function (lessons) {
      return build(state, lessons);
    });
  }

  N.screens = N.screens || {};
  N.screens.dashboard = { render: render };
})(window.Nahw = window.Nahw || {});
