/* ==========================================================================
   screens/result.js — نتيجة الجلسة
   الحزمة ١: هيكل الشاشة.
   الحزمة ٤: النتيجة والنسبة وفتح المستوى التالي ومراجعة الأخطاء،
   وملخّص دقة كل نوع من أنواع الأسئلة الستة.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var progress = N.progress;
  var view = N.questionView;

  function examInfo(result) {
    return N.examEngine ? N.examEngine.info(result.kind) : { label: 'اختبار', icon: 'exam' };
  }

  function examLabel(result) {
    return result.title || examInfo(result).label || 'اختبار';
  }

  function passState(result) {
    if (result.passPercent == null) return null;
    return Number(result.percent) >= Number(result.passPercent);
  }

  function message(result) {
    if (result.mode === 'exam') {
      if (result.kind === 'daily') {
        if (result.passed) return 'تحدي اليوم ناجح! حصلت على نقاطك، والسلسلة محفوظة.';
        if (result.percent >= 30) return 'تحدي اليوم قريب؛ راجع التفسيرات ثم عد غدًا.';
        return 'لا بأس، تحدي اليوم للتمرين. راجع أخطاءك وعد غدًا.';
      }
      if (result.kind === 'quick') {
        if (result.percent >= 90) return 'تدريب سريع ممتاز، وإجاباتك دقيقة.';
        if (result.percent >= 60) return 'تدريب جيد؛ راجع التفسيرات لتثبيت القاعدة.';
        return 'تدريب سريع للتذكير؛ اقرأ التفسيرات ثم أعد المحاولة.';
      }
      if (result.kind === 'level') {
        if (result.openedLevel) {
          return 'اجتزت اختبار المستوى وفتحت المستوى ' + U.toArabicDigits(result.openedLevel) + '.';
        }
        if (result.passed && result.nextLevel) {
          return 'نجحت في اختبار المستوى، والمستوى ' + U.toArabicDigits(result.nextLevel) + ' متاح لك.';
        }
        if (result.passed) return 'نجحت في اختبار المستوى، لكن شرط المستوى التالي لم يكتمل بعد.';
        if (result.percent >= 50) return 'قريب من النجاح؛ راجع الأخطاء ثم أعد اختبار المستوى.';
        return 'لم تصل إلى نسبة النجاح. راجع الدرس ثم أعد الاختبار.';
      }
      if (result.kind === 'lesson') {
        if (result.crown) return 'أتقنت الدرس وحصلت على تاجه! انتقل إلى الدرس التالي بثقة.';
        if (result.percent >= 50) return 'قريب من اجتياز اختبار الدرس؛ راجع أخطاءك وأعد المحاولة.';
        return 'راجع مستويات الدرس ثم أعد الاختبار الشامل.';
      }
      if (result.kind === 'section') {
        if (result.passed) return 'اجتزت اختبار القسم، وتثبيت واضح لدروسه.';
        if (result.percent >= 50) return 'قريب من نسبة القسم؛ راجع الدروس الأضعف ثم أعد الاختبار.';
        return 'راجع دروس القسم أولًا، ثم أعد الاختبار على دروس أقل.';
      }
      if (result.kind === 'final') {
        if (result.certificate) return 'اجتزت المحاكاة النهائية، وشهادتك الداخلية جاهزة للطباعة.';
        if (result.percent >= 50) return 'قريب من اجتياز المحاكاة؛ راجع الأخطاء ثم أعد المحاولة.';
        return 'المحاكاة تحتاج مراجعة أوسع؛ راجع الدروس المتقنة ثم أعد المحاولة.';
      }
      if (result.percent >= 90) return 'نتيجة ممتازة في اختبار مختلط، وتثبيت واضح للقواعد.';
      if (result.percent >= 70) return 'نتيجة جيدة، وراجع الأسئلة التي أخطأت فيها لتثبيت أضعف المواضع.';
      if (result.percent >= 50) return 'بداية جيدة؛ راجع التفسيرات ثم أعد الاختبار بعد مراجعة الدروس.';
      return 'لا بأس، راجع أخطاءك درسًا درسًا ثم أعد الاختبار على دروس أقل.';
    }
    if (result.mode === 'review') {
      if (result.percent >= 90) return 'مراجعة ممتازة، وثبات واضح في القاعدة.';
      if (result.percent >= 70) return 'مراجعة جيدة، وبقيت بعض المواضع تحتاج تثبيتًا.';
      return 'راجع التفسيرات مرة أخرى، ثم أعد هذه المجموعة.';
    }
    if (result.mastered) return 'أتقنت الدرس! انتقل إلى الدرس التالي بثقة.';
    if (result.percent >= 90) return 'ممتاز! إجاباتك دقيقة، واصل بهذا المستوى.';
    if (result.percent >= 70) return 'أحسنت! اجتزت المستوى، والخطوة التالية أقرب.';
    if (result.percent >= 50) return 'بداية جيدة؛ راجع التفسيرات ثم أعد المحاولة.';
    return 'لا بأس، كل خطأ يعلّمك قاعدة. اقرأ التفسير وأعد المحاولة.';
  }

  function hero(result) {
    var tone = result.passed ? 'result-hero--pass' : 'result-hero--retry';
    var heroNode = ui.el('section', { class: 'result-hero ' + tone, 'aria-labelledby': 'result-title' });

    heroNode.appendChild(
      ui.el('p', {
        class: 'result-hero__eyebrow',
        text:
          result.mode === 'review'
            ? 'مراجعة الأخطاء'
            : result.mode === 'exam'
              ? 'نتيجة ' + (examInfo(result).label || 'الاختبار')
              : 'نهاية الجلسة'
      })
    );
    heroNode.appendChild(
      ui.el('h1', { class: 'result-hero__title', id: 'result-title', text: 'جبت ' + U.toArabicDigits(result.correct) + ' من ' + U.toArabicDigits(result.total) })
    );

    var scoreRow = ui.el('div', { class: 'result-hero__score' }, [
      ui.el('span', { class: 'result-hero__percent', text: U.toArabicDigits(result.percent) + '٪' }),
      ui.el('div', { class: 'result-hero__meter' }, [
        ui.progressBar(result.percent, { size: 'lg', label: 'نسبة الإجابات الصحيحة' })
      ])
    ]);
    heroNode.appendChild(scoreRow);
    heroNode.appendChild(ui.el('p', { class: 'result-hero__message', text: message(result) }));

    var chips = ui.el('div', { class: 'result-hero__chips' });

    if (result.mode === 'exam') {
      chips.appendChild(
        ui.el('span', {
          class: 'chip chip--primary',
          text: examInfo(result).label || 'اختبار'
        })
      );

      if (result.kind === 'section' || result.kind === 'final') {
        chips.appendChild(
          ui.el('span', {
            class: 'chip',
            text: U.lessonCountLabel((result.lessons || []).length)
          })
        );
      } else if (result.kind === 'level') {
        chips.appendChild(
          ui.el('span', {
            class: 'level-badge',
            dataset: { level: String(result.level) },
            text: 'المستوى ' + U.toArabicDigits(result.level)
          })
        );
      } else if (result.kind === 'lesson' && result.lessonId) {
        chips.appendChild(
          ui.el('span', { class: 'chip', text: 'الدرس ' + U.toArabicDigits(result.lessonId) })
        );
      } else if (result.kind === 'mixed') {
        chips.appendChild(
          ui.el('span', {
            class: 'chip',
            text: U.lessonCountLabel((result.lessons || []).length)
          })
        );
        chips.appendChild(
          ui.el('span', {
            class: 'chip',
            text: result.level ? 'المستوى ' + U.toArabicDigits(result.level) : 'كل المستويات'
          })
        );
      }

      if (result.timerMin) {
        chips.appendChild(
          ui.el('span', { class: 'chip' }, [
            ui.icon('clock', { size: 14 }),
            'مؤقت ' + U.toArabicDigits(result.timerMin) + ' دقيقة'
          ])
        );
      }

      if (result.passPercent != null) {
        chips.appendChild(
          result.passed
            ? ui.el('span', { class: 'chip chip--success' }, [
                ui.icon('check', { size: 14 }),
                result.kind === 'level' && result.levelCreditApplied === false
                  ? 'نجاح غير محتسب'
                  : 'نجاح'
              ])
            : ui.el('span', { class: 'chip chip--warning' }, [
                ui.icon('target', { size: 14 }),
                'يحتاج ' + U.toArabicDigits(result.passPercent) + '٪'
              ])
        );
      } else if (result.kind === 'quick') {
        chips.appendChild(
          ui.el('span', { class: 'chip chip--muted', text: 'بلا تسجيل' })
        );
      }

      if (result.crown) {
        chips.appendChild(
          ui.el('span', { class: 'chip chip--success' }, [
            ui.icon('trophy', { size: 14 }),
            'تاج الدرس'
          ])
        );
      }

      if (result.certificate) {
        chips.appendChild(
          ui.el('span', { class: 'chip chip--success' }, [
            ui.icon('star', { size: 14 }),
            'شهادة داخلية'
          ])
        );
      }

      if (result.kind === 'daily') {
        chips.appendChild(
          ui.el('span', { class: 'chip chip--primary' }, [
            ui.icon('sparkles', { size: 14 }),
            '+' + U.toArabicDigits(result.points || 0) + ' نقطة'
          ])
        );
      }
    } else if (result.mode === 'review') {
      chips.appendChild(ui.el('span', { class: 'chip chip--primary', text: 'مراجعة الأخطاء' }));
      chips.appendChild(
        ui.el('span', {
          class: 'chip',
          text: U.arabicPlural(result.correct, {
            one: 'إجابة صحيحة',
            two: 'إجابتان صحيحتان',
            few: 'إجابات صحيحة',
            many: 'إجابة صحيحة'
          })
        })
      );
    } else {
      chips.appendChild(
        ui.el('span', { class: 'chip', text: 'الدرس ' + U.toArabicDigits(result.lessonId) })
      );
      chips.appendChild(
        ui.el('span', {
          class: 'level-badge',
          dataset: { level: String(result.level) },
          text: 'المستوى ' + U.toArabicDigits(result.level)
        })
      );
      chips.appendChild(
        result.credited
          ? ui.el('span', { class: 'chip chip--success' }, [ui.icon('check', { size: 14 }), 'نجاح'])
          : result.passed
            ? ui.el('span', { class: 'chip chip--primary', text: 'نتيجة جيدة' })
            : ui.el('span', { class: 'chip chip--warning' }, [
                ui.icon('target', { size: 14 }),
                'يحتاج ' + U.toArabicDigits(progress.PASS_MARK) + '٪'
              ])
      );
      if (result.stars) {
        chips.appendChild(
          ui.el('span', { class: 'chip chip--success' }, [
            ui.icon('star', { size: 14 }),
            'نجمة المستوى'
          ])
        );
      }
    }

    heroNode.appendChild(chips);

    return heroNode;
  }

  function banners(result) {
    var out = [];

    if (result.mode === 'exam') {
      if (result.kind === 'quick') {
        out.push(
          ui.el('div', { class: 'banner banner--accent' }, [
            ui.el('span', { class: 'banner__icon' }, [ui.icon('flame', { size: 20 })]),
            ui.el('div', {}, [
              ui.el('strong', { class: 'banner__title', text: 'تدريب سريع بلا تسجيل' }),
              ui.el('span', {
                class: 'text-sm',
                text: 'لا تُضاف هذه المحاولة إلى سجل الاختبارات ولا إلى أخطائي، ولكنها تحفظ سلسلتك اليومية.'
              })
            ])
          ])
        );
      } else if (result.kind === 'daily') {
        out.push(
          ui.el('div', { class: 'banner banner--success' }, [
            ui.el('span', { class: 'banner__icon' }, [ui.icon('flame', { size: 20 })]),
            ui.el('div', {}, [
              ui.el('strong', { class: 'banner__title', text: 'نقاط اليوم وسلسلتك' }),
              ui.el('span', {
                class: 'text-sm',
                text:
                  'حصلت على ' +
                  U.toArabicDigits(result.points || 0) +
                  ' نقطة، وعاد التحدي غدًا. النجاح يمنح نقاطًا إضافية.'
              })
            ])
          ])
        );
      } else {
        out.push(
          ui.el('div', { class: 'banner' }, [
            ui.el('span', { class: 'banner__icon' }, [ui.icon('chart', { size: 20 })]),
            ui.el('div', {}, [
              ui.el('strong', { class: 'banner__title', text: 'سُجّلت في لوحة التقدم' }),
              ui.el('span', {
                class: 'text-sm',
                text:
                  (result.kind === 'level'
                    ? 'اختبار المستوى بديل معتمد لفتح المستوى التالي. '
                    : result.kind === 'lesson'
                      ? 'اجتياز اختبار الدرس يمنح تاجه. '
                      : result.kind === 'final'
                        ? 'المحاكاة النهائية لا تفتح مستويات ولا تمنح تاجًا. '
                        : 'هذا الاختبار لا يفتح المستويات ولا يمنح نجومًا. ') +
                  (result.recorded ? 'النتيجة محفوظة في سجل الاختبارات. ' : '') +
                  (result.wrong
                    ? 'أُضيفت أسئلة الأخطاء إلى قائمة المراجعة.'
                    : 'ولا أخطاء في هذه المحاولة.')
              })
            ])
          ])
        );
      }

      if (result.kind === 'level') {
        if (result.openedLevel) {
          out.push(
            ui.el('div', { class: 'banner banner--success' }, [
              ui.el('span', { class: 'banner__icon' }, [ui.icon('sparkles', { size: 20 })]),
              ui.el('div', {}, [
                ui.el('strong', {
                  class: 'banner__title',
                  text: 'فتح المستوى ' + U.toArabicDigits(result.openedLevel)
                }),
                ui.el('span', {
                  class: 'text-sm',
                  text: 'اجتزت اختبار المستوى بالنسبة المطلوبة، وأصبح المستوى التالي متاحًا.'
                })
              ])
            ])
          );
        } else if (result.passed && result.levelCreditApplied === false) {
          out.push(
            ui.el('div', { class: 'banner banner--accent' }, [
              ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
              ui.el('div', {}, [
                ui.el('strong', { class: 'banner__title', text: 'نتيجة غير محتسبة' }),
                ui.el('span', {
                  class: 'text-sm',
                  text:
                    'دخلت المستوى من «فتح كل المستويات»، فلا تُحتسب نتيجة الاختبار نجاحًا ولا تفتح المستوى التالي.'
                })
              ])
            ])
          );
        } else if (result.passed && result.nextLevel) {
          out.push(
            ui.el('div', { class: 'banner banner--success' }, [
              ui.el('span', { class: 'banner__icon' }, [ui.icon('check', { size: 20 })]),
              ui.el('div', {}, [
                ui.el('strong', {
                  class: 'banner__title',
                  text: 'المستوى ' + U.toArabicDigits(result.nextLevel) + ' متاح'
                }),
                ui.el('span', {
                  class: 'text-sm',
                  text: 'المستوى التالي مفتوح بالفعل، ويمكنك بدء تدريبه الآن.'
                })
              ])
            ])
          );
        } else if (result.passed) {
          var gate = progress.gateMessage(N.store.get(), result.lessonId, result.level + 1);
          out.push(
            ui.el('div', { class: 'banner banner--accent' }, [
              ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
              ui.el('div', {}, [
                ui.el('strong', { class: 'banner__title', text: 'المستوى التالي ما زال مقفلًا' }),
                ui.el('span', { class: 'text-sm', text: gate || 'أكمل شرط البوابة أولًا.' })
              ])
            ])
          );
        }
      }

      if (result.crown) {
        out.push(
          ui.el('div', { class: 'banner banner--accent' }, [
            ui.el('span', { class: 'banner__icon' }, [ui.icon('trophy', { size: 20 })]),
            ui.el('div', {}, [
              ui.el('strong', { class: 'banner__title', text: 'تاج الدرس' }),
              ui.el('span', {
                class: 'text-sm',
                text: 'اجتزت اختبار الدرس الشامل، وسُجّل التاج في صفحة الدرس ولوحة التقدم.'
              })
            ])
          ])
        );
      }

      if (result.kind === 'final') {
        out.push(
          ui.el(
            'div',
            { class: 'banner ' + (result.certificate ? 'banner--success' : 'banner--accent') },
            [
              ui.el('span', { class: 'banner__icon' }, [
                ui.icon(result.certificate ? 'trophy' : 'lock', { size: 20 })
              ]),
              ui.el('div', {}, [
                ui.el('strong', {
                  class: 'banner__title',
                  text: result.certificate ? 'شهادة داخلية جاهزة' : 'لم تُصدر الشهادة'
                }),
                ui.el('span', {
                  class: 'text-sm',
                  text: result.certificate
                    ? 'يمكنك طباعة الشهادة من صفحة الاختبار النهائي.'
                    : 'تحتاج نسبة ٦٠٪ للحصول على الشهادة الداخلية. راجع أخطاءك وأعد المحاولة.'
                })
              ])
            ]
          )
        );
      }
    }

    if (result.mode === 'review') {
      out.push(
        ui.el('div', { class: 'banner banner--success' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('check', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'تحديث قائمة الأخطاء' }),
            ui.el('span', {
              class: 'text-sm',
              text: result.wrong
                ? 'أُزيلت الأخطاء التي أجبت عنها صحيحة، وبقيت ' +
                  U.toArabicDigits(result.wrong) +
                  ' للمراجعة القادمة.'
                : 'أُزيلت كل أسئلة هذه المجموعة من قائمة الأخطاء.'
            })
          ])
        ])
      );
    }

    if (result.mode === 'practice' && !result.credit) {
      out.push(
        ui.el('div', { class: 'banner banner--accent' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'محاولة تدريبية' }),
            ui.el('span', {
              class: 'text-sm',
              text: 'دخلت هذا المستوى من «فتح كل المستويات»، فلا تُحتسب النتيجة نجاحًا ولا تمنح نجمة.'
            })
          ])
        ])
      );
    }

    if (result.unlockedNext) {
      out.push(
        ui.el('div', { class: 'banner banner--success' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('sparkles', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', {
              class: 'banner__title',
              text: 'فتح المستوى ' + U.toArabicDigits(result.nextLevel)
            }),
            ui.el('span', {
              class: 'text-sm',
              text: 'تجاوزت شرط البوابة، وأصبح المستوى التالي متاحًا لك.'
            })
          ])
        ])
      );
    } else if (result.mode === 'practice' && result.credited && result.nextGate) {
      out.push(
        ui.el('div', { class: 'banner banner--accent' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('lock', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'المستوى التالي ما زال مقفلًا' }),
            ui.el('span', { class: 'text-sm', text: result.nextGate })
          ])
        ])
      );
    }

    if (result.mastered) {
      out.push(
        ui.el('div', { class: 'banner banner--accent' }, [
          ui.el('span', { class: 'banner__icon' }, [ui.icon('trophy', { size: 20 })]),
          ui.el('div', {}, [
            ui.el('strong', { class: 'banner__title', text: 'الدرس متقن' }),
            ui.el('span', {
              class: 'text-sm',
              text:
                'تحققت قاعدة الإتقان: المستوى ٧ بـ٨٠٪، أو المستوى ٥ بـ٨٠٪ والمستوى ٦ بـ٧٥٪. ' +
                'سُجّل الدرس في الدروس المتقنة.'
            })
          ])
        ])
      );
    }

    return out;
  }

  function stats(result) {
    return ui.el('div', { class: 'result-stats' }, [
      ui.el('div', { class: 'stat' }, [
        ui.el('span', { class: 'stat__value', text: U.toArabicDigits(result.correct) }),
        ui.el('span', { class: 'stat__label', text: 'إجابة صحيحة' })
      ]),
      ui.el('div', { class: 'stat' }, [
        ui.el('span', { class: 'stat__value', text: U.toArabicDigits(result.wrong) }),
        ui.el('span', { class: 'stat__label', text: 'تحتاج مراجعة' })
      ]),
      ui.el('div', { class: 'stat' }, [
        ui.el('span', { class: 'stat__value', text: U.toArabicDigits(result.percent) + '٪' }),
        ui.el('span', { class: 'stat__label', text: 'النسبة' })
      ]),
      ui.el('div', { class: 'stat' }, [
        ui.el('span', { class: 'stat__value', text: U.formatTime(result.durationSec) }),
        ui.el('span', { class: 'stat__label', text: 'مدة الجلسة' })
      ])
    ]);
  }

  function wrongCard(item, index) {
    var typeLabel = view.label(item.type);
    var meta = [];

    if (item.type === 'parse' && item.word) {
      meta.push(
        ui.el('p', { class: 'question-target question-target--parse' }, [
          ui.el('span', { class: 'question-target__label', text: 'الكلمة المطلوبة' }),
          ui.el('span', { class: 'question-target__word', dir: 'rtl', lang: 'ar', text: item.word })
        ])
      );
    } else if (item.type === 'correct' && item.wrong) {
      meta.push(
        ui.el('p', { class: 'question-target question-target--wrong' }, [
          ui.el('span', { class: 'question-target__label', text: 'موضع الخطأ' }),
          ui.el('span', { class: 'question-target__word', dir: 'rtl', lang: 'ar', text: item.wrong })
        ])
      );
    }

    return ui.card(
      {
        title: 'السؤال ' + U.toArabicDigits(index + 1),
        subtitle: typeLabel,
        className: 'review-card',
        icon: 'alert'
      },
      [
        item.passageText
          ? ui.el('p', { class: 'review-card__passage', dir: 'rtl', lang: 'ar', text: item.passageText })
          : null,
        meta.length ? ui.el('div', { class: 'review-card__meta' }, meta) : null,
        ui.el('p', { class: 'review-card__prompt', text: item.prompt }),
        ui.el('div', { class: 'review-answers' }, [
          ui.el('p', { class: 'review-answer review-answer--wrong' }, [
            ui.el('span', { class: 'review-answer__label', text: 'إجابتك:' }),
            ui.el('span', { class: 'review-answer__text', text: item.chosenText || '—' })
          ]),
          ui.el('p', { class: 'review-answer review-answer--right' }, [
            ui.el('span', { class: 'review-answer__label', text: 'الصحيحة:' }),
            ui.el('span', { class: 'review-answer__text', text: item.answerText })
          ])
        ]),
        ui.el('p', { class: 'review-card__explain', text: item.explain })
      ]
    );
  }

  /** دقة كل نوع سؤال — يُعرض عند تنوع الأنواع في الجلسة */
  function typeSection(result) {
    var rows = (result.byType || []).filter(function (row) {
      return row && row.total > 0;
    });
    if (rows.length < 2) return null;

    var section = ui.el('section', { class: 'lesson-section', 'aria-labelledby': 'types-title' }, [
      ui.el('div', { class: 'lesson-section__head' }, [
        ui.el('h2', {
          class: 'lesson-section__title',
          id: 'types-title',
          text: 'دقتك حسب نوع السؤال'
        }),
        ui.el('p', {
          class: 'lesson-section__hint',
          text: 'كل نوع يقيس مهارة مختلفة؛ ابدأ بما نسبتك فيه أقل.'
        })
      ])
    ]);

    var list = ui.el('div', { class: 'type-rows' });
    rows.forEach(function (row) {
      list.appendChild(
        ui.el('div', { class: 'type-row' }, [
          ui.el('div', { class: 'type-row__head' }, [
            ui.el('span', { class: 'type-row__name', text: view.label(row.type) }),
            ui.el('span', {
              class: 'type-row__meta',
              text:
                U.toArabicDigits(row.correct) +
                ' من ' +
                U.toArabicDigits(row.total) +
                ' · ' +
                U.toArabicDigits(row.percent) +
                '٪'
            })
          ]),
          ui.progressBar(row.percent, {
            label: 'دقة ' + view.label(row.type)
          })
        ])
      );
    });
    section.appendChild(list);
    return section;
  }

  function review(result) {
    var isExam = result.mode === 'exam';
    var section = ui.el('section', { class: 'lesson-section', 'aria-labelledby': 'review-title' }, [
      ui.el('div', { class: 'lesson-section__head' }, [
        ui.el('h2', {
          class: 'lesson-section__title',
          id: 'review-title',
          text: isExam ? 'مراجعة الاختبار' : 'مراجعة الأخطاء'
        }),
        ui.el('p', {
          class: 'lesson-section__hint',
          text: result.wrong
            ? isExam
              ? result.kind === 'quick'
                ? 'راجع كل سؤال أخطأت فيه مع الإجابة الصحيحة والتفسير؛ التدريب السريع لا يُضيف إلى أخطائي.'
                : 'راجع كل سؤال أخطأت فيه أو تركته دون إجابة، مع الإجابة الصحيحة والتفسير.'
              : 'راجع كل خطأ مع إجابتك، والصحيحة، والتفسير. حُفظت هذه الأسئلة في «أخطائي».'
            : 'لا أخطاء في هذه الجلسة، وهذا أفضل ما يمكن.'
        })
      ])
    ]);

    if (!result.wrongItems || !result.wrongItems.length) {
      section.appendChild(
        ui.el('div', { class: 'empty-state' }, [
          ui.el('span', { class: 'empty-state__icon' }, [ui.icon('check', { size: 28 })]),
          ui.el('h3', { class: 'empty-state__title', text: 'كل الإجابات صحيحة' }),
          ui.el('p', { class: 'empty-state__text', text: 'واصل إلى المستوى التالي أو أعد الجلسة لتثبيت القاعدة.' })
        ])
      );
      return section;
    }

    result.wrongItems.forEach(function (item, index) {
      section.appendChild(wrongCard(item, index));
    });
    return section;
  }

  function actions(result) {
    var wrap = ui.el('div', { class: 'result-actions' });

    if (result.mode === 'exam') {
      if (result.kind === 'level') {
        if (result.nextLevel) {
          wrap.appendChild(
            ui.el(
              'a',
              {
                class: 'btn btn--primary btn--lg',
                href: '#/practice/' + result.lessonId + '/' + result.nextLevel
              },
              [
                ui.icon('play', { size: 18 }),
                'ابدأ المستوى ' + U.toArabicDigits(result.nextLevel)
              ]
            )
          );
        }
        wrap.appendChild(
          ui.el(
            'a',
            {
              class: 'btn btn--ghost btn--lg',
              href: '#/exam/level/' + result.lessonId + '/' + result.level
            },
            [ui.icon('refresh', { size: 18 }), 'أعد اختبار المستوى']
          )
        );
        wrap.appendChild(
          ui.el('a', {
            class: 'btn btn--ghost btn--lg',
            href: '#/lesson/' + result.lessonId + '/levels',
            text: 'كل المستويات'
          })
        );
      } else if (result.kind === 'lesson') {
        wrap.appendChild(
          ui.el(
            'a',
            { class: 'btn btn--primary btn--lg', href: '#/exam/lesson/' + result.lessonId },
            [ui.icon('refresh', { size: 18 }), 'أعد اختبار الدرس']
          )
        );
        wrap.appendChild(
          ui.el('a', {
            class: 'btn btn--ghost btn--lg',
            href: '#/lesson/' + result.lessonId + '/levels',
            text: 'مستويات الدرس'
          })
        );
        wrap.appendChild(
          ui.el('a', {
            class: 'btn btn--ghost btn--lg',
            href: '#/lesson/' + result.lessonId,
            text: 'صفحة الدرس'
          })
        );
      } else if (result.kind === 'section') {
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/exam/section' }, [
            ui.icon('refresh', { size: 18 }),
            'اختبار قسم آخر'
          ])
        );
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/exam' }, [
            ui.icon('exam', { size: 18 }),
            'مركز الاختبارات'
          ])
        );
      } else if (result.kind === 'final') {
        if (result.certificate) {
          wrap.appendChild(
            ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/final' }, [
              ui.icon('download', { size: 18 }),
              'اعرض الشهادة واطبعها'
            ])
          );
        }
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/final' }, [
            ui.icon('refresh', { size: 18 }),
            result.certificate ? 'المحاكاة النهائية' : 'أعد المحاكاة'
          ])
        );
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/dashboard' }, [
            ui.icon('chart', { size: 18 }),
            'لوحة التقدم'
          ])
        );
      } else if (result.kind === 'daily') {
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/exam' }, [
            ui.icon('exam', { size: 18 }),
            'مركز الاختبارات'
          ])
        );
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/dashboard' }, [
            ui.icon('chart', { size: 18 }),
            'لوحة التقدم'
          ])
        );
      } else if (result.kind === 'quick') {
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/exam/quick' }, [
            ui.icon('play', { size: 18 }),
            'تدريب سريع آخر'
          ])
        );
        wrap.appendChild(
          ui.el('a', {
            class: 'btn btn--ghost btn--lg',
            href: '#/lesson/' + result.lessonId + '/levels',
            text: 'مستويات الدرس'
          })
        );
      } else {
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/exam/mixed' }, [
            ui.icon('refresh', { size: 18 }),
            'اختبار مختلط جديد'
          ])
        );
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/exam' }, [
            ui.icon('exam', { size: 18 }),
            'مركز الاختبارات'
          ])
        );
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/dashboard' }, [
            ui.icon('chart', { size: 18 }),
            'لوحة التقدم'
          ])
        );
      }

      if (result.wrong && result.mistakesRecorded) {
        wrap.appendChild(
          ui.el('a', { class: 'btn btn--soft btn--lg', href: '#/mistakes' }, [
            ui.icon('alert', { size: 18 }),
            'راجع أخطائي'
          ])
        );
      }
      return wrap;
    }

    if (result.mode === 'review') {
      var remaining = progress.mistakeCount(N.store.get());
      wrap.appendChild(
        ui.el(
          'a',
          {
            class: 'btn ' + (remaining ? 'btn--primary' : 'btn--ghost') + ' btn--lg',
            href: remaining ? '#/review' : '#/mistakes'
          },
          [
            ui.icon(remaining ? 'refresh' : 'check', { size: 18 }),
            remaining
              ? 'راجع بقية الأخطاء (' + U.toArabicDigits(remaining) + ')'
              : 'لا أخطاء متبقية'
          ]
        )
      );
      wrap.appendChild(
        ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/mistakes' }, [
          ui.icon('alert', { size: 18 }),
          'كل الأخطاء'
        ])
      );
      wrap.appendChild(
        ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/' }, [
          ui.icon('home', { size: 18 }),
          'الرئيسية'
        ])
      );
      return wrap;
    }

    var retry = '#/practice/' + result.lessonId + '/' + result.level;

    if (result.nextLevel && !result.nextGate) {
      wrap.appendChild(
        ui.el('a', { class: 'btn btn--primary btn--lg', href: '#/practice/' + result.lessonId + '/' + result.nextLevel }, [
          ui.icon('play', { size: 18 }),
          'ابدأ المستوى ' + U.toArabicDigits(result.nextLevel)
        ])
      );
      wrap.appendChild(
        ui.el('a', { class: 'btn btn--ghost btn--lg', href: retry }, [
          ui.icon('refresh', { size: 18 }),
          'أعد هذا المستوى'
        ])
      );
    } else {
      wrap.appendChild(
        ui.el('a', { class: 'btn btn--primary btn--lg', href: retry }, [
          ui.icon('refresh', { size: 18 }),
          'أعد المحاولة'
        ])
      );
    }

    wrap.appendChild(
      ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/lesson/' + result.lessonId + '/levels' }, [
        ui.icon('target', { size: 18 }),
        'كل المستويات'
      ])
    );
    wrap.appendChild(
      ui.el('a', { class: 'btn btn--ghost btn--lg', href: '#/lesson/' + result.lessonId }, [
        ui.icon('book', { size: 18 }),
        'صفحة الدرس'
      ])
    );

    if (result.wrong) {
      wrap.appendChild(
        ui.el('a', { class: 'btn btn--soft btn--lg', href: '#/mistakes' }, [
          ui.icon('alert', { size: 18 }),
          'راجع أخطائي'
        ])
      );
    }

    return wrap;
  }

  /** توزيع صعوبة أسئلة الاختبار (٣٠/٤٠/٣٠) */
  function difficultySection(result) {
    if (result.mode !== 'exam') return null;
    var dist = result.byDifficulty;
    if (!dist) return null;
    var total = (Number(dist.easy) || 0) + (Number(dist.medium) || 0) + (Number(dist.hard) || 0);
    if (!total) return null;

    var wrap = ui.el('section', { class: 'lesson-section', 'aria-labelledby': 'difficulty-title' }, [
      ui.el('div', { class: 'lesson-section__head' }, [
        ui.el('h2', {
          class: 'lesson-section__title',
          id: 'difficulty-title',
          text: 'توزيع صعوبة الأسئلة'
        }),
        ui.el('p', {
          class: 'lesson-section__hint',
          text: 'يوازن المحرك بين السهل والمتوسط والصعب بنسبة ٣٠/٤٠/٣٠ قدر ما يتيح البنك.'
        })
      ])
    ]);

    var rows = ui.el('div', { class: 'difficulty-rows' });
    [
      ['easy', 'سهل', 'المستويات ١–٢'],
      ['medium', 'متوسط', 'المستويات ٣–٤'],
      ['hard', 'صعب', 'المستويات ٥–٧']
    ].forEach(function (row) {
      var count = Number(dist[row[0]]) || 0;
      rows.appendChild(
        ui.el('div', { class: 'difficulty-row' }, [
          ui.el('span', { class: 'difficulty-row__name', text: row[1] }),
          ui.el('span', { class: 'difficulty-row__hint', text: row[2] }),
          ui.el('span', {
            class: 'difficulty-row__count',
            text: U.toArabicDigits(count) + ' من ' + U.toArabicDigits(total)
          }),
          ui.progressBar(U.percent(count, total), { size: 'sm', label: 'نسبة ' + row[1] })
        ])
      );
    });
    wrap.appendChild(rows);
    return wrap;
  }

  function build(result) {
    var root = ui.el('div', { class: 'stack result' });
    root.appendChild(hero(result));

    banners(result).forEach(function (banner) {
      root.appendChild(banner);
    });

    root.appendChild(stats(result));

    var types = typeSection(result);
    if (types) root.appendChild(types);

    var difficulty = difficultySection(result);
    if (difficulty) root.appendChild(difficulty);

    if (result.mode === 'practice' && result.lessonTitle) {
      root.appendChild(
        ui.el('p', { class: 'text-sm text-muted text-center', text: 'الدرس: ' + result.lessonTitle })
      );
    }

    root.appendChild(review(result));
    root.appendChild(actions(result));
    return root;
  }

  function render() {
    var result = N.session.last();

    // توافق مع نتيجة مختلطة محفوظة قبل الحزمة ٥
    if (result && result.mode === 'exam') {
      if (!result.kind) result.kind = 'mixed';
      if (result.mistakesRecorded == null) {
        result.mistakesRecorded =
          result.kind === 'level' ||
          result.kind === 'lesson' ||
          result.kind === 'section' ||
          result.kind === 'mixed';
      }
      if (result.recorded == null) {
        result.recorded = result.kind !== 'quick' && result.kind !== 'daily';
      }
    }

    if (!result || !result.total) {
      return ui.comingSoon({
        icon: 'trophy',
        title: 'لا توجد نتيجة بعد',
        text: 'ابدأ جلسة تدريب من أحد المستويات، وستظهر نتيجتها هنا مع مراجعة الأخطاء.',
        backLabel: 'العودة إلى الرئيسية'
      });
    }

    return build(result);
  }

  N.screens = N.screens || {};
  N.screens.result = { render: render };
})(window.Nahw = window.Nahw || {});
