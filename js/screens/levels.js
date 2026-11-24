/* ==========================================================================
   screens/levels.js — مستويات التدريب السبعة لدرس
   الحزمة ١: هيكل الشاشة والتحقق من رقم الدرس.
   الحزمة ٣: سبع بطاقات، بوابات فتح صريحة، وشرح السلّم.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var progress = N.progress;

  function countQuestions(passages) {
    return (passages || []).reduce(function (sum, passage) {
      return sum + (Array.isArray(passage.questions) ? passage.questions.length : 0);
    }, 0);
  }

  /** سطر شرط واحد مع أفضل نتيجة سابقة */
  function requirementRow(req) {
    return ui.el('li', { class: 'gate-item' + (req.met ? ' gate-item--met' : '') }, [
      ui.icon(req.met ? 'check' : 'lock', { size: 14 }),
      ui.el('span', {
        class: 'gate-item__text',
        text: 'المستوى ' + U.toArabicDigits(req.level) + ' بنسبة ' + U.toArabicDigits(req.percent) + '٪'
      }),
      ui.el('span', {
        class: 'gate-item__best',
        text: req.best ? 'أفضل: ' + U.toArabicDigits(req.best) + '٪' : 'لم يُجرَّب'
      })
    ]);
  }

  function gateList(stats) {
    var list = ui.el('ul', { class: 'gate-list' });
    (stats.requirements || []).forEach(function (req) {
      list.appendChild(requirementRow(req));
    });
    return list;
  }

  function stateChip(stats, hasContent) {
    if (stats.passed && stats.credit) {
      return ui.el('span', { class: 'chip chip--success' }, [
        ui.icon('star', { size: 14 }),
        'مكتمل'
      ]);
    }
    if (!stats.unlocked) {
      return ui.el('span', { class: 'chip chip--muted' }, [
        ui.icon('lock', { size: 14 }),
        'مقفل'
      ]);
    }
    if (!hasContent) {
      return ui.el('span', { class: 'chip chip--warning', text: 'بانتظار القطع' });
    }
    if (stats.forced) {
      return ui.el('span', { class: 'chip chip--warning', text: 'تدريب حر' });
    }
    return ui.el('span', { class: 'chip chip--primary', text: 'مفتوح' });
  }

  /** ملاحظة أسفل كل بطاقة: الشرط أو سبب الفتح أو انتظار المحتوى */
  function cardNote(lessonId, level, stats, hasContent) {
    var mastery = progress.masteryRule();
    var isLast = level >= progress.MAX_LEVEL;
    var passed = stats.passed && stats.credit;

    if (passed) {
      return ui.el('p', {
        class: 'level-card__note',
        text: isLast
          ? 'أفضل نتيجة ' +
            U.toArabicDigits(stats.best) +
            '٪ — النجاح في المستوى ٧ بـ' +
            U.toArabicDigits(mastery.level7) +
            '٪ يحقق إتقان الدرس.'
          : level === 1
            ? 'المستوى التأسيسي مفتوح دائمًا: أفضل نتيجة ' + U.toArabicDigits(stats.best) + '٪.'
            : 'نجحت في هذا المستوى بأفضل نتيجة ' +
              U.toArabicDigits(stats.best) +
              '٪ (شرط الفتح ' +
              U.toArabicDigits(stats.gate) +
              '٪).'
      });
    }

    if (!stats.unlocked) {
      return ui.el('p', {
        class: 'level-card__note level-card__note--gate',
        text: progress.gateMessage(N.store.get(), lessonId, level)
      });
    }

    if (stats.forced) {
      return ui.el('p', {
        class: 'level-card__note',
        text: 'مفتوح مؤقتًا من الإعدادات: بلا نجاح ولا نجمة ولا إتقان.'
      });
    }

    if (!hasContent) {
      return ui.el('p', {
        class: 'level-card__note',
        text: 'الشروط مكتملة، وتُضاف قطع هذا المستوى مع حزمة المحتوى.'
      });
    }

    if (isLast) {
      return ui.el('p', {
        class: 'level-card__note',
        text:
          'آخر مستوى: النجاح بـ' +
          U.toArabicDigits(mastery.level7) +
          '٪ يحقق إتقان الدرس.'
      });
    }

    var next = level + 1;
    return ui.el('p', {
      class: 'level-card__note',
      text:
        'النجاح بنسبة ' +
        U.toArabicDigits(progress.gatePercent(next)) +
        '٪ يفتح المستوى ' +
        U.toArabicDigits(next) +
        (next === progress.MAX_LEVEL
          ? '، مع إتقان المستوى ٥ بنسبة ' + U.toArabicDigits(mastery.level5) + '٪.'
          : '.')
    });
  }

  function levelCard(lessonId, level, stats, passages, sessionSize) {
    var info = N.session.levelInfo(level) || { name: 'المستوى ' + level, symbol: '', tagline: '' };
    var questions = countQuestions(passages);
    var hasContent = passages.length > 0 && questions > 0;
    // المستويات ٥ و٦ و٧: تعرض البطاقة حجم الجلسة الفعلية لا مجموع بنك المستوى
    var shownPassages = passages.length;
    var shownQuestions = questions;
    if ((level === 5 || level === 6 || level === 7) && hasContent) {
      var perSession = Math.min(Math.max(Number(sessionSize) || 5, 1), 10, passages.length);
      shownPassages = perSession;
      shownQuestions = countQuestions(passages.slice(0, perSession));
    }
    var playable = stats.unlocked && hasContent;

    var card = ui.el('article', {
      class:
        'level-card level-card--' +
        level +
        (playable ? '' : ' level-card--locked') +
        (stats.forced ? ' level-card--forced' : '')
    });

    card.appendChild(
      ui.el('div', { class: 'level-card__head' }, [
        ui.el('span', { class: 'level-badge', dataset: { level: String(level) } }, [
          info.symbol ? ui.el('span', { class: 'level-badge__symbol', text: info.symbol }) : null,
          'المستوى ' + U.toArabicDigits(level)
        ]),
        stateChip(stats, hasContent)
      ])
    );

    card.appendChild(ui.el('h2', { class: 'level-card__name', text: info.name }));
    card.appendChild(ui.el('p', { class: 'level-card__tagline', text: info.tagline }));

    card.appendChild(
      ui.el('div', { class: 'level-card__stats' }, [
        ui.el('span', { class: 'level-card__stat' }, [
          ui.el('span', { class: 'level-card__stat-value', text: U.toArabicDigits(stats.best) + '٪' }),
          ui.el('span', { class: 'level-card__stat-label', text: 'أفضل نتيجة' })
        ]),
        ui.el('span', { class: 'level-card__stat' }, [
          ui.el('span', {
            class: 'level-card__stat-value',
            text: U.toArabicDigits(shownPassages)
          }),
          ui.el('span', { class: 'level-card__stat-label', text: 'قطعة' })
        ]),
        ui.el('span', { class: 'level-card__stat' }, [
          ui.el('span', { class: 'level-card__stat-value', text: U.toArabicDigits(shownQuestions) }),
          ui.el('span', { class: 'level-card__stat-label', text: 'سؤالًا' })
        ])
      ])
    );

    card.appendChild(
      ui.el('div', { class: 'level-card__bar' }, [
        ui.progressBar(stats.best, {
          size: 'sm',
          label: 'أفضل نتيجة في المستوى ' + U.toArabicDigits(level)
        })
      ])
    );

    if (!stats.unlocked && stats.requirements.length) {
      card.appendChild(gateList(stats));
    }

    card.appendChild(cardNote(lessonId, level, stats, hasContent));

    var actions = ui.el('div', { class: 'level-card__actions' });
    if (playable) {
      actions.appendChild(
        ui.el(
          'a',
          {
            class: 'btn ' + (stats.passed && stats.credit ? 'btn--soft' : 'btn--primary') + ' btn--block',
            href: '#/practice/' + lessonId + '/' + level
          },
          [
            ui.icon(stats.passed && stats.credit ? 'refresh' : 'play', { size: 18 }),
            stats.passed && stats.credit ? 'أعد المستوى' : 'ابدأ المستوى'
          ]
        )
      );
      actions.appendChild(
        ui.el('a', {
          class: 'btn btn--ghost btn--sm btn--block',
          href: '#/exam/level/' + lessonId + '/' + level,
          text: 'اختبار المستوى'
        })
      );
    } else {
      actions.appendChild(
        ui.el(
          'button',
          {
            type: 'button',
            class: 'btn btn--ghost btn--block',
            disabled: true
          },
          [ui.icon(stats.unlocked ? 'book' : 'lock', { size: 18 }), stats.unlocked ? 'بانتظار القطع' : 'مقفل']
        )
      );
    }
    card.appendChild(actions);

    return card;
  }

  /** شرح السلّم: كيف يُفتح كل مستوى، وكيف يُتقن الدرس */
  function ladderExplainer() {
    var body = ui.el('div', { class: 'ladder-guide' });

    var list = ui.el('ol', { class: 'ladder-guide__list' });
    progress.ladder().forEach(function (meta) {
      var level = Number(meta.level);
      var gate = progress.gatePercent(level);
      var rule =
        level === 1
          ? 'مفتوح دائمًا.'
          : level === progress.MAX_LEVEL
            ? 'النجاح في المستوى ' +
              U.toArabicDigits(level - 1) +
              ' بنسبة ' +
              U.toArabicDigits(gate) +
              '٪ وإتقان المستوى ٥ بنسبة ' +
              U.toArabicDigits(progress.masteryRule().level5) +
              '٪.'
            : 'النجاح في المستوى ' +
              U.toArabicDigits(level - 1) +
              ' بنسبة ' +
              U.toArabicDigits(gate) +
              '٪.';

      list.appendChild(
        ui.el('li', { class: 'ladder-guide__item' }, [
          ui.el('span', { class: 'level-badge', dataset: { level: String(level) } }, [
            meta.symbol ? ui.el('span', { class: 'level-badge__symbol', text: meta.symbol }) : null,
            'المستوى ' + U.toArabicDigits(level)
          ]),
          ui.el('span', { class: 'ladder-guide__name', text: meta.name || '' }),
          ui.el('span', { class: 'ladder-guide__rule', text: rule })
        ])
      );
    });

    var mastery = progress.masteryRule();
    body.appendChild(list);
    body.appendChild(
      ui.el('p', { class: 'ladder-guide__mastery' }, [
        ui.icon('trophy', { size: 16 }),
        ui.el('span', {
          text:
            'إتقان الدرس: النجاح في المستوى ٧ بنسبة ' +
            U.toArabicDigits(mastery.level7) +
            '٪، أو النجاح في المستوى ٥ بنسبة ' +
            U.toArabicDigits(mastery.level5) +
            '٪ والمستوى ٦ بنسبة ' +
            U.toArabicDigits(mastery.level6) +
            '٪.'
        })
      ])
    );

    return ui.el('details', { class: 'accordion ladder-guide__wrap' }, [
      ui.el('summary', { class: 'accordion__summary' }, [
        ui.el('h2', { class: 'section-block__title', text: 'كيف تُفتح المستويات؟' }),
        ui.el('span', { class: 'accordion__count', text: 'سلّم ٧ مستويات' })
      ]),
      ui.el('div', { class: 'accordion__body' }, [body])
    ]);
  }

  function build(lesson, lessonId, bundle, state) {
    var stats = progress.lessonStats(state, lessonId);
    var counts = data.bundleCounts(bundle);
    var title = lesson.title || 'الدرس ' + U.toArabicDigits(lessonId);
    var section = data.sectionFor(lessonId);

    var root = ui.el('div', { class: 'stack' });

    var crown = !!(N.store.get().lessons[String(lessonId)] || {}).crown;
    var meta = ui.el('div', { class: 'lesson-title-block__meta' }, [
      ui.el('span', { class: 'chip chip--primary', text: 'الدرس ' + U.toArabicDigits(lessonId) }),
      section ? ui.el('span', { class: 'chip', text: section.name }) : null,
      ui.statusChip(stats.status),
      ui.el('span', {
        class: 'chip',
        text:
          U.toArabicDigits(stats.passedCount) +
          ' من ' +
          U.toArabicDigits(progress.LEVELS.length) +
          ' مستويات مكتملة'
      }),
      crown
        ? ui.el('span', { class: 'chip chip--success' }, [
            ui.icon('trophy', { size: 14 }),
            'تاج الدرس'
          ])
        : null
    ]);

    root.appendChild(
      ui.el('section', { class: 'lesson-title-block' }, [
        meta,
        ui.el('h1', { class: 'page-head__title', text: title }),
        ui.el('p', {
          class: 'page-head__sub',
          text:
            'سبعة مستويات متدرجة: من جملة واحدة إلى تحدي يجمع ثلاث دروس. ' +
            'ستحصل على ' +
            U.toArabicDigits(state.settings.sessionSize) +
            ' قطع في الجلسة، وسؤال واحد في كل مرة مع تفسير فوري.'
        }),
        ui.el('div', { class: 'level-legend' }, [
          ui.el('span', { class: 'level-legend__item', text: '● لون ورمز ونص لكل مستوى' }),
          ui.el('span', { class: 'level-legend__item', text: 'الشرط مكتوب على البطاقة المقفلة' }),
          ui.el('span', { class: 'level-legend__item', text: '★ نجمة المستوى بعد النجاح' })
        ])
      ])
    );

    if (state.settings.unlockAll) {
      root.appendChild(
        ui.el('div', { class: 'banner banner--accent' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'فتح كل المستويات مفعّل' }),
            ui.el('span', {
              class: 'text-sm',
              text:
                'المستويات السبعة متاحة للدخول، لكن النجاح والنجوم والإتقان لا تُحتسب إلا للمستويات المفتوحة بشروطها.'
            })
          ])
        ])
      );
    }

    if (!counts.passages) {
      root.appendChild(
        ui.el('div', { class: 'banner' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('book', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'بنك القطع لم يُضف بعد' }),
            ui.el('span', {
              class: 'text-sm',
              text: 'المستويات تظهر بحالتها وشروطها، وتُفتح القطع عند إضافة محتوى هذا الدرس وبنائه.'
            })
          ])
        ])
      );
    }

    var grid = ui.el('div', { class: 'levels-grid' });
    progress.LEVELS.forEach(function (level) {
      grid.appendChild(
        levelCard(
          lessonId,
          level,
          progress.levelStats(state, lessonId, level),
          data.passagesForLevel(bundle, level),
          state.settings.sessionSize
        )
      );
    });
    root.appendChild(grid);

    root.appendChild(
      ui.card(
        {
          title: 'اختبارات هذا الدرس',
          subtitle:
            'اختبار المستوى يفتح المستوى التالي، واختبار الدرس الشامل يمنح التاج بعد اجتياز ثلاثة مستويات.',
          icon: 'exam'
        },
        [
          ui.el('div', { class: 'row' }, [
            ui.el('a', {
              class: 'btn btn--soft',
              href: '#/exam/level/' + lessonId + '/1',
              text: 'اختبار مستوى'
            }),
            ui.el('a', {
              class: 'btn btn--soft',
              href: '#/exam/lesson/' + lessonId,
              text: 'اختبار الدرس الشامل'
            }),
            ui.el('a', {
              class: 'btn btn--ghost',
              href: '#/exam',
              text: 'كل أنواع الاختبارات'
            })
          ])
        ]
      )
    );

    root.appendChild(ladderExplainer());

    root.appendChild(
      ui.el('div', { class: 'lesson-cta' }, [
        ui.el('div', { class: 'lesson-cta__text' }, [
          ui.el('h2', { class: 'lesson-cta__title', text: 'تحتاج مراجعة الشرح أولًا؟' }),
          ui.el('p', {
            class: 'lesson-cta__hint',
            text: 'ارجع إلى صفحة الدرس لقراءة القاعدة والأمثلة المعربة قبل التدريب.'
          })
        ]),
        ui.el('div', { class: 'lesson-cta__actions' }, [
          ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/lesson/' + lessonId }, [
            ui.icon('book', { size: 18 }),
            'صفحة الدرس'
          ]),
          ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/' }, [
            ui.icon('arrow', { size: 18 }),
            'كل الدروس'
          ])
        ])
      ])
    );

    return root;
  }

  function render(ctx) {
    var lessonId = Number(ctx.params.id);
    if (!isFinite(lessonId) || lessonId < 1) {
      return ui.comingSoon({
        icon: 'alert',
        title: 'درس غير موجود',
        text: 'لا يمكن عرض مستويات دون درس صحيح.',
        backHref: '#/',
        backLabel: 'كل الدروس'
      });
    }

    return data.loadLessons().then(function (lessons) {
      var lesson = data.findLesson(lessons, lessonId);

      if (!lesson) {
        return ui.comingSoon({
          icon: 'alert',
          title: 'درس غير موجود',
          text: 'لا يوجد درس بهذا الرقم في المنهج.',
          backLabel: 'العودة إلى قائمة الدروس'
        });
      }

      if (!lesson.ready) {
        return ui.comingSoon({
          icon: 'sparkles',
          title: 'هذا الدرس قيد الإعداد',
          text: 'ستُفتح مستويات هذا الدرس بعد إضافة شرحه وأمثلته وقطع تدريبه.',
          backHref: '#/lesson/' + lessonId,
          backLabel: 'صفحة الدرس',
          secondary: { href: '#/', label: 'كل الدروس' }
        });
      }

      var access = progress.lessonAccess(N.store.get(), lessons, lessonId);
      if (access.locked && access.reason === 'sequence') {
        return ui.comingSoon({
          icon: 'lock',
          title: 'هذا الدرس مقفل بالقفل التسلسلي',
          text: access.message,
          backHref: '#/lesson/' + lessonId,
          backLabel: 'صفحة الدرس',
          secondary: access.previous
            ? {
                href: '#/lesson/' + access.previous.id + '/levels',
                label: 'مستويات الدرس ' + U.toArabicDigits(access.previous.id)
              }
            : null
        });
      }

      var loadBundle = data.hasPassages(lesson)
        ? data.loadLessonPassages(lessonId)
        : Promise.resolve(null);

      return loadBundle.then(function (bundle) {
        return build(lesson, lessonId, bundle, N.store.get());
      });
    });
  }

  N.screens = N.screens || {};
  N.screens.levels = { render: render };
})(window.Nahw = window.Nahw || {});
