/* ==========================================================================
   sw.js — عامل الخدمة: تشغيل المنصة دون إنترنت عند تقديمها عبر HTTP/HTTPS
   ملاحظة: لا يُسجَّل عند فتح index.html مباشرة (file://).
   ========================================================================== */
'use strict';

/* رقم النسخة يُحسب تلقائيًا من محتوى ملفات الهيكل وبصمة data/build-info.json،
   فلا حاجة لتغييره يدويًا: أي تعديل في أي ملف يُنتج نسخة جديدة. */
var CACHE_PREFIX = 'nahw-shell-';
var currentCache = null;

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
  './js/screens/weakness.js',
  './js/screens/exam.js',
  './js/screens/final.js',
  './js/screens/daily.js',
  './js/screens/settings.js',
  './js/app.js',
  './assets/icons/favicon.svg',
  './assets/icons/icon-192.png',
  './assets/icons/icon-512.png',
  './assets/fonts/Cairo-Regular.woff2',
  './assets/fonts/Cairo-Bold.woff2',
  './assets/fonts/Amiri-Regular.woff2',
  './assets/fonts/Amiri-Bold.woff2'
];

function toHex(buffer) {
  return Array.prototype.map
    .call(new Uint8Array(buffer), function (b) {
      return ('0' + b.toString(16)).slice(-2);
    })
    .join('');
}

/** يجلب ملفات الهيكل ويحسب بصمتها: يعيد { version, items } */
function fetchShell() {
  var urls = SHELL.concat(['./data/build-info.json']);
  return Promise.all(
    urls.map(function (url) {
      return fetch(new Request(url, { cache: 'reload' }))
        .then(function (response) {
          if (!response || !response.ok) return { url: url, response: null, hash: 'x' };
          return response
            .clone()
            .arrayBuffer()
            .then(function (buf) {
              return crypto.subtle.digest('SHA-256', buf).then(function (d) {
                return { url: url, response: response, hash: toHex(d) };
              });
            });
        })
        .catch(function () {
          return { url: url, response: null, hash: 'x' };
        });
    })
  ).then(function (items) {
    var joined = items
      .map(function (i) {
        return i.url + ':' + i.hash;
      })
      .join('|');
    return crypto.subtle.digest('SHA-256', new TextEncoder().encode(joined)).then(function (d) {
      return { version: toHex(d).slice(0, 12), items: items };
    });
  });
}

function findCurrentCache() {
  if (currentCache) return Promise.resolve(currentCache);
  return caches.keys().then(function (keys) {
    var mine = keys.filter(function (k) {
      return k.indexOf(CACHE_PREFIX) === 0;
    });
    currentCache = mine.length ? mine[mine.length - 1] : CACHE_PREFIX + 'init';
    return currentCache;
  });
}

function putCurrent(request, response) {
  return findCurrentCache().then(function (name) {
    return caches.open(name).then(function (cache) {
      return cache.put(request, response);
    });
  });
}

/** يبني كاش النسخة الجديدة إن لم يوجد، ويحذف القديم. يعيد true إذا تغيّرت النسخة. */
function buildCache() {
  return fetchShell().then(function (shell) {
    var name = CACHE_PREFIX + shell.version;
    return caches.keys().then(function (keys) {
      if (keys.indexOf(name) !== -1) {
        currentCache = name;
        return false;
      }
      return caches.open(name).then(function (cache) {
        return Promise.all(
          shell.items.map(function (i) {
            return i.response ? cache.put(new Request(i.url), i.response).catch(function () {}) : null;
          })
        )
          .then(function () {
            return precacheData(cache);
          })
          .then(function () {
            currentCache = name;
            return Promise.all(
              keys
                .filter(function (k) {
                  return k.indexOf(CACHE_PREFIX) === 0 && k !== name;
                })
                .map(function (k) {
                  return caches.delete(k);
                })
            );
          })
          .then(function () {
            return true;
          });
      });
    });
  });
}

function notifyClients(message) {
  return self.clients.matchAll({ type: 'window' }).then(function (list) {
    list.forEach(function (c) {
      c.postMessage(message);
    });
  });
}

self.addEventListener('install', function (event) {
  event.waitUntil(
    buildCache()
      .catch(function () {
        return null;
      })
      .then(function () {
        return self.skipWaiting();
      })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(self.clients.claim());
});

/* الصفحة تطلب فحص النسخة؛ إن تغيّرت الملفات نُبلغها لتعرض زر التحديث */
self.addEventListener('message', function (event) {
  if (!event.data || event.data.type !== 'CHECK_UPDATE') return;
  event.waitUntil(
    buildCache()
      .then(function (changed) {
        if (changed) return notifyClients({ type: 'UPDATE_READY' });
        return null;
      })
      .catch(function () {
        return null;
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
        putCurrent(request, response.clone());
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
        putCurrent(request, response.clone());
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
    event.waitUntil(findCurrentCache().then(function (n) { return caches.open(n); }).then(precacheData));
    return;
  }

  // بيانات الدروس تُحدَّث مع كل بناء، فتُجلب من الشبكة أولًا
  if (url.pathname.indexOf('/data/') !== -1) {
    event.respondWith(networkFirst(request));
    return;
  }

  event.respondWith(cacheFirst(request));
});

