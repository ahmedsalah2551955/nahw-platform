/* ==========================================================================
   screens/lesson.js — صفحة الدرس
   الحزمة ١: هيكل الشاشة والتحقق من وجود الدرس.
   الحزمة ٣: الشرح والجدول والأمثلة المعربة وصندوق «تذكّر».
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;

  /** جدول متجاوب: العمود الأول عنوان صف، والبقية خلايا عادية */
  function contentTable(headers, rows, className) {
    var wrapper = ui.el('div', { class: 'table-wrap' });
    var table = ui.el('table', { class: 'data-table' + (className ? ' ' + className : '') });

    var thead = ui.el('thead');
    var headRow = ui.el('tr');
    headers.forEach(function (label) {
      headRow.appendChild(ui.el('th', { scope: 'col', text: label }));
    });
    thead.appendChild(headRow);

    var tbody = ui.el('tbody');
    (rows || []).forEach(function (row) {
      var tr = ui.el('tr');
      (row || []).forEach(function (cell, index) {
        if (index === 0) {
          tr.appendChild(ui.el('th', { scope: 'row', text: cell }));
        } else {
          tr.appendChild(ui.el('td', { text: cell }));
        }
      });
      tbody.appendChild(tr);
    });

    table.appendChild(thead);
    table.appendChild(tbody);
    wrapper.appendChild(table);
    return wrapper;
  }

  function hasContent(lesson) {
    return (
      lesson &&
      lesson.ready === true &&
      Array.isArray(lesson.explanation) &&
      lesson.explanation.length > 0 &&
      lesson.ruleTable &&
      Array.isArray(lesson.ruleTable.headers) &&
      Array.isArray(lesson.ruleTable.rows) &&
      Array.isArray(lesson.examples) &&
      lesson.examples.length > 0
    );
  }

  function titleBlock(lesson, lessonId, section) {
    var meta = [
      ui.el('span', { class: 'chip chip--primary', text: 'الدرس ' + U.toArabicDigits(lessonId) }),
      section ? ui.el('span', { class: 'chip', text: section.name }) : null
    ];

    if (hasContent(lesson)) {
      meta.push(ui.el('span', { class: 'chip chip--success', text: 'محتوى جاهز' }));
      meta.push(
        ui.el('span', {
          class: 'chip',
          text: U.toArabicDigits(lesson.examples.length) + ' أمثلة معربة'
        })
      );
    } else {
      meta.push(ui.el('span', { class: 'chip chip--warning', text: 'قيد الإعداد' }));
    }

    return ui.el('div', { class: 'lesson-title-block' }, [
      ui.el('div', { class: 'lesson-title-block__meta' }, meta),
      ui.el('h1', {
        class: 'page-head__title',
        text: (lesson && lesson.title) || 'الدرس ' + U.toArabicDigits(lessonId)
      })
    ]);
  }

  function explanationCard(lesson) {
    return ui.card({ title: 'الشرح', icon: 'book' }, [
      ui.el(
        'ol',
        { class: 'lesson-lines' },
        lesson.explanation.map(function (line) {
          return ui.el('li', { text: line });
        })
      )
    ]);
  }

  function ruleCard(lesson) {
    var table = lesson.ruleTable;
    return ui.card(
      {
        title: 'جدول القاعدة',
        subtitle: table.title || null,
        icon: 'target'
      },
      [contentTable(table.headers, table.rows, 'data-table--rule')]
    );
  }

  function examplesSection(lesson) {
    var section = ui.el('section', { class: 'lesson-section', 'aria-labelledby': 'examples-title' }, [
      ui.el('div', { class: 'lesson-section__head' }, [
        ui.el('h2', { class: 'lesson-section__title', id: 'examples-title', text: 'أمثلة معربة' }),
        ui.el('p', {
          class: 'lesson-section__hint',
          text: 'اقرأ الجملة، ثم تابع إعراب كل كلمة في الجدول تحتها.'
        })
      ])
    ]);

    lesson.examples.forEach(function (example, index) {
      var parsing = Array.isArray(example.parsing) ? example.parsing : [];
      section.appendChild(
        ui.card({ title: 'المثال ' + U.toArabicDigits(index + 1), className: 'example-card' }, [
          ui.el('p', { class: 'example-sentence', dir: 'rtl', lang: 'ar', text: example.sentence }),
          parsing.length
            ? contentTable(
                ['الكلمة', 'الإعراب', 'العلامة'],
                parsing.map(function (item) {
                  return [item.word, item.role, item.sign];
                }),
                'data-table--parsing'
              )
            : ui.el('p', { class: 'text-sm text-muted', text: 'لا يوجد إعراب لهذا المثال بعد.' })
        ])
      );
    });

    return section;
  }

  function tipBox(lesson) {
    var raw = lesson.tip;
    var lines = Array.isArray(raw) ? raw : typeof raw === 'string' ? [raw] : [];
    if (!lines.length) return null;

    return ui.el('aside', { class: 'lesson-tip', role: 'note', 'aria-label': 'تذكّر' }, [
      ui.el('div', { class: 'lesson-tip__head' }, [
        ui.icon('sparkles', { size: 20 }),
        ui.el('h2', { class: 'lesson-tip__title', text: 'تذكّر' })
      ]),
      ui.el(
        'ul',
        { class: 'lesson-tip__list' },
        lines.map(function (line) {
          return ui.el('li', { text: line });
        })
      )
    ]);
  }

  function practiceCta(lessonId) {
    return ui.el('section', { class: 'lesson-cta' }, [
      ui.el('div', { class: 'lesson-cta__text' }, [
        ui.el('h2', { class: 'lesson-cta__title', text: 'جاهز للتطبيق؟' }),
        ui.el('p', {
          class: 'lesson-cta__hint',
          text: 'سبعة مستويات متدرجة، وقطعة قصيرة في كل مرة، وتغذية راجعة بعد كل سؤال.'
        })
      ]),
      ui.el('div', { class: 'lesson-cta__actions' }, [
        ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/lesson/' + lessonId + '/levels' }, [
          ui.icon('play', { size: 18 }),
          'ابدأ التدريب'
        ]),
        ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/' }, [
          ui.icon('arrow', { size: 18 }),
          'كل الدروس'
        ])
      ])
    ]);
  }

  function render(ctx) {
    var lessonId = Number(ctx.params.id);
    if (!isFinite(lessonId) || lessonId < 1) {
      return ui.comingSoon({
        icon: 'alert',
        title: 'درس غير موجود',
        text: 'الرقم الذي في الرابط لا يطابق أي درس. اختر الدرس من الصفحة الرئيسية.'
      });
    }

    return N.data.loadLessons().then(function (lessons) {
      var lesson = N.data.findLesson(lessons, lessonId);

      if (!lesson) {
        return ui.comingSoon({
          icon: 'alert',
          title: 'درس غير موجود',
          text: 'لا يوجد درس بهذا الرقم في المنهج. اختر درسًا من الصفحة الرئيسية.',
          backLabel: 'العودة إلى قائمة الدروس'
        });
      }

      var section = N.data.sectionFor(lessonId);
      var access = N.progress.lessonAccess(N.store.get(), lessons, lessonId);

      if (access.locked && access.reason === 'sequence') {
        return ui.comingSoon({
          icon: 'lock',
          title: 'هذا الدرس مقفل بالقفل التسلسلي',
          text: access.message,
          backHref: '#/',
          backLabel: 'كل الدروس',
          secondary: access.previous
            ? {
                href: '#/lesson/' + access.previous.id + '/levels',
                label: 'مستويات الدرس ' + U.toArabicDigits(access.previous.id)
              }
            : null
        });
      }

      var wrapper = ui.el('div', { class: 'stack' }, [titleBlock(lesson, lessonId, section)]);

      if (!hasContent(lesson)) {
        wrapper.appendChild(
          ui.comingSoon({
            icon: 'sparkles',
            title: 'هذا الدرس قيد الإعداد',
            text:
              'نضيف شرح الدرس وجدول قاعدته وأمثلته المعربة على دفعات. ' +
              'يمكنك الآن استعراض الأقسام والدروس المتاحة في الصفحة الرئيسية.',
            backLabel: 'العودة إلى قائمة الدروس'
          })
        );
        return wrapper;
      }

      wrapper.appendChild(explanationCard(lesson));
      wrapper.appendChild(ruleCard(lesson));
      wrapper.appendChild(examplesSection(lesson));

      var tip = tipBox(lesson);
      if (tip) wrapper.appendChild(tip);

      wrapper.appendChild(practiceCta(lessonId));
      return wrapper;
    });
  }

  N.screens = N.screens || {};
  N.screens.lesson = { render: render };
})(window.Nahw = window.Nahw || {});
