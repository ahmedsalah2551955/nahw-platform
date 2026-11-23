/* ==========================================================================
   question-view.js — عرض أنواع الأسئلة الستة
   الحزمة ٤: مكان واحد لوصف النوع وعرض القطعة والسؤال وتلوين الإجابة،
   يستخدمه التدريب والمراجعة والاختبار حتى تتشابه الأنواع الستة في كل شاشة:
   mcq · tap · fill · transform · parse · correct
   ========================================================================== */
(function (N) {
  'use strict';

  var ui = N.ui;
  var U = N.utils;

  var OPTION_KEYS = ['أ', 'ب', 'ج', 'د', 'هـ', 'و'];

  var TYPES = {
    mcq: {
      label: 'اختيار من متعدد',
      hint: '',
      icon: 'check',
      choice: true,
      sentence: false
    },
    tap: {
      label: 'اضغط على الكلمة',
      hint: 'الكلمة المطلوبة موجودة مرة واحدة في القطعة، بعد تجريد التشكيل والترقيم.',
      icon: 'target',
      choice: false,
      sentence: false
    },
    fill: {
      label: 'أكمل الفراغ',
      hint: 'اختر الكلمة التي يستقيم بها معنى الجملة في موضع الفراغ.',
      icon: 'sparkles',
      choice: true,
      sentence: false
    },
    transform: {
      label: 'تحويل',
      hint: 'قارن الخيارات بالجملة الأصلية، واختر الصيغة الصحيحة بعد التحويل.',
      icon: 'refresh',
      choice: true,
      sentence: true
    },
    parse: {
      label: 'إعراب كلمة',
      hint: 'اختر الإعراب الصحيح للكلمة المميّزة في القطعة.',
      icon: 'book',
      choice: true,
      sentence: false
    },
    correct: {
      label: 'تصحيح خطأ',
      hint: 'الكلمة التي وقع فيها الخطأ مميّزة في القطعة؛ اختر تصحيحها الصحيح.',
      icon: 'alert',
      choice: true,
      sentence: true
    }
  };

  var BLANK_RE = /_{2,}/;

  function info(type) {
    return TYPES[type] || TYPES.mcq;
  }

  function label(type) {
    return info(type).label;
  }

  function isChoice(type) {
    return info(type).choice;
  }

  function optionKeys() {
    return OPTION_KEYS.slice();
  }

  function hasBlank(text) {
    return BLANK_RE.test(String(text == null ? '' : text));
  }

  /** جملة الفراغ بعد ملئه بالإجابة — تُعرض في التغذية الراجعة */
  function filledPrompt(item, value) {
    var prompt = String((item && item.prompt) || '');
    if (!hasBlank(prompt)) return '';
    var text = value == null || value === '' ? '…' : String(value);
    return prompt.replace(BLANK_RE, '«' + text + '»');
  }

  /** يبني نصًا فيه الكلمة المميّزة داخل وسم mark */
  function focusText(text, word, className) {
    var source = String(text == null ? '' : text);
    var target = N.session.normalizeToken(word);
    var fragment = document.createDocumentFragment();
    if (!target) {
      fragment.appendChild(document.createTextNode(source));
      return fragment;
    }

    source.split(/(\s+)/).forEach(function (part) {
      if (!part) return;
      if (/^\s+$/.test(part)) {
        fragment.appendChild(document.createTextNode(part));
        return;
      }
      if (N.session.tokensMatch(N.session.normalizeToken(part), target)) {
        fragment.appendChild(ui.el('mark', { class: 'focus-word ' + className }, [part]));
        return;
      }
      fragment.appendChild(document.createTextNode(part));
    });
    return fragment;
  }

  function targetRow(labelText, word, tone) {
    return ui.el('p', { class: 'question-target question-target--' + tone }, [
      ui.el('span', { class: 'question-target__label', text: labelText }),
      ui.el('span', { class: 'question-target__word', dir: 'rtl', lang: 'ar', text: String(word) })
    ]);
  }

  /**
   * يرسم بطاقة القطعة.
   * options: { onChoose(word), showHint }
   */
  function renderPassage(card, item, options) {
    var opts = options || {};
    ui.clear(card);

    card.appendChild(
      ui.el('div', { class: 'practice-passage__head' }, [
        ui.el('span', {
          class: 'chip chip--muted',
          text: 'القطعة ' + U.toArabicDigits((item.passageIndex || 0) + 1)
        }),
        item.source ? ui.el('span', { class: 'chip', text: item.source }) : null
      ])
    );

    if (item.type === 'tap') {
      if (opts.showHint !== false) {
        card.appendChild(
          ui.el('p', {
            class: 'practice-passage__hint',
            text: 'اضغط على الكلمة المطلوبة داخل القطعة.'
          })
        );
      }
      var line = ui.el('p', { class: 'practice-passage__text practice-passage__text--tap' });
      (item.tokens || []).forEach(function (token, index) {
        if (index > 0) line.appendChild(document.createTextNode(' '));
        if (!token.clickable) {
          line.appendChild(document.createTextNode(token.text));
          return;
        }
        line.appendChild(
          ui.el(
            'button',
            {
              type: 'button',
              class: 'tap-word',
              'aria-pressed': 'false',
              dataset: { word: token.text },
              onclick: function () {
                if (opts.onChoose) opts.onChoose(token.text);
              }
            },
            [token.text]
          )
        );
      });
      card.appendChild(line);
      card.appendChild(
        ui.el('p', {
          class: 'practice-passage__source',
          text: 'القطعة كاملة مشكولة؛ التشكيل يساعدك على ضبط آخر الكلمة.'
        })
      );
      return;
    }

    var paragraph = ui.el('p', { class: 'practice-passage__text', dir: 'rtl', lang: 'ar' });
    var focus = '';
    var focusClass = '';
    if (item.type === 'parse') {
      focus = item.word || '';
      focusClass = 'focus-word--parse';
    } else if (item.type === 'correct') {
      focus = item.wrong || '';
      focusClass = 'focus-word--wrong';
    }

    if (focus) {
      paragraph.appendChild(focusText(item.passageText, focus, focusClass));
    } else {
      paragraph.textContent = item.passageText;
    }
    card.appendChild(paragraph);

    if (focus) {
      card.appendChild(
        ui.el('p', {
          class: 'practice-passage__source',
          text:
            item.type === 'parse'
              ? 'الكلمة المميّزة هي موضع السؤال.'
              : 'الكلمة المميّزة عليها الخطأ المطلوب تصحيحه.'
        })
      );
    }
  }

  /**
   * يرسم بطاقة السؤال (النص والخيارات).
   * options: { onChoose(value), position: { index, total }, showHint }
   */
  function renderQuestion(card, item, options) {
    var opts = options || {};
    var meta = info(item.type);
    ui.clear(card);

    var position = opts.position || {
      index: (item.questionInPassage || 0) + 1,
      total: item.passageQuestions || 1
    };

    card.appendChild(
      ui.el('p', { class: 'practice-question__eyebrow' }, [
        ui.el('span', {
          text:
            'السؤال ' +
            U.toArabicDigits(position.index) +
            ' من ' +
            U.toArabicDigits(position.total)
        }),
        ui.el('span', {
          class: 'practice-question__type',
          dataset: { type: String(item.type) },
          text: meta.label
        })
      ])
    );

    if (item.type === 'parse' && item.word) {
      card.appendChild(targetRow('الكلمة المطلوبة', item.word, 'parse'));
    } else if (item.type === 'correct' && item.wrong) {
      card.appendChild(targetRow('موضع الخطأ', item.wrong, 'wrong'));
    }

    var prompt = ui.el('h2', { class: 'practice-question__prompt', tabindex: '-1' });
    if (item.type === 'fill' && hasBlank(item.prompt)) {
      item.prompt.split(/(_{2,})/).forEach(function (part) {
        if (!part) return;
        if (BLANK_RE.test(part)) {
          prompt.appendChild(ui.el('span', { class: 'practice-blank', 'aria-label': 'فراغ' }, ['…']));
          return;
        }
        prompt.appendChild(document.createTextNode(part));
      });
    } else {
      prompt.textContent = item.prompt;
    }
    card.appendChild(prompt);

    if (meta.hint && opts.showHint !== false) {
      card.appendChild(ui.el('p', { class: 'practice-question__hint', text: meta.hint }));
    }

    if (item.type === 'tap') return;

    var group = ui.el('div', {
      class: 'practice-options',
      role: 'group',
      'aria-label': 'الخيارات'
    });
    (item.options || []).forEach(function (option, index) {
      group.appendChild(
        ui.el(
          'button',
          {
            type: 'button',
            class: 'option' + (meta.sentence ? ' option--sentence' : ''),
            'aria-pressed': 'false',
            dataset: { index: String(index) },
            onclick: function () {
              if (opts.onChoose) opts.onChoose(index);
            }
          },
          [
            ui.el('span', { class: 'option__key', 'aria-hidden': 'true' }, [
              OPTION_KEYS[index] || U.toArabicDigits(index + 1)
            ]),
            ui.el('span', { class: 'option__text', text: option.text })
          ]
        )
      );
    });
    card.appendChild(group);
  }

  /**
   * يلوّن القطعة بعد الإجابة أو أثناء اختيار الاختبار.
   * state: { chosenText, reveal }
   */
  function markPassage(card, item, state) {
    var opts = state || {};
    var reveal = opts.reveal !== false;
    var words = card.querySelectorAll('.tap-word');
    var chosenToken = opts.chosenText ? N.session.normalizeToken(opts.chosenText) : '';
    var answerToken = item.answerText ? N.session.normalizeToken(item.answerText) : '';

    for (var index = 0; index < words.length; index += 1) {
      var word = words[index];
      var token = N.session.normalizeToken(word.dataset.word);
      var isAnswer = !!answerToken && N.session.tokensMatch(token, answerToken);
      var isChosen = !!chosenToken && N.session.tokensMatch(token, chosenToken);

      word.disabled = reveal;
      word.setAttribute('aria-pressed', isChosen ? 'true' : 'false');
      word.classList.remove('tap-word--correct', 'tap-word--wrong', 'tap-word--selected');

      if (reveal) {
        if (isAnswer) word.classList.add('tap-word--correct');
        else if (isChosen) word.classList.add('tap-word--wrong');
      } else if (isChosen) {
        word.classList.add('tap-word--selected');
      }
    }
  }

  /**
   * يلوّن الخيارات بعد الإجابة أو أثناء اختيار الاختبار.
   * state: { chosenIndex, reveal }
   */
  function markOptions(card, item, state) {
    var opts = state || {};
    var reveal = opts.reveal !== false;
    var buttons = card.querySelectorAll('.option');

    for (var index = 0; index < buttons.length; index += 1) {
      var button = buttons[index];
      var optionIndex = Number(button.dataset.index);
      var option = item.options && item.options[optionIndex];
      var isChosen = opts.chosenIndex != null && Number(opts.chosenIndex) === optionIndex;

      if (reveal) button.disabled = true;
      button.setAttribute('aria-pressed', isChosen ? 'true' : 'false');
      button.classList.remove('option--correct', 'option--wrong', 'option--selected');

      if (reveal) {
        if (option && option.correct) button.classList.add('option--correct');
        else if (isChosen) button.classList.add('option--wrong');
      } else if (isChosen) {
        button.classList.add('option--selected');
      }
    }
  }

  N.questionView = {
    TYPES: TYPES,
    OPTION_KEYS: OPTION_KEYS,
    info: info,
    label: label,
    isChoice: isChoice,
    optionKeys: optionKeys,
    hasBlank: hasBlank,
    filledPrompt: filledPrompt,
    focusText: focusText,
    renderPassage: renderPassage,
    renderQuestion: renderQuestion,
    markPassage: markPassage,
    markOptions: markOptions
  };
})(window.Nahw = window.Nahw || {});
