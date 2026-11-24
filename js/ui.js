/* ==========================================================================
   ui.js — مساعدات الواجهة والأيقونات والعناصر المشتركة
   ========================================================================== */
(function (N) {
  'use strict';

  var U = N.utils;

  /* ------------------------------- الأساس ------------------------------- */

  /**
   * إنشاء عنصر DOM.
   * el('div', { class: 'card', text: 'مرحبًا' }, [child])
   * خصائص مدعومة: class, text, html, dataset, style, on{Event}, الباقي كسمات.
   */
  function el(tag, attrs, children) {
    var node = document.createElement(tag || 'div');
    if (attrs && typeof attrs === 'object') {
      Object.keys(attrs).forEach(function (key) {
        var value = attrs[key];
        if (value == null || value === false) return;

        if (key === 'class' || key === 'className') {
          node.className = value;
        } else if (key === 'text') {
          node.textContent = String(value);
        } else if (key === 'html') {
          node.innerHTML = value;
        } else if (key === 'dataset') {
          Object.keys(value).forEach(function (dataKey) {
            node.dataset[dataKey] = String(value[dataKey]);
          });
        } else if (key === 'style' && typeof value === 'object') {
          Object.keys(value).forEach(function (styleKey) {
            node.style[styleKey] = value[styleKey];
          });
        } else if (key.indexOf('on') === 0 && typeof value === 'function') {
          node.addEventListener(key.slice(2).toLowerCase(), value);
        } else if (key === 'aria') {
          Object.keys(value).forEach(function (ariaKey) {
            node.setAttribute('aria-' + ariaKey, String(value[ariaKey]));
          });
        } else {
          node.setAttribute(key, value === true ? '' : String(value));
        }
      });
    }

    append(node, children);
    return node;
  }

  function append(parent, children) {
    if (children == null) return parent;
    if (Array.isArray(children)) {
      children.forEach(function (child) {
        append(parent, child);
      });
      return parent;
    }
    if (typeof children === 'string' || typeof children === 'number') {
      parent.appendChild(document.createTextNode(String(children)));
      return parent;
    }
    if (children instanceof Node) parent.appendChild(children);
    return parent;
  }

  function frag(children) {
    var f = document.createDocumentFragment();
    append(f, children);
    return f;
  }

  function clear(node) {
    while (node && node.firstChild) node.removeChild(node.firstChild);
    return node;
  }

  function iconBtn(label, iconName, onClick, extraClass) {
    return el(
      'button',
      {
        type: 'button',
        class: 'icon-btn' + (extraClass ? ' ' + extraClass : ''),
        'aria-label': label,
        title: label,
        onclick: onClick
      },
      [icon(iconName, { size: 20 })]
    );
  }

  /**
   * مجموعة أزرار لاختيار واحد.
   * segmented([{ value, label }], value, onSelect, label) → عنصر
   * وmarkSegmented(group, value) لتحديث الحالة بعد التغيير.
   */
  function segmented(options, value, onSelect, label) {
    var group = el('div', { class: 'segmented', role: 'group', 'aria-label': label || 'اختيار' });

    (options || []).forEach(function (option) {
      var button = el(
        'button',
        {
          type: 'button',
          class: 'segmented__btn',
          'aria-pressed': option.value === value ? 'true' : 'false',
          text: option.label,
          onclick: function () {
            if (typeof onSelect === 'function') onSelect(option.value, button);
          }
        },
        []
      );
      button.dataset.value = String(option.value);
      group.appendChild(button);
    });

    return group;
  }

  function markSegmented(group, value) {
    if (!group) return;
    var buttons = group.querySelectorAll('.segmented__btn');
    for (var i = 0; i < buttons.length; i += 1) {
      buttons[i].setAttribute(
        'aria-pressed',
        buttons[i].dataset.value === String(value) ? 'true' : 'false'
      );
    }
  }

  /* ------------------------------ الأيقونات ----------------------------- */

  var ICONS = {
    home: '<path d="M4 10.5 12 4l8 6.5"/><path d="M6 10.9V20h12v-9.1"/>',
    chart: '<path d="M4 19.5h16"/><path d="M7 19.5v-6M12 19.5V7M17 19.5v-9"/>',
    alert:
      '<path d="M12 4.5 2.8 20h18.4L12 4.5Z"/><path d="M12 10v4.2"/><circle cx="12" cy="17.2" r="0.9" fill="currentColor" stroke="none"/>',
    exam:
      '<path d="M5 4.5h9.5L19 9v10.5H5V4.5Z"/><path d="M14 4.8V9h4.2"/><path d="M8.2 13.2h7M8.2 16.4h4.4"/>',
    gear:
      '<circle cx="12" cy="12" r="3.1"/><path d="M19.3 14.6a1.5 1.5 0 0 0 .3 1.7l.1.1a1.8 1.8 0 1 1-2.6 2.6l-.1-.1a1.5 1.5 0 0 0-1.7-.3 1.5 1.5 0 0 0-.9 1.4v.3a1.8 1.8 0 1 1-3.6 0v-.2a1.5 1.5 0 0 0-1-1.4 1.5 1.5 0 0 0-1.7.3l-.1.1a1.8 1.8 0 1 1-2.6-2.6l.1-.1a1.5 1.5 0 0 0 .3-1.7 1.5 1.5 0 0 0-1.4-.9H3.5a1.8 1.8 0 1 1 0-3.6h.2a1.5 1.5 0 0 0 1.4-1 1.5 1.5 0 0 0-.3-1.7l-.1-.1A1.8 1.8 0 1 1 7.3 4.6l.1.1a1.5 1.5 0 0 0 1.7.3H9.2a1.5 1.5 0 0 0 .9-1.4V3.5a1.8 1.8 0 1 1 3.6 0v.2a1.5 1.5 0 0 0 .9 1.4 1.5 1.5 0 0 0 1.7-.3l.1-.1a1.8 1.8 0 1 1 2.6 2.6l-.1.1a1.5 1.5 0 0 0-.3 1.7v.1a1.5 1.5 0 0 0 1.4.9h.3a1.8 1.8 0 1 1 0 3.6h-.2a1.5 1.5 0 0 0-1.4.9Z"/>',
    sun:
      '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.2M12 19.2v2.2M4.2 12H2M22 12h-2.2M6.4 6.4 4.8 4.8M19.2 19.2l-1.6-1.6M17.6 6.4l1.6-1.6M4.8 19.2l1.6-1.6"/>',
    moon: '<path d="M20 14.2A8.2 8.2 0 0 1 9.8 4a8.4 8.4 0 1 0 10.2 10.2Z"/>',
    book:
      '<path d="M4 5.2c2.7-1 5.4-1 8 .6 2.6-1.6 5.3-1.6 8-.6v13c-2.7-1-5.4-1-8 .6-2.6-1.6-5.3-1.6-8-.6v-13Z"/><path d="M12 5.8v13"/>',
    star:
      '<path d="m12 3.6 2.6 5.3 5.8.8-4.2 4.1 1 5.8-5.2-2.8-5.2 2.8 1-5.8L3.6 9.7l5.8-.8L12 3.6Z"/>',
    lock:
      '<rect x="5" y="10.5" width="14" height="9.5" rx="2.2"/><path d="M8.2 10.5V8a3.8 3.8 0 0 1 7.6 0v2.5"/>',
    check: '<path d="m5 12.8 4.6 4.6L19 7.4"/>',
    arrow: '<path d="M20 12H4"/><path d="m10 6-6 6 6 6"/>',
    sparkles:
      '<path d="m12 4 1.7 4.6L18 10.3l-4.3 1.7L12 16.6l-1.7-4.6L6 10.3l4.3-1.7L12 4Z"/><path d="M18.5 15.5l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8.8-2Z"/>',
    target:
      '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/>',
    clock: '<circle cx="12" cy="12" r="8.2"/><path d="M12 7.6V12l3 2"/>',
    flame:
      '<path d="M12 3.5c3.2 3 5 5.6 5 8.6a5 5 0 0 1-10 0c0-1.6.6-3 1.7-4.4.3 1.6 1 2.6 2 3 0-2.6.4-4.8 1.3-7.2Z"/>',
    play: '<path d="M7.5 5.5v13l10-6.5-10-6.5Z"/>',
    refresh:
      '<path d="M19.5 12a7.5 7.5 0 1 1-2.3-5.4"/><path d="M19.8 4.5v4.2h-4.2"/>',
    close: '<path d="M6 6l12 12M18 6 6 18"/>',
    download: '<path d="M12 4v10.5"/><path d="m7.5 10.8 4.5 4.5 4.5-4.5"/><path d="M5 19.5h14"/>',
    chevron: '<path d="m14.5 6-6 6 6 6"/>',
    trophy:
      '<path d="M8 4.5h8v4.2a4 4 0 0 1-8 0V4.5Z"/><path d="M8 5.6H5.6v1.6A3 3 0 0 0 8.5 10"/><path d="M16 5.6h2.4v1.6a3 3 0 0 1-2.9 2.9"/><path d="M12 12.8v3.6M8.8 19.5h6.4M10 19.5l.5-3.1h3l.5 3.1"/>'
  };

  function icon(name, options) {
    var opts = options || {};
    var size = opts.size || 22;
    var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('width', String(size));
    svg.setAttribute('height', String(size));
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', String(opts.strokeWidth || 1.8));
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    if (opts.class) svg.setAttribute('class', opts.class);
    svg.innerHTML = ICONS[name] || ICONS.book;
    return svg;
  }

  function iconMark(name, className, size) {
    return el('span', { class: className || '', 'aria-hidden': 'true' }, [
      icon(name, { size: size || 22 })
    ]);
  }

  /* -------------------------------- الثيم ------------------------------- */

  var THEMES = ['light', 'dark', 'system'];
  var mediaQuery =
    window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)');

  function resolveTheme(preference) {
    var pref = THEMES.indexOf(preference) >= 0 ? preference : 'system';
    if (pref === 'system') return mediaQuery && mediaQuery.matches ? 'dark' : 'light';
    return pref;
  }

  function applyTheme(preference) {
    var resolved = resolveTheme(preference);
    document.documentElement.dataset.theme = resolved;
    var meta = document.querySelector('meta[name="theme-color"]:not([media])');
    if (meta) meta.setAttribute('content', resolved === 'dark' ? '#0b1512' : '#0f766e');

    var toggle = document.getElementById('theme-toggle');
    if (toggle) {
      var isDark = resolved === 'dark';
      toggle.setAttribute('aria-pressed', isDark ? 'true' : 'false');
      toggle.setAttribute('aria-label', isDark ? 'تفعيل الوضع النهاري' : 'تفعيل الوضع الليلي');
    }
    return resolved;
  }

  /* ------------------------- إمكانية الوصول ------------------------- */

  function applyA11y(settings) {
    var s = settings || {};
    var root = document.documentElement;
    var scale = ['large', 'xlarge'].indexOf(s.fontScale) >= 0 ? s.fontScale : 'normal';
    if (scale === 'normal') root.removeAttribute('data-font');
    else root.setAttribute('data-font', scale);
    if (s.highContrast === true) root.setAttribute('data-contrast', 'high');
    else root.removeAttribute('data-contrast');
  }

  function watchSystemTheme(onChange) {
    if (!mediaQuery || !mediaQuery.addEventListener) return function () {};
    var handler = function (event) {
      var state = N.store.get();
      if ((state.settings.theme || 'system') !== 'system') return;
      applyTheme('system');
      if (typeof onChange === 'function') onChange(event.matches ? 'dark' : 'light');
    };
    mediaQuery.addEventListener('change', handler);
    return function () {
      mediaQuery.removeEventListener('change', handler);
    };
  }

  /* ------------------------------ التنقل ------------------------------- */

  function setActiveNav(path) {
    var normalized = path.replace(/\/+$/, '') || '/';
    var links = document.querySelectorAll('[data-nav]');
    for (var i = 0; i < links.length; i += 1) {
      var target = links[i].dataset.nav;
      var isActive =
        target === normalized ||
        (target !== '/' && normalized.indexOf(target + '/') === 0) ||
        (target === '/' && normalized === '');
      if (isActive) {
        links[i].setAttribute('aria-current', 'page');
      } else {
        links[i].removeAttribute('aria-current');
      }
    }
  }

  /* ------------------------------ الإشعارات ----------------------------- */

  function toast(message, options) {
    var opts = options || {};
    var region = document.getElementById('toast-region');
    if (!region) return null;

    while (region.children.length >= 3) region.removeChild(region.firstChild);

    var node = el('div', {
      class: 'toast' + (opts.type ? ' toast--' + opts.type : ''),
      text: message,
      role: 'status'
    });
    region.appendChild(node);

    var duration = opts.duration == null ? 2800 : opts.duration;
    if (duration > 0) {
      setTimeout(function () {
        node.classList.add('toast--leaving');
        setTimeout(function () {
          if (node.parentNode) node.parentNode.removeChild(node);
        }, 220);
      }, duration);
    }
    return node;
  }

  function announce(message) {
    var region = document.getElementById('announcer');
    if (!region) return;
    region.textContent = '';
    window.setTimeout(function () {
      region.textContent = String(message == null ? '' : message);
    }, 30);
  }

  /* --------------------------- عناصر مشتركة --------------------------- */

  function progressBar(value, options) {
    var opts = options || {};
    var pct = U.clamp(Math.round(Number(value) || 0), 0, 100);
    var bar = el('div', {
      class: 'progress' + (opts.size ? ' progress--' + opts.size : ''),
      role: 'progressbar',
      'aria-valuemin': '0',
      'aria-valuemax': '100',
      'aria-valuenow': String(pct),
      'aria-label': opts.label || 'نسبة التقدم'
    });
    var fill = el('div', { class: 'progress__bar', style: { width: pct + '%' } });
    bar.appendChild(fill);
    return bar;
  }

  function statusChip(status) {
    var map = {
      mastered: 'chip--success',
      inProgress: 'chip--primary',
      available: 'chip--muted',
      unavailable: 'chip--warning'
    };
    var label = N.progress.statusLabel(status);
    return el('span', { class: 'chip ' + (map[status] || 'chip--muted') }, [
      el('span', { class: 'chip__dot' }),
      label
    ]);
  }

  /** شريط مقاطع المستويات (٧) يُظهر المستويات الناجحة */
  function levelMeter(levels) {
    var list = N.progress && N.progress.LEVELS ? N.progress.LEVELS : [1, 2, 3, 4, 5, 6, 7];
    var passed = (levels || []).filter(function (l) { return l.passed; }).length;
    var meter = el('div', {
      class: 'meter',
      role: 'img',
      'aria-label': 'المستويات المكتملة: ' + U.toArabicDigits(passed) + ' من ' + U.toArabicDigits(list.length)
    });
    list.forEach(function (level) {
      var found = (levels || []).filter(function (item) {
        return item.level === level;
      })[0];
      var seg = el('span', { class: 'meter__seg' });
      if (found && found.passed) seg.dataset.fill = String(level);
      meter.appendChild(seg);
    });
    return meter;
  }

  function emptyState(options) {
    var opts = options || {};
    var node = el('div', { class: 'empty-state' }, [
      el('span', { class: 'empty-state__icon' }, [icon(opts.icon || 'book', { size: 28 })])
    ]);
    if (opts.title) node.appendChild(el('h2', { class: 'empty-state__title', text: opts.title }));
    if (opts.text) node.appendChild(el('p', { class: 'empty-state__text', text: opts.text }));
    if (opts.action) {
      node.appendChild(
        el('a', { class: 'btn btn--primary', href: opts.action.href || '#/' }, [
          opts.action.label
        ])
      );
    }
    return node;
  }

  /** شاشة موحّدة للصفحات التي تُبنى في الحزم التالية */
  function comingSoon(options) {
    var opts = options || {};
    var section = el('section', { class: 'placeholder-screen' }, [
      el('span', { class: 'placeholder-screen__icon' }, [icon(opts.icon || 'sparkles', { size: 32 })]),
      el('h1', { class: 'placeholder-screen__title', text: opts.title || 'قيد الإنشاء' }),
      el('p', {
        class: 'placeholder-screen__text',
        text: opts.text || 'هذه الشاشة قيد الإنشاء، وستكون متاحة في التحديث القادم.'
      })
    ]);

    var actions = el('div', { class: 'placeholder-screen__actions' });
    if (opts.back !== false) {
      actions.appendChild(
        el('a', { class: 'btn btn--primary', href: opts.backHref || '#/' }, [
          icon('arrow', { size: 18 }),
          opts.backLabel || 'العودة إلى الرئيسية'
        ])
      );
    }
    if (opts.secondary) {
      actions.appendChild(
        el('a', { class: 'btn btn--ghost', href: opts.secondary.href }, [opts.secondary.label])
      );
    }
    section.appendChild(actions);
    return section;
  }

  function pageHead(options) {
    var opts = options || {};
    var head = el('header', { class: 'page-head' });
    if (opts.eyebrow) head.appendChild(el('p', { class: 'page-head__eyebrow', text: opts.eyebrow }));
    if (opts.title) head.appendChild(el('h1', { class: 'page-head__title', text: opts.title }));
    if (opts.subtitle) head.appendChild(el('p', { class: 'page-head__sub', text: opts.subtitle }));
    return head;
  }

  function card(options, children) {
    var opts = options || {};
    var node = el('section', { class: 'card' + (opts.className ? ' ' + opts.className : '') });
    if (opts.title) {
      var head = el('div', { class: 'card__head' });
      var titleWrap = el('div');
      var titleRow = el('h2', { class: 'card__title' }, [
        opts.icon ? iconMark(opts.icon, 'card__icon') : null,
        opts.title
      ]);
      titleWrap.appendChild(titleRow);
      if (opts.subtitle) {
        titleWrap.appendChild(el('p', { class: 'card__subtitle', text: opts.subtitle }));
      }
      head.appendChild(titleWrap);
      if (opts.action) head.appendChild(opts.action);
      node.appendChild(head);
    }
    append(node, children);
    return node;
  }

  N.ui = {
    el: el,
    frag: frag,
    clear: clear,
    append: append,
    icon: icon,
    iconMark: iconMark,
    iconBtn: iconBtn,
    segmented: segmented,
    markSegmented: markSegmented,
    toast: toast,
    announce: announce,
    applyTheme: applyTheme,
    applyA11y: applyA11y,
    resolveTheme: resolveTheme,
    watchSystemTheme: watchSystemTheme,
    setActiveNav: setActiveNav,
    progressBar: progressBar,
    statusChip: statusChip,
    levelMeter: levelMeter,
    emptyState: emptyState,
    comingSoon: comingSoon,
    pageHead: pageHead,
    card: card
  };
})(window.Nahw = window.Nahw || {});
