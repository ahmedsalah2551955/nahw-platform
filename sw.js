/* ==========================================================================
   sw.js — عامل الخدمة: تشغيل المنصة دون إنترنت عند تقديمها عبر HTTP/HTTPS
   ملاحظة: لا يُسجَّل عند فتح index.html مباشرة (file://).
   ========================================================================== */
'use strict';

/* ارفع رقم النسخة عند تغيير ملفات الهيكل (HTML/CSS/JS) لتحديث الكاش عند المستخدمين. */
var CACHE_NAME = 'nahw-shell-v15';

var SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './css/tokens.css',
  './css/base.css',
  './css/layout.css',
  './css/components.css',
  './css/screens.css',
  './js/utils.js',
  './js/store.js',
  './js/progress.js',
  './js/data-loader.js',
  './js/exam-engine.js',
  './js/session.js',
  './js/ui.js',
  './js/question-view.js',
  './js/router.js',
  './js/screens/home.js',
  './js/screens/lesson.js',
  './js/screens/levels.js',
  './js/screens/practice.js',
  './js/screens/result.js',
  './js/screens/dashboard.js',
  './js/screens/mistakes.js',
  './js/screens/exam.js',
  './js/screens/final.js',
  './js/screens/daily.js',
  './js/screens/settings.js',
  './js/app.js',
  './assets/icons/favicon.svg',
  './assets/icons/icon-192.png',
  './assets/icons/icon-512.png'
];

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then(function (cache) {
        // لا نفشل التثبيت كله إذا غاب ملف اختياري واحد
        return Promise.all(
          SHELL.map(function (url) {
            return cache.add(new Request(url, { cache: 'reload' })).catch(function () {
              return null;
            });
          })
        ).then(function () {
          return cache;
        });
      })
      .then(function (cache) {
        return precacheData(cache);
      })
      .then(function () {
        return self.skipWaiting();
      })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches
      .keys()
      .then(function (keys) {
        return Promise.all(
          keys
            .filter(function (key) {
              return key !== CACHE_NAME;
            })
            .map(function (key) {
              return caches.delete(key);
            })
        );
      })
      .then(function () {
        return self.clients.claim();
      })
  );
});

function isSameOrigin(url) {
  return new URL(url, self.location.href).origin === self.location.origin;
}

/**
 * تخزين بيانات الدروس المبنية مسبقًا (data/precache.json) كي يعمل التطبيق
 * دون إنترنت من أول زيارة، بدل انتظار فتح كل درس مرة واحدة.
 */
function precacheData(cache) {
  return fetch('./data/precache.json', { cache: 'no-store' })
    .then(function (response) {
      return response.ok ? response.json() : null;
    })
    .then(function (manifest) {
      var files = manifest && Array.isArray(manifest.files) ? manifest.files : [];
      return Promise.all(
        files.map(function (url) {
          return cache.match(url).then(function (hit) {
            if (hit) return null;
            return cache.add(new Request(url, { cache: 'reload' })).catch(function () {
              return null;
            });
          });
        })
      );
    })
    .catch(function () {
      // غياب ملف البيانات لا يمنع التثبيت؛ التطبيق يعمل ببيانات بديلة
      return null;
    });
}

/** الشبكة أولًا مع تحديث الكاش، ثم الكاش عند الانقطاع */
function networkFirst(request, fallbackUrl) {
  return fetch(request)
    .then(function (response) {
      if (response && response.ok) {
        var copy = response.clone();
        caches.open(CACHE_NAME).then(function (cache) {
          cache.put(request, copy);
        });
      }
      return response;
    })
    .catch(function () {
      return caches.match(request).then(function (cached) {
        if (cached) return cached;
        if (fallbackUrl) return caches.match(fallbackUrl);
        return new Response('', { status: 504, statusText: 'offline' });
      });
    });
}

/** الكاش أولًا، ثم الشبكة مع تخزين النتيجة */
function cacheFirst(request) {
  return caches.match(request).then(function (cached) {
    if (cached) return cached;
    return fetch(request).then(function (response) {
      if (response && response.ok && isSameOrigin(request.url)) {
        var copy = response.clone();
        caches.open(CACHE_NAME).then(function (cache) {
          cache.put(request, copy);
        });
      }
      return response;
    });
  });
}

self.addEventListener('fetch', function (event) {
  var request = event.request;
  if (request.method !== 'GET') return;
  if (!isSameOrigin(request.url)) return;

  var url = new URL(request.url);
  if (url.pathname.endsWith('/sw.js')) return;

  if (request.mode === 'navigate') {
    event.respondWith(networkFirst(request, './index.html'));
    // تحديث بيانات الدروس المخزّنة بعد كل تنقل، بلا انتظار المتصفح
    event.waitUntil(caches.open(CACHE_NAME).then(precacheData));
    return;
  }

  // بيانات الدروس تُحدَّث مع كل بناء، فتُجلب من الشبكة أولًا
  if (url.pathname.indexOf('/data/') !== -1) {
    event.respondWith(networkFirst(request));
    return;
  }

  event.respondWith(cacheFirst(request));
});

