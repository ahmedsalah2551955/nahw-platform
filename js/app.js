/* ==========================================================================
   app.js — تشغيل التطبيق وربط الشاشات بالموجّه
   ========================================================================== */
(function (N) {
  'use strict';

  var ui = N.ui;
  var store = N.store;
  var router = N.router;
  var screens = N.screens || {};

  var ROUTES = [
    { path: '/', screen: 'home', title: 'الرئيسية' },
    { path: '/lesson/:id', screen: 'lesson', title: 'الدرس' },
    { path: '/lesson/:id/levels', screen: 'levels', title: 'مستويات التدريب' },
    { path: '/practice/:lesson/:level', screen: 'practice', title: 'جلسة تدريب' },
    { path: '/review', screen: 'practice', title: 'مراجعة الأخطاء' },
    { path: '/result', screen: 'result', title: 'النتيجة' },
    { path: '/dashboard', screen: 'dashboard', title: 'لوحة التقدم' },
    { path: '/mistakes', screen: 'mistakes', title: 'أخطائي' },
    { path: '/weakness', screen: 'weakness', title: 'نقاط الضعف' },
    { path: '/exam', screen: 'exam', title: 'مركز الاختبارات' },
    { path: '/exam/run', screen: 'exam', title: 'اختبار جارٍ' },
    { path: '/exam/mixed', screen: 'exam', title: 'اختبار مختلط' },
    { path: '/exam/quick', screen: 'exam', title: 'تدريب سريع' },
    { path: '/exam/level', screen: 'exam', title: 'اختبار المستوى' },
    { path: '/exam/level/:lesson/:level', screen: 'exam', title: 'اختبار المستوى' },
    { path: '/exam/lesson', screen: 'exam', title: 'اختبار الدرس الشامل' },
    { path: '/exam/lesson/:lesson', screen: 'exam', title: 'اختبار الدرس الشامل' },
    { path: '/exam/section', screen: 'exam', title: 'اختبار القسم' },
    { path: '/exam/section/:id', screen: 'exam', title: 'اختبار القسم' },
    { path: '/final', screen: 'final', title: 'الاختبار النهائي' },
    { path: '/daily', screen: 'daily', title: 'تحدي اليوم' },
    { path: '/settings', screen: 'settings', title: 'الإعدادات' }
  ];

  function registerRoutes() {
    ROUTES.forEach(function (route) {
      router.register(
        route.path,
        function (ctx) {
          var screen = screens[route.screen];
          if (!screen || typeof screen.render !== 'function') {
            return ui.comingSoon({
              icon: 'sparkles',
              title: 'قيد الإنشاء',
              text: 'هذه الصفحة ستكون متاحة في تحديث قادم.'
            });
          }
          return screen.render(ctx);
        },
        { title: route.title }
      );
    });
  }

  function notFound() {
    return ui.comingSoon({
      icon: 'alert',
      title: 'الصفحة غير موجودة',
      text: 'الرابط الذي فتحته غير صحيح أو أن الصفحة انتقلت. ابدأ من الرئيسية.',
      backLabel: 'العودة إلى الرئيسية'
    });
  }

  function wireTheme() {
    var preference = (store.get().settings.theme || 'system');
    ui.applyTheme(preference);
    ui.applyA11y(store.get().settings);

    var toggle = document.getElementById('theme-toggle');
    if (toggle) {
      toggle.addEventListener('click', function () {
        var resolved = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
        store.setSetting('theme', resolved);
        ui.applyTheme(resolved);
        ui.announce(resolved === 'dark' ? 'تم تفعيل الوضع الليلي' : 'تم تفعيل الوضع النهاري');
      });
    }

    ui.watchSystemTheme(function () {
      ui.announce('تغيّر وضع النظام، فطُبّق على المنصة');
    });
  }

  function wireNetwork() {
    window.addEventListener('offline', function () {
      ui.toast('أنت دون اتصال — التطبيق يعمل كما هو.', { duration: 3000 });
    });
    window.addEventListener('online', function () {
      ui.toast('عاد الاتصال بالشبكة.', { type: 'success', duration: 2400 });
    });
  }

  function registerServiceWorker() {
    if (!('serviceWorker' in navigator)) return;
    var protocol = window.location.protocol;
    if (protocol !== 'http:' && protocol !== 'https:') return;

    var lastCheck = 0;

    function showUpdateBanner() {
      if (document.getElementById('update-banner')) return;
      var bar = document.createElement('div');
      bar.id = 'update-banner';
      bar.setAttribute('role', 'status');
      bar.style.cssText =
        'position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;display:flex;gap:12px;' +
        'align-items:center;justify-content:space-between;padding:12px 16px;border-radius:12px;' +
        'background:#1f2937;color:#fff;box-shadow:0 4px 16px rgba(0,0,0,.3);font:inherit';
      var text = document.createElement('span');
      text.textContent = 'في نسخة جديدة من المنصة.';
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = 'تحديث';
      btn.style.cssText =
        'border:0;border-radius:8px;padding:8px 16px;background:#fff;color:#111;font:inherit;cursor:pointer';
      btn.addEventListener('click', function () {
        window.location.reload();
      });
      bar.appendChild(text);
      bar.appendChild(btn);
      document.body.appendChild(bar);
    }

    function checkForUpdate() {
      var now = Date.now();
      if (now - lastCheck < 10 * 60 * 1000) return;
      lastCheck = now;
      navigator.serviceWorker.ready.then(function (reg) {
        if (reg.active) reg.active.postMessage({ type: 'CHECK_UPDATE' });
        if (reg.update) reg.update().catch(function () {});
      });
    }

    navigator.serviceWorker.addEventListener('message', function (event) {
      if (event.data && event.data.type === 'UPDATE_READY') showUpdateBanner();
    });

    window.addEventListener('load', function () {
      navigator.serviceWorker
        .register('sw.js')
        .then(checkForUpdate)
        .catch(function (error) {
          if (window.console && console.warn) console.warn('[sw] تعذّر التسجيل:', error.message);
        });
    });

    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState === 'visible') checkForUpdate();
    });
  }

  function boot() {
    store.load();
    registerRoutes();
    wireTheme();
    wireNetwork();
    router.start({ mount: document.getElementById('app'), notFound: notFound });
    store.warnIfMemoryOnly();
    registerServiceWorker();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }

  N.app = { boot: boot, routes: ROUTES };
})(window.Nahw = window.Nahw || {});
