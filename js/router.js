/* ==========================================================================
   router.js — موجّه Hash بسيط: #/lesson/2
   ========================================================================== */
(function (N) {
  'use strict';

  var routes = [];
  var mountEl = null;
  var notFoundHandler = null;
  var afterRender = null;
  var started = false;
  var current = null;

  function normalize(path) {
    var value = String(path || '/').trim();
    if (!value) return '/';
    if (value.charAt(0) !== '/') value = '/' + value;
    if (value.length > 1) value = value.replace(/\/+$/, '');
    return value || '/';
  }

  function compile(pattern) {
    var keys = [];
    var normalized = normalize(pattern);
    var source = normalized
      .split('/')
      .map(function (segment) {
        if (segment.charAt(0) === ':') {
          keys.push(segment.slice(1));
          return '([^/]+)';
        }
        return segment.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      })
      .join('/');
    return { regex: new RegExp('^' + source + '/?$'), keys: keys };
  }

  function register(pattern, handler, meta) {
    if (typeof handler !== 'function') return;
    var compiled = compile(pattern);
    routes.push({
      pattern: normalize(pattern),
      regex: compiled.regex,
      keys: compiled.keys,
      handler: handler,
      meta: meta || {}
    });
  }

  /** يقرأ المسار والاستعلام من عنوان الصفحة */
  function parseHash(hash) {
    var raw = String(hash || window.location.hash || '#/');
    if (raw.charAt(0) === '#') raw = raw.slice(1);
    var queryIndex = raw.indexOf('?');
    var path = queryIndex === -1 ? raw : raw.slice(0, queryIndex);
    var queryString = queryIndex === -1 ? '' : raw.slice(queryIndex + 1);
    var query = {};

    queryString.split('&').forEach(function (pair) {
      if (!pair) return;
      var eq = pair.indexOf('=');
      var key = eq === -1 ? pair : pair.slice(0, eq);
      var value = eq === -1 ? '' : pair.slice(eq + 1);
      try {
        query[decodeURIComponent(key)] = decodeURIComponent(value.replace(/\+/g, ' '));
      } catch (e) {
        query[key] = value;
      }
    });

    return { path: normalize(path), query: query };
  }

  function match(path) {
    for (var i = 0; i < routes.length; i += 1) {
      var found = routes[i].regex.exec(path);
      if (!found) continue;
      var params = {};
      routes[i].keys.forEach(function (key, index) {
        params[key] = decodeURIComponent(found[index + 1]);
      });
      return { route: routes[i], params: params };
    }
    return null;
  }

  function resolveTitle(route, ctx) {
    var title = route.meta.title;
    if (typeof title === 'function') {
      try {
        title = title(ctx);
      } catch (e) {
        title = null;
      }
    }
    return title ? title + ' — منصة النحو' : 'منصة النحو — الصف الثالث الإعدادي';
  }

  function renderError(container, error) {
    var ui = N.ui;
    var box = ui.el('section', { class: 'placeholder-screen' }, [
      ui.el('span', { class: 'placeholder-screen__icon' }, [ui.icon('alert', { size: 32 })]),
      ui.el('h1', { class: 'placeholder-screen__title', text: 'حدث خطأ غير متوقع' }),
      ui.el('p', {
        class: 'placeholder-screen__text',
        text: 'تعذّر عرض هذه الصفحة. يمكنك إعادة المحاولة أو العودة إلى الرئيسية.'
      }),
      ui.el('div', { class: 'placeholder-screen__actions' }, [
        ui.el(
          'button',
          {
            class: 'btn btn--primary',
            type: 'button',
            onclick: function () {
              render();
            }
          },
          [ui.icon('refresh', { size: 18 }), 'إعادة المحاولة']
        ),
        ui.el('a', { class: 'btn btn--ghost', href: '#/' }, ['الرئيسية'])
      ])
    ]);
    container.innerHTML = '';
    container.appendChild(box);
    if (window.console && console.error) console.error('[router]', error);
  }

  function render() {
    if (!mountEl) return;
    var parsed = parseHash();
    var found = match(parsed.path);
    var ctx = {
      path: parsed.path,
      params: found ? found.params : {},
      query: parsed.query,
      pattern: found ? found.route.pattern : null
    };

    current = ctx;

    if (!found) {
      document.title = 'صفحة غير موجودة — منصة النحو';
      var missing =
        typeof notFoundHandler === 'function'
          ? notFoundHandler(ctx)
          : N.ui.comingSoon({ title: 'الصفحة غير موجودة', text: 'الرابط الذي فتحته غير صحيح.', icon: 'alert' });
      mountEl.innerHTML = '';
      mountEl.appendChild(missing);
      finish();
      return;
    }

    document.title = resolveTitle(found.route, ctx);

    var output;
    try {
      output = found.route.handler(ctx);
    } catch (error) {
      renderError(mountEl, error);
      finish();
      return;
    }

    if (output && typeof output.then === 'function') {
      mountEl.innerHTML = '';
      mountEl.appendChild(loadingBlock());
      output.then(
        function (node) {
          paint(node);
        },
        function (error) {
          renderError(mountEl, error);
        }
      ).then(finish);
    } else {
      paint(output);
      finish();
    }
  }

  function loadingBlock() {
    var ui = N.ui;
    return ui.el('div', { class: 'empty-state', 'aria-busy': 'true' }, [
      ui.el('span', { class: 'empty-state__icon' }, [ui.icon('book', { size: 26 })]),
      ui.el('p', { class: 'text-muted text-sm', text: 'جارٍ التحميل…' })
    ]);
  }

  function paint(node) {
    mountEl.innerHTML = '';
    if (node) mountEl.appendChild(node);
  }

  function finish() {
    N.ui.setActiveNav(current.path);
    if (typeof afterRender === 'function') afterRender(current);
    if (!render.firstPaint) {
      render.firstPaint = true;
      return;
    }
    window.scrollTo({ top: 0, behavior: 'auto' });
    var heading = mountEl.querySelector('h1');
    if (heading) {
      heading.setAttribute('tabindex', '-1');
      try {
        heading.focus({ preventScroll: true });
      } catch (e) {
        heading.focus();
      }
    }
  }

  function navigate(path, options) {
    var opts = options || {};
    var target = '#' + normalize(path) + (opts.query ? '?' + opts.query : '');
    if (opts.replace) {
      window.location.replace(target);
    } else if (window.location.hash === target) {
      render();
    } else {
      window.location.hash = target;
    }
  }

  function back() {
    if (window.history.length > 1) window.history.back();
    else navigate('/');
  }

  function start(options) {
    var opts = options || {};
    mountEl = opts.mount || document.getElementById('app');
    notFoundHandler = opts.notFound || null;
    afterRender = opts.onAfterRender || null;
    if (started) {
      render();
      return;
    }
    started = true;
    window.addEventListener('hashchange', render);
    if (!window.location.hash) {
      window.history.replaceState(null, '', '#/');
    }
    render();
  }

  function currentRoute() {
    return current;
  }

  function href(path) {
    return '#' + normalize(path);
  }

  N.router = {
    register: register,
    start: start,
    navigate: navigate,
    back: back,
    current: currentRoute,
    parseHash: parseHash,
    href: href,
    normalize: normalize
  };
})(window.Nahw = window.Nahw || {});
