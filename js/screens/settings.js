/* ==========================================================================
   screens/settings.js — الإعدادات
   الوضع، حجم جلسة التدريب، إعدادات الاختبار الافتراضية، فتح كل المستويات،
   تثبيت التطبيق، مسح التقدم، ومعلومات البناء والخطوط.
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;
  var ui = N.ui;
  var store = N.store;

  var THEME_OPTIONS = [
    { value: 'light', label: 'نهاري' },
    { value: 'dark', label: 'ليلي' },
    { value: 'system', label: 'حسب النظام' }
  ];
  var FONT_OPTIONS = [
    { value: 'normal', label: 'عادي' },
    { value: 'large', label: 'كبير' },
    { value: 'xlarge', label: 'كبير جدًا' }
  ];
  var CONTRAST_OPTIONS = [
    { value: 'normal', label: 'عادي' },
    { value: 'high', label: 'تباين عالٍ' }
  ];
  var SIZE_OPTIONS = [3, 5, 10];
  var COUNT_OPTIONS = [10, 20, 30];
  var TIMER_OPTIONS = [0, 10, 20, 30];

  var deferredPrompt = null;
  var justInstalled = false;

  window.addEventListener('beforeinstallprompt', function (event) {
    event.preventDefault();
    deferredPrompt = event;
  });

  window.addEventListener('appinstalled', function () {
    deferredPrompt = null;
    justInstalled = true;
  });

  function isStandalone() {
    if (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) return true;
    return !!window.navigator.standalone;
  }

  function row(title, hint, control) {
    var wrap = ui.el('div', { class: 'settings-row' });
    var text = ui.el('div', { class: 'settings-row__text' }, [
      ui.el('h3', { class: 'settings-row__title', text: title })
    ]);
    if (hint) text.appendChild(ui.el('p', { class: 'settings-row__hint', text: hint }));
    wrap.appendChild(text);
    wrap.appendChild(ui.el('div', { class: 'settings-row__control' }, [control]));
    return wrap;
  }

  /* -------------------------------- المظهر -------------------------------- */

  function accessibilityCard(state) {
    var fontGroup;
    var contrastGroup;
    var fontNow = FONT_OPTIONS.some(function (o) { return o.value === state.settings.fontScale; })
      ? state.settings.fontScale
      : 'normal';
    var contrastNow = state.settings.highContrast === true ? 'high' : 'normal';

    fontGroup = ui.segmented(
      FONT_OPTIONS,
      fontNow,
      function (value) {
        store.setSetting('fontScale', value);
        ui.applyA11y(store.get().settings);
        ui.markSegmented(fontGroup, value);
        ui.announce('حجم الخط تغيّر');
      },
      'حجم الخط'
    );

    contrastGroup = ui.segmented(
      CONTRAST_OPTIONS,
      contrastNow,
      function (value) {
        store.setSetting('highContrast', value === 'high');
        ui.applyA11y(store.get().settings);
        ui.markSegmented(contrastGroup, value);
        ui.announce(value === 'high' ? 'تم تفعيل التباين العالي' : 'تم إيقاف التباين العالي');
      },
      'التباين'
    );

    return ui.card(
      {
        title: 'سهولة القراءة',
        subtitle: 'كبّر الخط أو زد وضوح الألوان. يُحفظ اختيارك على هذا الجهاز.',
        icon: 'sun'
      },
      [
        ui.el('p', { class: 'text-sm', text: 'حجم الخط' }),
        fontGroup,
        ui.el('p', { class: 'text-sm', text: 'التباين' }),
        contrastGroup
      ]
    );
  }

  function themeCard(state) {
    var group;
    var current = THEME_OPTIONS.some(function (option) {
      return option.value === state.settings.theme;
    })
      ? state.settings.theme
      : 'system';

    group = ui.segmented(
      THEME_OPTIONS,
      current,
      function (value) {
        store.setSetting('theme', value);
        ui.applyTheme(value);
        ui.markSegmented(group, value);
        var label = THEME_OPTIONS.filter(function (option) {
          return option.value === value;
        })[0];
        ui.announce('الوضع: ' + (label ? label.label : value));
      },
      'وضع العرض'
    );

    // زر الترويسة يغيّر الوضع أيضًا، فنُبقي هذا الاختيار متزامنًا
    var unsubscribe = store.subscribe(function (state) {
      if (!group.isConnected) {
        unsubscribe();
        return;
      }
      ui.markSegmented(group, state.settings.theme || 'system');
    });

    return ui.card(
      {
        title: 'المظهر',
        subtitle: 'يُحفظ اختيارك على هذا الجهاز، وزر الترويسة يبدّل بين النهاري والليلي.',
        icon: 'sun'
      },
      [
        group,
        ui.el('p', {
          class: 'text-xs text-muted',
          text: '«حسب النظام» يتبع إعداد جهازك ويتغير تلقائيًا معه.'
        })
      ]
    );
  }

  /* ------------------------------- التدريب ------------------------------- */

  function practiceCard(state) {
    var group = ui.segmented(
      SIZE_OPTIONS.map(function (value) {
        return { value: value, label: U.toArabicDigits(value) + ' قطع' };
      }),
      U.clamp(Number(state.settings.sessionSize) || 5, 1, 10),
      function (value) {
        store.setSetting('sessionSize', value);
        ui.markSegmented(group, value);
        ui.announce('حجم جلسة التدريب: ' + U.toArabicDigits(value) + ' قطع');
      },
      'حجم جلسة التدريب'
    );

    return ui.card(
      {
        title: 'التدريب',
        subtitle: 'عدد قطع كل جلسة تدريب أو مراجعة.',
        icon: 'target'
      },
      [
        group,
        ui.el('p', {
          class: 'text-xs text-muted',
          text: 'إذا قلّت القطع المتاحة عن العدد المختار تُستخدم القطع المتاحة فقط.'
        })
      ]
    );
  }

  /* ------------------------------- الاختبار ------------------------------- */

  function examCard(state) {
    var countGroup = ui.segmented(
      COUNT_OPTIONS.map(function (value) {
        return { value: value, label: U.toArabicDigits(value) + ' سؤالًا' };
      }),
      U.clamp(Number(state.settings.examCount) || 20, 5, 30),
      function (value) {
        store.setSetting('examCount', value);
        ui.markSegmented(countGroup, value);
        ui.announce('عدد أسئلة الاختبار الافتراضي: ' + U.toArabicDigits(value));
      },
      'عدد أسئلة الاختبار'
    );

    var timerGroup = ui.segmented(
      TIMER_OPTIONS.map(function (value) {
        return {
          value: value,
          label: value ? U.toArabicDigits(value) + ' دقيقة' : 'بدون'
        };
      }),
      U.clamp(Number(state.settings.defaultTimer) || 0, 0, 120),
      function (value) {
        store.setSetting('defaultTimer', value);
        ui.markSegmented(timerGroup, value);
        ui.announce(
          value
            ? 'المؤقت الافتراضي: ' + U.toArabicDigits(value) + ' دقيقة'
            : 'أُلغي المؤقت الافتراضي للاختبار'
        );
      },
      'المؤقت الافتراضي للاختبار'
    );

    return ui.card(
      {
        title: 'الاختبار المختلط',
        subtitle: 'القيم الافتراضية التي تُفتح بها شاشة الاختبار، ويمكن تغييرها لكل اختبار.',
        icon: 'exam'
      },
      [
        ui.el('div', { class: 'exam-field' }, [
          ui.el('span', { class: 'exam-field__label', text: 'عدد الأسئلة' }),
          countGroup
        ]),
        ui.el('div', { class: 'exam-field' }, [
          ui.el('span', { class: 'exam-field__label', text: 'المؤقت' }),
          timerGroup
        ])
      ]
    );
  }

  /* ------------------------------- المستويات ------------------------------ */

  function levelsCard(state) {
    var checked = !!state.settings.unlockAll;
    var note = ui.el('p', {
      class: 'text-xs text-muted',
      text: checked
        ? 'المستويات السبعة مفتوحة للدخول، لكن النجاح والنجوم والإتقان لا تُحتسب إلا لمن فتح بوابتها.'
        : 'المستويات تُفتح بالبوابات: النجاح في المستوى السابق، والمستوى ٧ يشترط ٦ بـ٧٥٪ و٥ بـ٨٠٪.'
    });

    var toggle = ui.el('button', {
      type: 'button',
      class: 'switch',
      role: 'switch',
      'aria-checked': checked ? 'true' : 'false',
      'aria-label': 'فتح كل المستويات',
      onclick: function () {
        var next = !(store.get().settings.unlockAll === true);
        store.setSetting('unlockAll', next);
        toggle.setAttribute('aria-checked', next ? 'true' : 'false');
        note.textContent = next
          ? 'المستويات السبعة مفتوحة للدخول، لكن النجاح والنجوم والإتقان لا تُحتسب إلا لمن فتح بوابتها.'
          : 'المستويات تُفتح بالبوابات: النجاح في المستوى السابق، والمستوى ٧ يشترط ٦ بـ٧٥٪ و٥ بـ٨٠٪.';
        ui.announce(next ? 'تم تفعيل فتح كل المستويات' : 'تم إغلاق فتح كل المستويات');
      }
    });

    return ui.card(
      {
        title: 'المستويات',
        subtitle: 'خيار مساعد للمراجعة الحرة.',
        icon: 'lock'
      },
      [row('فتح كل المستويات', null, toggle), note]
    );
  }

  /* ------------------------------- التطبيق ------------------------------- */

  function sequenceCard(state) {
    var checked = state.settings.sequenceLock === true;
    var note = ui.el('p', {
      class: 'text-xs text-muted',
      text: checked
        ? 'لن يُفتح درس إلا بعد إتقان الدرس الجاهز السابق. لا يفتحه «فتح كل المستويات»، ولا يؤثر على النتائج المحفوظة.'
        : 'كل الدروس الجاهزة متاحة بلا شرط تسلسلي (الافتراضي).'
    });

    var toggle = ui.el('button', {
      type: 'button',
      class: 'switch',
      role: 'switch',
      'aria-checked': checked ? 'true' : 'false',
      'aria-label': 'القفل التسلسلي بين الدروس',
      onclick: function () {
        var next = !(store.get().settings.sequenceLock === true);
        store.setSetting('sequenceLock', next);
        toggle.setAttribute('aria-checked', next ? 'true' : 'false');
        note.textContent = next
          ? 'لن يُفتح درس إلا بعد إتقان الدرس الجاهز السابق. لا يفتحه «فتح كل المستويات»، ولا يؤثر على النتائج المحفوظة.'
          : 'كل الدروس الجاهزة متاحة بلا شرط تسلسلي (الافتراضي).';
        ui.announce(next ? 'تم تفعيل القفل التسلسلي بين الدروس' : 'تم إيقاف القفل التسلسلي بين الدروس');
      }
    });

    return ui.card(
      {
        title: 'تسلسل الدروس',
        subtitle: 'خيار اختياري لمن يريد التقدم درسًا بعد درس.',
        icon: 'lock'
      },
      [row('القفل التسلسلي بين الدروس', null, toggle), note]
    );
  }

  function installControl() {
    if (isStandalone() || justInstalled) {
      return ui.el('span', { class: 'chip chip--success' }, [
        ui.icon('check', { size: 14 }),
        'مثبَّت'
      ]);
    }

    if (deferredPrompt) {
      return ui.el(
        'button',
        {
          type: 'button',
          class: 'btn btn--primary',
          onclick: function () {
            var event = deferredPrompt;
            if (!event) return;
            deferredPrompt = null;
            event.prompt();
            var choice = event.userChoice;
            if (choice && typeof choice.then === 'function') {
              choice
                .then(function (result) {
                  var accepted = result && result.outcome === 'accepted';
                  ui.toast(accepted ? 'تم تثبيت التطبيق.' : 'أُلغي التثبيت.', accepted ? { type: 'success' } : {});
                  N.router.navigate('/settings');
                })
                .catch(function () {
                  N.router.navigate('/settings');
                });
            }
          }
        },
        [ui.icon('download', { size: 18 }), 'ثبّت التطبيق']
      );
    }

    return ui.el('span', { class: 'chip chip--muted', text: 'غير متاح الآن' });
  }

  function appCard() {
    var persistent = store.isPersistent();

    return ui.card(
      {
        title: 'التطبيق والتخزين',
        subtitle: 'يعمل دون إنترنت بعد أول زيارة، ويحفظ تقدمك على هذا الجهاز فقط.',
        icon: 'download'
      },
      [
        row(
          'تثبيت التطبيق',
          isStandalone()
            ? 'المنصة تعمل الآن كتطبيق مثبَّت.'
            : 'التثبيت يحتاج فتح المنصة عبر HTTP/HTTPS (python3 serve.py) أو استضافة ثابتة.',
          installControl()
        ),
        ui.el('hr', { class: 'divider' }),
        row(
          'حفظ التقدم',
          persistent
            ? 'التقدم محفوظ محليًا في المتصفح (' + store.STORAGE_KEY + ').'
            : 'المتصفح يمنع الحفظ المحلي، ولن يبقى تقدمك بعد إغلاق الصفحة.',
          persistent
            ? ui.el('span', { class: 'chip chip--success' }, [ui.icon('check', { size: 14 }), 'محفوظ'])
            : ui.el('span', { class: 'chip chip--danger', text: 'غير محفوظ' })
        )
      ]
    );
  }

  /* --------------------------- نسخة احتياطية للتقدم --------------------------- */

  function backupCard() {
    var fileInput = ui.el('input', {
      type: 'file',
      accept: '.json,application/json',
      'aria-label': 'اختيار ملف التقدم'
    });

    fileInput.style.display = 'none';

    function pad(n) {
      return n < 10 ? '0' + n : String(n);
    }

    var exportButton = ui.el(
      'button',
      {
        type: 'button',
        class: 'btn btn--primary',
        onclick: function () {
          var d = new Date();
          var name = 'nahw-progress-' + d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + '.json';
          var blob = new Blob([store.exportJson()], { type: 'application/json' });
          var url = URL.createObjectURL(blob);
          var a = document.createElement('a');
          a.href = url;
          a.download = name;
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          setTimeout(function () {
            URL.revokeObjectURL(url);
          }, 1000);
          ui.toast('تم تصدير تقدمك.', { type: 'success' });
        }
      },
      [ui.icon('download', { size: 18 }), 'تصدير تقدمي']
    );

    var importButton = ui.el(
      'button',
      {
        type: 'button',
        class: 'btn btn--ghost',
        onclick: function () {
          fileInput.value = '';
          fileInput.click();
        }
      },
      [ui.icon('refresh', { size: 18 }), 'استيراد تقدمي']
    );

    fileInput.addEventListener('change', function () {
      var file = fileInput.files && fileInput.files[0];
      if (!file) return;
      if (!window.confirm('الاستيراد سيستبدل تقدمك الحالي بما في الملف. هل تريد المتابعة؟')) return;
      var reader = new FileReader();
      reader.onload = function () {
        var result = store.importJson(String(reader.result || ''));
        if (result.ok) {
          ui.toast('تم استيراد تقدمك.', { type: 'success' });
          N.router.navigate('/settings');
        } else {
          ui.toast(result.error, { type: 'danger' });
        }
      };
      reader.onerror = function () {
        ui.toast('تعذّرت قراءة الملف.', { type: 'danger' });
      };
      reader.readAsText(file);
    });

    return ui.card(
      {
        title: 'نسخة احتياطية للتقدم',
        subtitle: 'احفظ تقدمك في ملف، واسترجعه لو مسحت بيانات المتصفح أو غيّرت جهازك.',
        icon: 'download'
      },
      [
        ui.el('div', { class: 'row' }, [exportButton, importButton]),
        fileInput
      ]
    );
  }

  /* ------------------------------ مسح التقدم ------------------------------ */

  function resetCard() {
    var confirmHost = ui.el('div', { class: 'settings-confirm', 'aria-live': 'polite' });

    var openButton = ui.el(
      'button',
      {
        type: 'button',
        class: 'btn btn--danger',
        onclick: function () {
          ui.clear(confirmHost);
          var cancel = ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--ghost',
              onclick: function () {
                ui.clear(confirmHost);
                try {
                  openButton.focus({ preventScroll: true });
                } catch (e) {
                  openButton.focus();
                }
              }
            },
            ['إلغاء']
          );

          var confirm = ui.el(
            'button',
            {
              type: 'button',
              class: 'btn btn--danger',
              onclick: function () {
                store.resetProgress();
                ui.toast('تم مسح كل التقدم، وبقيت إعداداتك كما هي.', { type: 'success' });
                ui.announce('تم مسح كل التقدم');
                N.router.navigate('/settings');
              }
            },
            [ui.icon('alert', { size: 18 }), 'نعم، امسح التقدم']
          );

          confirmHost.appendChild(
            ui.el('div', { class: 'card settings-confirm__box' }, [
              ui.el('strong', { class: 'settings-confirm__title', text: 'مسح كل التقدم؟' }),
              ui.el('p', {
                class: 'text-sm',
                text:
                  'سيُحذف: أفضل النتائج، والنجوم، والأخطاء، والقطع المحلولة، والسلسلة، وسجل الاختبارات. ' +
                  'لن تُحذف إعداداتك.'
              }),
              ui.el('div', { class: 'row' }, [confirm, cancel])
            ])
          );

          try {
            confirm.focus({ preventScroll: true });
          } catch (e) {
            confirm.focus();
          }
        }
      },
      [ui.icon('refresh', { size: 18 }), 'مسح كل التقدم']
    );

    return ui.card(
      {
        title: 'مسح التقدم',
        subtitle: 'لا يمكن التراجع عن هذه الخطوة.',
        icon: 'alert'
      },
      [
        ui.el('div', { class: 'settings-reset' }, [
          ui.el('p', {
            class: 'text-sm text-muted',
            text: 'ابدأ من جديد مع الاحتفاظ بالوضع وحجم الجلسة وإعدادات الاختبار.'
          }),
          openButton
        ]),
        confirmHost
      ]
    );
  }

  /* ------------------------------ عن التطبيق ------------------------------ */

  function aboutCard(state) {
    var build = N.data.buildInfo();
    var lessonsInfo = ui.el('div', { class: 'about-list' });

    lessonsInfo.appendChild(
      ui.el('div', { class: 'about-row' }, [
        ui.el('span', { class: 'about-row__label', text: 'المنهج' }),
        ui.el('span', { class: 'about-row__value', text: '٥٣ درسًا في ٩ أقسام' })
      ])
    );

    lessonsInfo.appendChild(
      ui.el('div', { class: 'about-row' }, [
        ui.el('span', { class: 'about-row__label', text: 'الدروس الجاهزة' }),
        ui.el('span', {
          class: 'about-row__value',
          text: U.toArabicDigits(
            Array.isArray(build && build.readyLessons) ? build.readyLessons.length : 0
          )
        })
      ])
    );

    if (build) {
      lessonsInfo.appendChild(
        ui.el('div', { class: 'about-row' }, [
          ui.el('span', { class: 'about-row__label', text: 'آخر بناء للمحتوى' }),
          ui.el('span', {
            class: 'about-row__value',
            text: build.builtAt ? U.formatDate(build.builtAt) : '—'
          })
        ])
      );
      if (build.contentHash) {
        lessonsInfo.appendChild(
          ui.el('div', { class: 'about-row' }, [
            ui.el('span', { class: 'about-row__label', text: 'بصمة المحتوى' }),
            ui.el('span', {
              class: 'about-row__value about-row__value--mono',
              text: String(build.contentHash).slice(0, 10)
            })
          ])
        );
      }
    }

    lessonsInfo.appendChild(
      ui.el('div', { class: 'about-row' }, [
        ui.el('span', { class: 'about-row__label', text: 'مفتاح التخزين' }),
        ui.el('span', { class: 'about-row__value about-row__value--mono', text: store.STORAGE_KEY })
      ])
    );

    lessonsInfo.appendChild(
      ui.el('div', { class: 'about-row' }, [
        ui.el('span', { class: 'about-row__label', text: 'إصدار مخطط التخزين' }),
        ui.el('span', { class: 'about-row__value', text: U.toArabicDigits(state.version || 1) })
      ])
    );

    return ui.card(
      {
        title: 'عن التطبيق',
        subtitle: 'منصة النحو — الصف الثالث الإعدادي.',
        icon: 'book'
      },
      [
        lessonsInfo,
        ui.el('p', {
          class: 'text-xs text-muted',
          text:
            'الخطوط: Cairo للواجهة وAmiri للنصوص المشكولة، وتُضاف محليًا بترخيص SIL Open Font License. ' +
            'تعمل المنصة اليوم بخطوط النظام دون أي اتصال خارجي.'
        }),
        ui.el('p', {
          class: 'text-xs text-muted',
          text: 'كل المحتوى تعليمي أصلي، والتقدم يُحفظ على هذا الجهاز وحده.'
        })
      ]
    );
  }

  /* -------------------------------- البناء -------------------------------- */

  function render() {
    var state = store.get();

    var root = ui.el('div', { class: 'stack settings' });
    root.appendChild(
      ui.pageHead({
        eyebrow: 'تخصيص',
        title: 'الإعدادات',
        subtitle: 'المظهر، وجلسة التدريب، وإعدادات الاختبار، وفتح المستويات، وإدارة تقدمك.'
      })
    );

    root.appendChild(themeCard(state));
    root.appendChild(accessibilityCard(state));
    root.appendChild(practiceCard(state));
    root.appendChild(examCard(state));
    root.appendChild(levelsCard(state));
    root.appendChild(sequenceCard(state));
    root.appendChild(appCard());
    root.appendChild(backupCard());
    root.appendChild(resetCard());
    root.appendChild(aboutCard(state));

    root.appendChild(
      ui.el('div', { class: 'row row-between' }, [
        ui.el('a', { class: 'btn btn--ghost', href: '#/' }, [
          ui.icon('home', { size: 18 }),
          'العودة إلى الدروس'
        ]),
        ui.el('a', { class: 'btn btn--ghost', href: '#/dashboard' }, [
          ui.icon('chart', { size: 18 }),
          'لوحة التقدم'
        ])
      ])
    );

    return root;
  }

  N.screens = N.screens || {};
  N.screens.settings = { render: render };
})(window.Nahw = window.Nahw || {});

