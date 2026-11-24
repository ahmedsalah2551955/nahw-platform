/* ==========================================================================
   screens/final.js — الاختبار النهائي (محاكاة) والشهادة الداخلية
   الحزمة ٥: أربعون سؤالًا في ستين دقيقة من الدروس المتقنة، وشهادة عند النجاح.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var engine = N.examEngine;

  function specFor(exams, lessonIds) {
    return engine.resolveSpec('final', {
      examData: exams,
      lessons: lessonIds,
      levels: [1, 2, 3, 4, 5, 6, 7],
      count: engine.facts('final').questions,
      minutes: engine.facts('final').minutes
    });
  }

  function start(lessonIds, exams) {
    var spec = specFor(exams, lessonIds);
    if (!lessonIds.length) {
      ui.toast('لا توجد دروس متقنة تكفي للمحاكاة.', { type: 'danger' });
      return Promise.resolve(false);
    }

    return data.loadBundles(lessonIds).then(function (bundles) {
      var started = N.session.startExam({
        kind: 'final',
        spec: spec,
        lessons: lessonIds,
        bundles: bundles
      });
      if (!started.ok) {
        ui.toast('تعذّر تجهيز الاختبار النهائي، تحقق من بنك الأسئلة.', { type: 'danger' });
        return false;
      }
      N.router.navigate('/exam/run');
      return true;
    });
  }

  function certificateCard(cert) {
    return ui.el('section', { class: 'certificate', id: 'final-certificate' }, [
      ui.el('div', { class: 'certificate__ornament', 'aria-hidden': 'true' }, ['✦']),
      ui.el('p', { class: 'certificate__eyebrow', text: 'منصة النحو — الصف الثالث الإعدادي' }),
      ui.el('h2', { class: 'certificate__title', text: 'شهادة إتمام الاختبار النهائي' }),
      ui.el('p', {
        class: 'certificate__text',
        text: 'تشهد المنصة بأن صاحب هذه النتيجة اجتاز محاكاة الاختبار النهائي بنجاح.'
      }),
      ui.el('div', { class: 'certificate__score' }, [
        ui.el('span', { class: 'certificate__percent', text: U.toArabicDigits(cert.percent) + '٪' }),
        ui.el('span', {
          class: 'certificate__meta',
          text:
            U.toArabicDigits(cert.correct) +
            ' من ' +
            U.toArabicDigits(cert.total) +
            ' · ' +
            U.formatDate(cert.at)
        })
      ]),
      ui.el('div', { class: 'certificate__footer' }, [
        ui.el('span', { text: 'عدد الدروس المشمولة: ' + U.toArabicDigits(cert.lessons || 0) }),
        ui.el('span', { text: 'شهادة داخلية غير رسمية' })
      ])
    ]);
  }

  function build(root, ctx) {
    var lessons = ctx.lessons;
    var avail = engine.availability('final', { state: ctx.state, lessons: lessons });
    var masteredIds = engine.masteredLessonIds(lessons, ctx.state);
    var certificates = Array.isArray(ctx.state.certificates) ? ctx.state.certificates : [];
    var best = certificates.length ? certificates[0] : null;

    root.appendChild(
      ui.pageHead({
        eyebrow: 'الاختبار النهائي',
        title: 'محاكاة الاختبار النهائي',
        subtitle:
          'أربعون سؤالًا في ستين دقيقة من الدروس المتقنة، بتوازن صعوبة وتغطية كل درس.'
          + ' النجاح ٦٠٪ يمنح شهادة داخلية قابلة للطباعة.'
      })
    );

    if (best) {
      root.appendChild(certificateCard(best));
      root.appendChild(
        ui.el('div', { class: 'row certificate-actions' }, [
          ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--primary',
              onclick: function () {
                window.print();
              }
            },
            [ui.icon('download', { size: 18 }), 'طباعة الشهادة']
          )
        ])
      );
    }

    var masteryProgress = ui.progressBar(
      U.percent(avail.progress ? avail.progress.mastered : 0, 20),
      { label: 'الدروس المتقنة المطلوبة للمحاكاة' }
    );

    var lessonsList = null;
    if (masteredIds.length) {
      lessonsList = ui.el('div', { class: 'certificate-lessons' });
      masteredIds.slice(0, 20).forEach(function (id) {
        var lesson = data.findLesson(lessons, id);
        lessonsList.appendChild(
          ui.el('span', {
            class: 'chip chip--success',
            text: lesson ? lesson.title || 'الدرس ' + U.toArabicDigits(id) : 'الدرس ' + U.toArabicDigits(id)
          })
        );
      });
    }

    root.appendChild(
      ui.card(
        {
          title: 'شروط المحاكاة',
          subtitle: 'تُبنى الأسئلة من الدروس التي أتقنتها فقط، بحد أقصى عشرين درسًا.',
          icon: 'trophy'
        },
        [
          ui.el('div', { class: 'exam-progress-row' }, [
            ui.el('span', { text: 'الدروس المتقنة' }),
            ui.el('strong', {
              text:
                U.toArabicDigits(avail.progress ? avail.progress.mastered : 0) +
                ' من ٢٠'
            })
          ]),
          masteryProgress,
          ui.el('div', { class: 'exam-type__meta' }, [
            ui.el('span', { class: 'chip', text: '٤٠ سؤالًا' }),
            ui.el('span', { class: 'chip' }, [ui.icon('clock', { size: 14 }), '٦٠ دقيقة']),
            ui.el('span', { class: 'chip chip--primary', text: 'النجاح ٦٠٪' })
          ]),
          avail.available
            ? ui.el('div', { class: 'banner banner--success' }, [
                ui.el('span', { class: 'banner__icon' }, [ui.icon('check', { size: 20 })]),
                ui.el('div', {}, [
                  ui.el('strong', { class: 'banner__title', text: 'المحاكاة متاحة' }),
                  ui.el('span', {
                    class: 'text-sm',
                    text:
                      'ستُبنى الأسئلة من ' +
                      U.arabicPlural(Math.min(masteredIds.length, 20), {
                        few: 'دروس متقنة',
                        many: 'درسًا متقنًا'
                      }) +
                      '.'
                  })
                ])
              ])
            : ui.el('div', { class: 'banner banner--accent' }, [
                ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
                ui.el('div', {}, [
                  ui.el('strong', { class: 'banner__title', text: 'المحاكاة مقفلة' }),
                  ui.el('span', { class: 'text-sm', text: avail.reason })
                ])
              ]),
          lessonsList,
          ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--primary btn--block btn--lg',
              disabled: !avail.available,
              onclick: function () {
                start(masteredIds.slice(0, 20), ctx.exams);
              }
            },
            [ui.icon('trophy', { size: 18 }), 'ابدأ المحاكاة النهائية']
          ),
          ui.el('a', {
            class: 'btn btn--ghost btn--block',
            href: '#/dashboard',
            text: 'لوحة التقدم'
          })
        ]
      )
    );

    if (!masteredIds.length) {
      root.appendChild(
        ui.el('p', {
          class: 'text-sm text-muted text-center',
          text:
            'يتحقق إتقان الدرس بالنجاح في المستوى ٧ بنسبة ٨٠٪، أو المستوى ٥ بنسبة ٨٠٪'
            + ' والمستوى ٦ بنسبة ٧٥٪. أكمل تدريب الدروس ثم عُد للمحاكاة.'
        })
      );
    }
  }

  function render() {
    return data.loadLessons().then(function (lessons) {
      return data.loadExams().then(function (exams) {
        var root = ui.el('div', { class: 'stack final-exam' });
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
  N.screens.final = { render: render };
})(window.Nahw = window.Nahw || {});
