/* ==========================================================================
   screens/mistakes.js — مراجعة الأخطاء
   يعرض الأسئلة المحفوظة مع الإجابة الصحيحة والتفسير، ويبدأ جلسة مراجعة
   تزيل كل خطأ يُجاب عنه إجابة صحيحة.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var view = N.questionView;

  function answerText(question) {
    if (!question) return '';
    if (question.type === 'tap') return String(question.answer || '');
    var options = Array.isArray(question.options) ? question.options : [];
    var index = Number(question.answer);
    return options[index] != null ? String(options[index]) : '';
  }

  function lessonTitle(lesson, lessonId) {
    if (lesson && lesson.title) return lesson.title;
    return 'الدرس ' + U.toArabicDigits(lessonId);
  }

  /** يربط كل خطأ محفوظ بقطعته وسؤاله في المحتوى الحالي */
  function resolve(mistakes, lessons, bundles) {
    return mistakes.map(function (mistake) {
      var lesson = data.findLesson(lessons, mistake.lesson);
      var bundle = bundles[mistake.lesson] || bundles[String(mistake.lesson)];
      var found = N.session.findPassage(bundle, mistake.passageId);
      var question = found ? N.session.findQuestion(found.passage, mistake.questionId) : null;
      var level = Number(mistake.level) || (found && found.level) || 0;

      return {
        mistake: mistake,
        lesson: lesson,
        passage: found ? found.passage : null,
        question: question,
        level: level,
        ready: !!(found && question)
      };
    });
  }

  function mistakeCard(entry, index) {
    var level = entry.level;
    var question = entry.question;
    var chips = ui.el('div', { class: 'row' }, [
      ui.el('span', {
        class: 'chip chip--primary',
        text: 'الدرس ' + U.toArabicDigits(entry.mistake.lesson)
      }),
      level
        ? ui.el('span', {
            class: 'level-badge',
            dataset: { level: String(level) },
            text: 'المستوى ' + U.toArabicDigits(level)
          })
        : null,
      question && question.type
        ? ui.el('span', { class: 'chip chip--muted', text: view.label(question.type) })
        : null
    ]);

    var meta = [];
    if (question && question.type === 'parse' && question.word) {
      meta.push(
        ui.el('p', { class: 'question-target question-target--parse' }, [
          ui.el('span', { class: 'question-target__label', text: 'الكلمة المطلوبة' }),
          ui.el('span', { class: 'question-target__word', dir: 'rtl', lang: 'ar', text: question.word })
        ])
      );
    } else if (question && question.type === 'correct' && question.wrong) {
      meta.push(
        ui.el('p', { class: 'question-target question-target--wrong' }, [
          ui.el('span', { class: 'question-target__label', text: 'موضع الخطأ' }),
          ui.el('span', { class: 'question-target__word', dir: 'rtl', lang: 'ar', text: question.wrong })
        ])
      );
    }

    var body = [
      chips,
      entry.passage && entry.passage.text
        ? ui.el('p', {
            class: 'review-card__passage',
            dir: 'rtl',
            lang: 'ar',
            text: entry.passage.text
          })
        : null,
      meta.length ? ui.el('div', { class: 'review-card__meta' }, meta) : null,
      ui.el('p', { class: 'review-card__prompt', text: entry.question.prompt }),
      ui.el('div', { class: 'review-answers' }, [
        ui.el('p', { class: 'review-answer review-answer--right' }, [
          ui.el('span', { class: 'review-answer__label', text: 'الإجابة الصحيحة:' }),
          ui.el('span', {
            class: 'review-answer__text',
            text: answerText(entry.question)
          })
        ])
      ]),
      ui.el('p', { class: 'review-card__explain', text: entry.question.explain })
    ];

    return ui.card(
      {
        title: lessonTitle(entry.lesson, entry.mistake.lesson),
        subtitle: 'السؤال ' + U.toArabicDigits(index + 1) + ' في قائمة المراجعة',
        className: 'review-card mistakes-card',
        icon: 'alert'
      },
      body
    );
  }

  function build(state, mistakes, lessons, bundles) {
    var entries = resolve(mistakes, lessons, bundles);
    var readyEntries = entries.filter(function (entry) {
      return entry.ready;
    });
    var missing = entries.length - readyEntries.length;
    var count = readyEntries.length;

    var root = ui.el('div', { class: 'stack' });

    root.appendChild(
      ui.pageHead({
        eyebrow: 'مراجعة',
        title: 'أخطائي',
        subtitle: 'كل سؤال تخطئ فيه يُحفظ هنا، ويُزال عند الإجابة الصحيحة في المراجعة.'
      })
    );

    var summary = ui.el('section', { class: 'card' });
    summary.appendChild(
      ui.el('div', { class: 'row row-between' }, [
        ui.el('div', { class: 'row' }, [
          ui.el('span', { class: 'chip ' + (count ? 'chip--warning' : 'chip--muted') }, [
            ui.el('span', { class: 'chip__dot' }),
            count
              ? U.arabicPlural(count, {
                  one: 'سؤال واحد',
                  two: 'سؤالان',
                  few: 'أسئلة',
                  many: 'سؤالًا'
                }) + ' للمراجعة'
              : 'لا أخطاء محفوظة'
          ]),
          ui.el('span', { class: 'chip chip--muted', text: 'تُزال بالمراجعة الصحيحة' })
        ]),
        ui.el('div', { class: 'row' }, [
          count
            ? ui.el('a', { class: 'btn btn--primary', href: '#/review' }, [
                ui.icon('play', { size: 18 }),
                'ابدأ المراجعة'
              ])
            : null,
          ui.el('a', { class: 'btn btn--ghost', href: '#/weakness' }, [
            ui.icon('target', { size: 18 }),
            'نقاط الضعف'
          ]),
          ui.el('a', { class: 'btn btn--ghost', href: '#/dashboard' }, [
            ui.icon('chart', { size: 18 }),
            'لوحة التقدم'
          ])
        ])
      ])
    );

    if (count) {
      summary.appendChild(
        ui.el('p', {
          class: 'text-sm text-muted',
          text:
            'تُعرض ' +
            U.toArabicDigits(Math.min(count, Number(state.settings.sessionSize) || 5)) +
            ' أسئلة في كل جلسة مراجعة، سؤال واحد في كل مرة مع التفسير.'
        })
      );
    }

    if (!readyEntries.length) {
      summary.appendChild(
        ui.el('div', { class: 'empty-state' }, [
          ui.el('span', { class: 'empty-state__icon' }, [
            ui.icon(mistakes.length ? 'alert' : 'check', { size: 28 })
          ]),
          ui.el('h2', {
            class: 'empty-state__title',
            text: mistakes.length ? 'الأسئلة المحفوظة غير متاحة الآن' : 'لا أخطاء محفوظة بعد'
          }),
          ui.el('p', {
            class: 'empty-state__text',
            text: mistakes.length
              ? 'سُجّلت أخطاء من محتوى لم يصل إلى هذا الجهاز بعد، وستُفتح عند إضافة قطع دروسها.'
              : 'بعد حل التدريبات والاختبارات تُجمع هنا الأسئلة التي تحتاج مراجعة.'
          }),
          ui.el('a', { class: 'btn btn--primary', href: '#/' }, [
            ui.icon('book', { size: 18 }),
            'ابدأ من الدروس'
          ])
        ])
      );
    }

    root.appendChild(summary);

    if (missing) {
      root.appendChild(
        ui.el('div', { class: 'banner banner--accent' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('alert', { size: 20 })]),
          ui.el('div', { class: 'spacer' }, [
            ui.el('strong', { class: 'banner__title', text: 'أسئلة غير متاحة' }),
            ui.el('span', {
              class: 'text-sm',
              text:
                U.toArabicDigits(missing) +
                ' سؤالًا محفوظًا لم يُعثر على نصه في المحتوى الحالي (دروس لم تُضف قطعها بعد).'
            })
          ]),
          ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--sm btn--ghost',
              onclick: function () {
                var keys = {};
                entries.forEach(function (entry) {
                  if (entry.ready) {
                    keys[String(entry.mistake.passageId) + '#' + String(entry.mistake.questionId)] = true;
                  }
                });
                N.store.update(function (saved) {
                  saved.mistakes = (saved.mistakes || []).filter(function (item) {
                    return keys[String(item.passageId) + '#' + String(item.questionId)];
                  });
                });
                ui.toast('أُزيلت الأسئلة غير المتاحة من القائمة.');
                N.router.navigate('/mistakes');
              }
            },
            ['أزل غير المتاحة']
          )
        ])
      );
    }

    if (readyEntries.length) {
      readyEntries.forEach(function (entry, index) {
        root.appendChild(mistakeCard(entry, index));
      });

      root.appendChild(
        ui.el('div', { class: 'row row-between' }, [
          ui.el('a', { class: 'btn btn--ghost', href: '#/' }, [
            ui.icon('home', { size: 18 }),
            'العودة إلى الدروس'
          ]),
          ui.el('a', { class: 'btn btn--primary', href: '#/review' }, [
            ui.icon('play', { size: 18 }),
            'ابدأ المراجعة'
          ])
        ])
      );
    }

    return root;
  }

  function render() {
    var state = N.store.get();
    var mistakes = state.mistakes || [];

    return data.loadLessons().then(function (lessons) {
      if (!mistakes.length) return build(state, mistakes, lessons, {});

      var ids = [];
      mistakes.forEach(function (mistake) {
        var id = Number(mistake.lesson);
        if (id > 0 && ids.indexOf(id) === -1 && data.hasPassages(data.findLesson(lessons, id))) {
          ids.push(id);
        }
      });

      return data.loadBundles(ids).then(function (bundles) {
        return build(state, mistakes, lessons, bundles);
      });
    });
  }

  N.screens = N.screens || {};
  N.screens.mistakes = { render: render };
})(window.Nahw = window.Nahw || {});
