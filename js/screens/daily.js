/* ==========================================================================
   screens/daily.js — تحدي اليوم
   الحزمة ٥: سبعة أسئلة في خمس دقائق، والنجاح ٥٠٪، مع نقاط وسلسلة يومية.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var engine = N.examEngine;

  function start(lessonIds, exams) {
    var spec = engine.resolveSpec('daily', {
      examData: exams,
      lessons: lessonIds,
      levels: [1, 2, 3, 4, 5, 6, 7],
      count: engine.facts('daily').questions,
      minutes: engine.facts('daily').minutes
    });

    return data.loadBundles(lessonIds).then(function (bundles) {
      var started = N.session.startExam({
        kind: 'daily',
        spec: spec,
        lessons: lessonIds,
        bundles: bundles
      });
      if (!started.ok) {
        ui.toast('تعذّر تجهيز تحدي اليوم، تحقق من بنك الأسئلة.', { type: 'danger' });
        return false;
      }
      N.router.navigate('/exam/run');
      return true;
    });
  }

  function todayResult(daily, streak) {
    var result = daily && daily.lastResult;
    if (!result) return null;

    return ui.el('section', { class: 'card daily-result' }, [
      ui.el('div', { class: 'daily-result__head' }, [
        ui.icon(result.passed ? 'trophy' : 'flame', { size: 22 }),
        ui.el('div', {}, [
          ui.el('h2', { class: 'card__title', text: 'نتيجة تحدي اليوم' }),
          ui.el('p', {
            class: 'card__subtitle',
            text: 'يعود التحدي غدًا بسبعة أسئلة جديدة، وتحفظ نقاطك وسلسلتك.'
          })
        ])
      ]),
      ui.el('div', { class: 'daily-result__score' }, [
        ui.el('span', {
          class: 'daily-result__percent',
          text: U.toArabicDigits(result.percent) + '٪'
        }),
        ui.el('span', {
          class: 'text-sm text-muted',
          text:
            U.toArabicDigits(result.correct) +
            ' من ' +
            U.toArabicDigits(result.total) +
            ' · ' +
            (result.passed ? 'نجاح' : 'دون نسبة النجاح')
        })
      ]),
      ui.el('div', { class: 'daily-stats' }, [
        ui.el('div', { class: 'stat' }, [
          ui.el('span', { class: 'stat__value', text: '+' + U.toArabicDigits(result.points || 0) }),
          ui.el('span', { class: 'stat__label', text: 'نقاط اليوم' })
        ]),
        ui.el('div', { class: 'stat' }, [
          ui.el('span', { class: 'stat__value', text: U.toArabicDigits(daily.points || 0) }),
          ui.el('span', { class: 'stat__label', text: 'إجمالي النقاط' })
        ]),
        ui.el('div', { class: 'stat' }, [
          ui.el('span', {
            class: 'stat__value',
            text: U.toArabicDigits(daily.bestPercent || 0) + '٪'
          }),
          ui.el('span', { class: 'stat__label', text: 'أفضل نتيجة' })
        ]),
        ui.el('div', { class: 'stat' }, [
          ui.el('span', {
            class: 'stat__value',
            text: U.toArabicDigits(streak ? streak.current : 0)
          }),
          ui.el('span', { class: 'stat__label', text: 'سلسلة الأيام' })
        ])
      ]),
      ui.el('a', {
        class: 'btn btn--ghost btn--block',
        href: '#/exam',
        text: 'العودة إلى مركز الاختبارات'
      })
    ]);
  }

  function build(root, ctx) {
    var avail = engine.availability('daily', {
      state: ctx.state,
      lessons: ctx.lessons
    });
    var daily = ctx.state.daily || {};
    var streak = N.progress.effectiveStreak(ctx.state);
    var content = engine.contentLessons(ctx.lessons);

    root.appendChild(
      ui.pageHead({
        eyebrow: 'تحدي اليوم',
        title: 'سبعة أسئلة في خمس دقائق',
        subtitle:
          'تحدٍّ يومي قصير من دروسك المبنية. النجاح ٥٠٪، وكل إجابة صحيحة تمنحك عشر نقاط'
          + ' مع عشرين نقطة إضافية عند النجاح.'
      })
    );

    if (daily.lastDay === U.dayKey()) {
      root.appendChild(todayResult(daily, streak));

      root.appendChild(
        ui.el('div', { class: 'banner' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('flame', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'السلسلة محفوظة' }),
            ui.el('span', {
              class: 'text-sm',
              text:
                'أول نشاط اليوم حُسب في سلسلتك. عد غدًا لتحدي جديد، أو تدرّب الآن من أي درس.'
            })
          ])
        ])
      );
      return;
    }

    if (!content.length) {
      root.appendChild(
        ui.comingSoon({
          icon: 'flame',
          title: 'لا أسئلة مبنية بعد',
          text: 'يُبنى تحدي اليوم من أسئلة الدروس المبنية، وتُضاف مع حزم المحتوى.',
          backHref: '#/exam',
          backLabel: 'مركز الاختبارات'
        })
      );
      return;
    }

    root.appendChild(
      ui.card(
        {
          title: 'تحدي اليوم',
          subtitle: 'أسئلة عشوائية من الدروس المبنية، مع مؤقت خمس دقائق.',
          icon: 'flame'
        },
        [
          ui.el('div', { class: 'exam-type__meta' }, [
            ui.el('span', { class: 'chip', text: '٧ أسئلة' }),
            ui.el('span', { class: 'chip' }, [ui.icon('clock', { size: 14 }), '٥ دقائق']),
            ui.el('span', { class: 'chip chip--primary', text: 'النجاح ٥٠٪' })
          ]),
          ui.el('div', { class: 'daily-stats' }, [
            ui.el('div', { class: 'stat' }, [
              ui.el('span', {
                class: 'stat__value',
                text: U.toArabicDigits(daily.attempts || 0)
              }),
              ui.el('span', { class: 'stat__label', text: 'محاولات سابقة' })
            ]),
            ui.el('div', { class: 'stat' }, [
              ui.el('span', {
                class: 'stat__value',
                text: U.toArabicDigits(daily.bestPercent || 0) + '٪'
              }),
              ui.el('span', { class: 'stat__label', text: 'أفضل نتيجة' })
            ]),
            ui.el('div', { class: 'stat' }, [
              ui.el('span', { class: 'stat__value', text: U.toArabicDigits(daily.points || 0) }),
              ui.el('span', { class: 'stat__label', text: 'إجمالي النقاط' })
            ]),
            ui.el('div', { class: 'stat' }, [
              ui.el('span', { class: 'stat__value', text: U.toArabicDigits(streak.current || 0) }),
              ui.el('span', { class: 'stat__label', text: 'سلسلة الأيام' })
            ])
          ]),
          ui.el('div', { class: 'banner banner--success' }, [
            ui.el('span', { class: 'banner__icon' }, [ui.icon('sparkles', { size: 20 })]),
            ui.el('div', {}, [
              ui.el('strong', { class: 'banner__title', text: 'التحدي متاح اليوم' }),
              ui.el('span', {
                class: 'text-sm',
                text:
                  'ستُعرض سبعة أسئلة من ' +
                  U.arabicPlural(content.length, { few: 'دروس', many: 'درسًا' }) +
                  ' مبنية، بلا تغذية راجعة أثناء الحل.'
              })
            ])
          ]),
          ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--primary btn--block btn--lg',
              onclick: function () {
                start(
                  content.map(function (lesson) {
                    return lesson.id;
                  }),
                  ctx.exams
                );
              }
            },
            [ui.icon('flame', { size: 18 }), 'ابدأ تحدي اليوم']
          )
        ]
      )
    );
  }

  function render() {
    return data.loadLessons().then(function (lessons) {
      return data.loadExams().then(function (exams) {
        var root = ui.el('div', { class: 'stack daily' });
        build(root, {
          state: N.store.get(),
          lessons: lessons.filter(function (lesson) {
            return !!lesson.ready;
          }),
          exams: exams
        });
        return root;
      });
    });
  }

  N.screens = N.screens || {};
  N.screens.daily = { render: render };
})(window.Nahw = window.Nahw || {});
