/* ==========================================================================
   screens/weakness.js — نقاط الضعف
   يجمع نتائج كل الأسئلة التي أُجيب عنها، ويعرض الدروس وأنواع الأسئلة
   من الأضعف إلى الأقوى مع عدد الأخطاء ونسبة الصحة.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var view = N.questionView;

  function tone(percent) {
    if (percent >= 80) return 'chip--success';
    if (percent >= 60) return 'chip--warning';
    return 'chip--danger';
  }

  function row(options) {
    var children = [
      ui.el('div', { class: 'row row-between' }, [
        ui.el('span', { class: 'rank-item__title', text: options.title }),
        ui.el('span', { class: 'chip ' + tone(options.percent), text: U.toArabicDigits(options.percent) + '٪' })
      ]),
      ui.progressBar(options.percent, { size: 'sm', label: options.title }),
      ui.el('span', {
        class: 'text-sm text-muted',
        text:
          'أخطأت ' +
          U.toArabicDigits(options.wrong) +
          ' من ' +
          U.toArabicDigits(options.answered) +
          ' سؤال' +
          (options.enough ? '' : ' (عدد قليل، النتيجة غير نهائية)')
      })
    ];
    var attrs = { class: 'rank-item stack' };
    if (options.href) {
      attrs.href = options.href;
      return ui.el('a', attrs, children);
    }
    return ui.el('div', attrs, children);
  }

  function lessonTitle(lessons, id) {
    var lesson = data.findLesson(lessons, Number(id));
    return lesson && lesson.title ? lesson.title : 'الدرس ' + U.toArabicDigits(id);
  }

  function build(state, lessons) {
    var report = N.progress.weaknessReport(state, 3);
    var root = ui.el('div', { class: 'stack' });

    root.appendChild(
      ui.pageHead({
        eyebrow: 'متابعة',
        title: 'نقاط الضعف',
        subtitle: 'أين تخطئ بالظبط؟ الدروس وأنواع الأسئلة مرتبة من الأضعف إلى الأقوى.'
      })
    );

    if (!report.lessons.length) {
      root.appendChild(
        ui.el('section', { class: 'card' }, [
          ui.el('div', { class: 'empty-state' }, [
            ui.el('span', { class: 'empty-state__icon' }, [ui.icon('target', { size: 28 })]),
            ui.el('h2', { class: 'empty-state__title', text: 'لا توجد بيانات بعد' }),
            ui.el('p', {
              class: 'empty-state__text',
              text: 'حل تدريبات أو اختبارات، وبعدها ستظهر هنا القواعد التي تحتاج مراجعة. الإحصاء يبدأ من هذا التحديث.'
            }),
            ui.el('a', { class: 'btn btn--primary', href: '#/' }, [ui.icon('book', { size: 18 }), 'ابدأ من الدروس'])
          ])
        ])
      );
      return root;
    }

    var openMistakes = (state.mistakes || []).length;
    var weakest = report.lessons.filter(function (entry) {
      return entry.enough && entry.percent < 80;
    })[0];

    if (weakest) {
      root.appendChild(
        ui.el('div', { class: 'banner banner--accent' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('target', { size: 20 })]),
          ui.el('div', { class: 'spacer' }, [
            ui.el('strong', { class: 'banner__title', text: 'ابدأ من هنا' }),
            ui.el('span', {
              class: 'text-sm',
              text:
                lessonTitle(lessons, weakest.key) +
                ': نسبة صحتك ' +
                U.toArabicDigits(weakest.percent) +
                '٪ بعد ' +
                U.toArabicDigits(weakest.answered) +
                ' سؤال.'
            })
          ]),
          ui.el('a', { class: 'btn btn--sm btn--primary', href: '#/lesson/' + weakest.key + '/levels' }, ['تدرّب عليه'])
        ])
      );
    }

    root.appendChild(
      ui.card(
        {
          title: 'الدروس',
          subtitle: 'اضغط على درس لفتح مستوياته.',
          className: 'weakness-card',
          icon: 'target'
        },
        report.lessons.map(function (entry) {
          return row({
            title: lessonTitle(lessons, entry.key),
            percent: entry.percent,
            wrong: entry.wrong,
            answered: entry.answered,
            enough: entry.enough,
            href: '#/lesson/' + entry.key + '/levels'
          });
        })
      )
    );

    if (report.types.length) {
      root.appendChild(
        ui.card(
          { title: 'أنواع الأسئلة', subtitle: 'هل تخطئ في الإعراب أم التصحيح أم الاختيار؟', className: 'weakness-card', icon: 'chart' },
          report.types.map(function (entry) {
            return row({
              title: view.label(entry.key),
              percent: entry.percent,
              wrong: entry.wrong,
              answered: entry.answered,
              enough: entry.enough
            });
          })
        )
      );
    }

    root.appendChild(
      ui.el('div', { class: 'row row-between' }, [
        ui.el('a', { class: 'btn btn--ghost', href: '#/dashboard' }, [ui.icon('chart', { size: 18 }), 'لوحة التقدم']),
        openMistakes
          ? ui.el('a', { class: 'btn btn--primary', href: '#/review' }, [
              ui.icon('play', { size: 18 }),
              'راجع أخطائك (' + U.toArabicDigits(openMistakes) + ')'
            ])
          : ui.el('a', { class: 'btn btn--ghost', href: '#/mistakes' }, [ui.icon('alert', { size: 18 }), 'أخطائي'])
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
  N.screens.weakness = { render: render };
})(window.Nahw = window.Nahw || {});
