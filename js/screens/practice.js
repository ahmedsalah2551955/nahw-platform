/* ==========================================================================
   screens/practice.js — جلسة التدريب
   الحزمة ١: التحقق من معاملات المسار.
   الحزمة ٤: القطعة والسؤال والتغذية الراجعة والنقاط، والأنواع الستة.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var data = N.data;
  var progress = N.progress;
  var view = N.questionView;

  function levelName(level) {
    var info = N.session.levelInfo(level);
    return info ? info.name : '';
  }

  function invalidSession() {
    return ui.comingSoon({
      icon: 'alert',
      title: 'جلسة غير صحيحة',
      text:
        'تحتاج الجلسة إلى رقم درس ومستوى من ١ إلى ' +
        U.toArabicDigits(progress.MAX_LEVEL) +
        '.',
      backHref: '#/',
      backLabel: 'العودة إلى الدروس'
    });
  }

  function lockedLevel(lessonId, level) {
    var message = progress.gateMessage(N.store.get(), lessonId, level);
    return ui.comingSoon({
      icon: 'lock',
      title: 'هذا المستوى مقفل',
      text: message || 'أكمل شرط فتح هذا المستوى أولًا.',
      backHref: '#/lesson/' + lessonId + '/levels',
      backLabel: 'كل المستويات',
      secondary:
        level > 1
          ? {
              href: '#/practice/' + lessonId + '/' + (level - 1),
              label: 'المستوى ' + U.toArabicDigits(level - 1)
            }
          : null
    });
  }

  function noPassages(lessonId, level) {
    return ui.el('div', { class: 'stack' }, [
      ui.pageHead({
        eyebrow: 'الدرس ' + U.toArabicDigits(lessonId) + ' · المستوى ' + U.toArabicDigits(level),
        title: 'لا توجد قطع بعد',
        subtitle: 'بنك القطع يُضاف على دفعات، وهذا المستوى لم يصل إلى جهازك بعد.'
      }),
      ui.el('section', { class: 'placeholder-screen' }, [
        ui.el('span', { class: 'placeholder-screen__icon' }, [ui.icon('book', { size: 32 })]),
        ui.el('h2', { class: 'placeholder-screen__title', text: 'بانتظار محتوى القطع' }),
        ui.el('p', {
          class: 'placeholder-screen__text',
          text:
            'شرح الدرس وأمثلته جاهزة، أما قطع التدريب فتُضاف في حزمة المحتوى. ' +
            'يمكنك مراجعة الشرح والأمثلة الآن.'
        }),
        ui.el('div', { class: 'placeholder-screen__actions' }, [
          ui.el('a', { class: 'btn btn--primary', href: '#/lesson/' + lessonId }, [
            ui.icon('book', { size: 18 }),
            'العودة إلى الدرس'
          ]),
          ui.el('a', { class: 'btn btn--ghost', href: '#/lesson/' + lessonId + '/levels' }, [
            'كل المستويات'
          ])
        ])
      ])
    ]);
  }

  /* ------------------------------ بناء الشاشة ----------------------------- */

  function build(lesson, lessonId, level, session) {
    var isReview = session.mode === 'review';
    var root = ui.el('div', { class: 'stack practice' });

    var head = ui.pageHead({
      eyebrow: isReview
        ? 'مراجعة الأخطاء'
        : 'الدرس ' + U.toArabicDigits(lessonId) + ' · المستوى ' + U.toArabicDigits(level),
      title: lesson.title || 'جلسة تدريب',
      subtitle: isReview
        ? 'أسئلة أخطأت فيها سابقًا، سؤال واحد في كل مرة، والتفسير يظهر بعد كل إجابة.'
        : 'المستوى ' + levelName(level) + ' · سؤال واحد في كل مرة، ويظهر التفسير بعد كل إجابة.'
    });

    var bar = ui.el('section', { class: 'practice-bar', 'aria-label': 'تقدم الجلسة' });
    var barTop = ui.el('div', { class: 'practice-bar__top' }, [
      isReview
        ? ui.el('span', { class: 'chip chip--primary', text: 'مراجعة الأخطاء' })
        : ui.el('span', { class: 'level-badge', dataset: { level: String(level) }, text: 'المستوى ' + U.toArabicDigits(level) }),
      ui.el('span', { class: 'practice-bar__count', text: U.toArabicDigits(session.size) + ' قطع' }),
      ui.el('span', { class: 'practice-bar__points', text: '٠ إجابات صحيحة' }),
      ui.el('a', {
        class: 'practice-bar__exit',
        href: isReview ? '#/mistakes' : '#/lesson/' + lessonId + '/levels',
        text: 'خروج'
      })
    ]);
    var barLabel = ui.el('div', { class: 'progress__label' }, [
      ui.el('span', { class: 'practice-bar__position', text: '' }),
      ui.el('span', { class: 'progress__value practice-bar__passages', text: '' })
    ]);
    var barProgress = ui.progressBar(0, { label: 'تقدم الأسئلة في الجلسة' });
    bar.appendChild(barTop);
    bar.appendChild(barLabel);
    bar.appendChild(barProgress);

    var passageCard = ui.el('section', { class: 'card practice-passage', 'aria-label': 'القطعة' });
    var questionCard = ui.el('section', { class: 'card practice-question', 'aria-label': 'السؤال' });
    var feedbackRegion = ui.el('div', {
      class: 'practice-feedback',
      'aria-live': 'polite',
      'aria-atomic': 'false'
    });

    root.appendChild(head);
    root.appendChild(bar);
    root.appendChild(passageCard);
    root.appendChild(questionCard);
    root.appendChild(feedbackRegion);

    var locked = false; // يمنع الإجابة المزدوجة

    function updateBar() {
      var info = N.session.progress();
      if (!info) return;
      barProgress.setAttribute('aria-valuenow', String(info.percent));
      barProgress.querySelector('.progress__bar').style.width = info.percent + '%';
      barLabel.querySelector('.practice-bar__position').textContent =
        'السؤال ' + U.toArabicDigits(info.index) + ' من ' + U.toArabicDigits(info.total);
      barLabel.querySelector('.practice-bar__passages').textContent =
        'القطعة ' + U.toArabicDigits(info.passageIndex) + ' من ' + U.toArabicDigits(info.passageCount);
      barTop.querySelector('.practice-bar__points').textContent =
        U.toArabicDigits(info.correct) + ' إجابات صحيحة';
    }

    function paintPassage(item) {
      view.renderPassage(passageCard, item, { onChoose: submit });
    }

    function paintQuestion(item) {
      view.renderQuestion(questionCard, item, {
        onChoose: submit,
        position: {
          index: item.questionInPassage + 1,
          total: item.passageQuestions
        }
      });
    }

    function markAnswer(item, answerRecord) {
      if (item.type === 'tap') {
        view.markPassage(passageCard, item, {
          chosenText: answerRecord.chosenText,
          reveal: true
        });
        return;
      }
      view.markOptions(questionCard, item, {
        chosenIndex: answerRecord.chosenIndex,
        reveal: true
      });
    }

    function nextLabel(item) {
      if (item.questionInPassage + 1 < item.passageQuestions) return 'السؤال التالي';
      if (item.passageIndex + 1 < session.passages.length) return 'القطعة التالية';
      return 'عرض النتيجة';
    }

    function showFeedback(item, feedback) {
      ui.clear(feedbackRegion);

      var title = feedback.correct ? 'أحسنت!' : 'حاول مرة أخرى';
      var box = ui.el('div', {
        class: 'feedback ' + (feedback.correct ? 'feedback--correct' : 'feedback--wrong')
      }, [
        ui.el('div', { class: 'feedback__head' }, [
          ui.el('span', { class: 'feedback__icon' }, [
            ui.icon(feedback.correct ? 'check' : 'alert', { size: 22 })
          ]),
          ui.el('strong', { class: 'feedback__title', text: title }),
          ui.el('span', { class: 'chip chip--muted feedback__type', text: view.label(item.type) })
        ])
      ]);

      if (!feedback.correct) {
        box.appendChild(
          ui.el('p', { class: 'feedback__answer' }, [
            ui.el('span', { class: 'feedback__label', text: 'الإجابة الصحيحة:' }),
            ui.el('span', { class: 'feedback__correct', text: item.answerText })
          ])
        );
      }

      if (item.type === 'fill' && view.hasBlank(item.prompt)) {
        box.appendChild(
          ui.el('p', { class: 'feedback__sentence', dir: 'rtl', lang: 'ar' }, [
            ui.el('span', { class: 'feedback__label', text: 'الجملة مكتملة:' }),
            ui.el('span', {
              class: 'feedback__correct',
              text: view.filledPrompt(item, item.answerText)
            })
          ])
        );
      }

      box.appendChild(ui.el('p', { class: 'feedback__explain', text: item.explain }));

      var next = ui.el(
        'button',
        {
          type: 'button',
          class: 'btn btn--primary',
          onclick: function () {
            var moved = N.session.advance();
            if (!moved) {
              var result = N.session.complete();
              if (!result) {
                N.router.navigate('/');
                return;
              }
              N.router.navigate('/result');
              return;
            }
            renderStep();
          }
        },
        [nextLabel(item), ui.icon('arrow', { size: 18 })]
      );
      box.appendChild(ui.el('div', { class: 'feedback__actions' }, [next]));
      feedbackRegion.appendChild(box);

      N.ui.announce(feedback.correct ? 'إجابة صحيحة. ' + item.explain : 'إجابة غير صحيحة. ' + item.explain);
      try {
        next.focus({ preventScroll: true });
      } catch (e) {
        next.focus();
      }
    }

    function submit(value) {
      if (locked) return;
      var item = N.session.current();
      if (!item) return;
      var feedback = N.session.answer(value);
      if (!feedback || !feedback.ok) return;

      locked = true;
      var answerRecord = N.session.currentAnswer();
      markAnswer(item, answerRecord);

      showFeedback(item, feedback);
      updateBar();
    }

    /** اختصارات لوحة المفاتيح: ١–٦ لاختيار الخيار، وEnter يتابع بعد التغذية الراجعة */
    root.addEventListener('keydown', function (event) {
      if (event.altKey || event.ctrlKey || event.metaKey) return;
      var item = N.session.current();
      if (!item || locked || item.type === 'tap' || !item.options) return;

      var index = '123456'.indexOf(event.key);
      if (index === -1) index = '١٢٣٤٥٦'.indexOf(event.key);
      if (index === -1 || index >= item.options.length) return;

      event.preventDefault();
      submit(index);
    });

    function renderStep() {
      var item = N.session.current();
      if (!item) {
        N.router.navigate('/result');
        return;
      }
      locked = false;
      paintPassage(item);
      paintQuestion(item);
      ui.clear(feedbackRegion);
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

    renderStep();
    return root;
  }

  /* -------------------------------- المسار -------------------------------- */

  function reviewEmpty() {
    return ui.comingSoon({
      icon: 'check',
      title: 'لا أخطاء محفوظة',
      text: 'كل إجاباتك صحيحة حتى الآن. بعد التدريب أو الاختبار تُجمع هنا الأسئلة التي تحتاج مراجعة.',
      backLabel: 'العودة إلى الدروس',
      secondary: { href: '#/dashboard', label: 'لوحة التقدم' }
    });
  }

  function renderReview() {
    var state = N.store.get();
    var mistakes = state.mistakes || [];
    if (!mistakes.length) return reviewEmpty();

    return data.loadLessons().then(function (lessons) {
      var ids = [];
      mistakes.forEach(function (mistake) {
        var id = Number(mistake.lesson);
        if (id > 0 && ids.indexOf(id) === -1 && data.hasPassages(data.findLesson(lessons, id))) {
          ids.push(id);
        }
      });

      return data.loadBundles(ids).then(function (bundles) {
        var started = N.session.startReview({
          mistakes: mistakes,
          bundles: bundles,
          size: state.settings.sessionSize,
          all: true
        });

        if (!started.ok) {
          return ui.comingSoon({
            icon: 'alert',
            title: 'تعذّر تجهيز المراجعة',
            text: 'الأسئلة المحفوظة لا تُطابق المحتوى الحالي، وستُصحّح عند تحديث بيانات الدروس.',
            backHref: '#/mistakes',
            backLabel: 'العودة إلى أخطائي'
          });
        }

        return build({ id: 0, title: 'مراجعة الأخطاء' }, 0, 0, started.session);
      });
    });
  }

  function render(ctx) {
    if (ctx.path === '/review') return renderReview();

    var lessonId = Number(ctx.params.lesson);
    var level = Number(ctx.params.level);

    if (
      !isFinite(lessonId) ||
      lessonId < 1 ||
      !isFinite(level) ||
      level < 1 ||
      level > progress.MAX_LEVEL
    ) {
      return invalidSession();
    }

    var state = N.store.get();

    return data.loadLessons().then(function (lessons) {
      var lesson = data.findLesson(lessons, lessonId);

      if (!lesson) {
        return ui.comingSoon({
          icon: 'alert',
          title: 'درس غير موجود',
          text: 'لا يوجد درس بهذا الرقم في المنهج. اختر درسًا من الصفحة الرئيسية.',
          backLabel: 'العودة إلى قائمة الدروس'
        });
      }

      if (!lesson.ready) {
        return ui.comingSoon({
          icon: 'sparkles',
          title: 'هذا الدرس قيد الإعداد',
          text: 'تُضاف قطع التدريب مع اكتمال محتوى الدرس. يمكنك مراجعة الدروس الجاهزة الآن.',
          backLabel: 'العودة إلى قائمة الدروس'
        });
      }

      var access = progress.lessonAccess(state, lessons, lessonId);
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

      if (!progress.isLevelUnlocked(state, lessonId, level)) {
        return lockedLevel(lessonId, level);
      }

      var loadBundle = data.hasPassages(lesson)
        ? data.loadLessonPassages(lessonId)
        : Promise.resolve(null);

      return loadBundle.then(function (bundle) {
        if (!data.passagesForLevel(bundle, level).length) {
          return noPassages(lessonId, level);
        }

        var started = N.session.start({
          lessonId: lessonId,
          level: level,
          bundle: bundle,
          size: state.settings.sessionSize,
          lessonTitle: lesson.title || ''
        });

        if (!started.ok) {
          return noPassages(lessonId, level);
        }

        if (!started.session.credit) {
          N.ui.toast('فتح كل المستويات مفعّل: هذه المحاولة للتدريب فقط، ولا تُحتسب نجاحًا.', {
            duration: 3600
          });
        }

        return build(lesson, lessonId, level, started.session);
      });
    });
  }

  N.screens = N.screens || {};
  N.screens.practice = { render: render };
})(window.Nahw = window.Nahw || {});
