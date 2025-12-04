/**
 * Service Worker for Dino Runner v2.0
 * Enables offline support, caching strategy, and PWA functionality
 */

const CACHE_VERSION = 'dino-runner-v1.0';
const RUNTIME_CACHE = 'dino-runtime-cache';
const IMAGE_CACHE = 'dino-image-cache';

// Files to cache on install (offline-critical)
const STATIC_ASSETS = [
  '/index.html',
  '/css/style.css',
  '/css/animations.css',
  '/js/main.js',
  '/js/leaderboard.js',
  '/js/asset-manager.js',
  '/manifest.json',
  '/robots.txt',
  '/sitemap.xml'
];

/**
 * Install Event - Cache all static assets
 * Runs when service worker is first registered
 */
self.addEventListener('install', (event) => {
  console.log('[Service Worker] Installing v' + CACHE_VERSION);
  
  event.waitUntil(
    caches.open(CACHE_VERSION).then((cache) => {
      console.log('[Service Worker] Caching static assets');
      return cache.addAll(STATIC_ASSETS).catch((error) => {
        console.warn('[Service Worker] Failed to cache some assets:', error);
        // Don't fail install if some assets fail
        return Promise.resolve();
      });
    })
  );
  
  // Skip waiting - activate immediately
  self.skipWaiting();
});

/**
 * Activate Event - Clean up old caches
 * Runs when service worker becomes active
 */
self.addEventListener('activate', (event) => {
  console.log('[Service Worker] Activating');
  
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames
          .filter((cacheName) => {
            return cacheName !== CACHE_VERSION && 
                   cacheName !== RUNTIME_CACHE && 
                   cacheName !== IMAGE_CACHE;
          })
          .map((cacheName) => {
            console.log('[Service Worker] Deleting old cache:', cacheName);
            return caches.delete(cacheName);
          })
      );
    })
  );
  
  // Take control of all clients
  return self.clients.claim();
});

/**
 * Fetch Event - Serve cached or network resources
 * Implements cache-first for static assets, network-first for API
 */
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const { url, method } = request;

  // Skip non-GET requests
  if (method !== 'GET') {
    return;
  }

  // Skip chrome extensions and external requests
  if (url.includes('chrome-extension://') || url.includes('://localhost:')) {
    return;
  }

  /**
   * Strategy 1: Cache-first for static assets (CSS, JS, fonts)
   */
  if (isStaticAsset(url)) {
    event.respondWith(
      caches.match(request).then((response) => {
        return response || fetch(request).then((response) => {
          // Cache successful responses for static assets
          if (response.ok && !url.includes('?')) {
            const cache = CACHE_VERSION;
            const clonedResponse = response.clone();
            caches.open(cache).then((cache) => {
              cache.put(request, clonedResponse);
            });
          }
          return response;
        }).catch(() => {
          // Return offline fallback if available
          return caches.match(request) || createOfflineFallback(url);
        });
      })
    );
  }

  /**
   * Strategy 2: Network-first for images (Images cache)
   */
  else if (isImageAsset(url)) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          if (response.ok) {
            const clonedResponse = response.clone();
            caches.open(IMAGE_CACHE).then((cache) => {
              cache.put(request, clonedResponse);
            });
          }
          return response;
        })
        .catch(() => {
          return caches.match(request) || createImageFallback();
        })
    );
  }

  /**
   * Strategy 3: Network-first for API calls
   */
  else if (isAPICall(url)) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          if (response.ok) {
            // Cache successful API responses
            const clonedResponse = response.clone();
            caches.open(RUNTIME_CACHE).then((cache) => {
              cache.put(request, clonedResponse);
            });
          }
          return response;
        })
        .catch(() => {
          // Return cached API response if available
          return caches.match(request) || createAPIFallback();
        })
    );
  }

  /**
   * Strategy 4: Stale-while-revalidate for HTML
   */
  else if (url.endsWith('.html') || url.endsWith('/')) {
    event.respondWith(
      caches.match(request).then((cachedResponse) => {
        const fetchPromise = fetch(request).then((response) => {
          // Cache successful responses
          if (response.ok) {
            const clonedResponse = response.clone();
            caches.open(RUNTIME_CACHE).then((cache) => {
              cache.put(request, clonedResponse);
            });
          }
          return response;
        }).catch(() => createOfflineFallback(url));

        // Return cached response immediately, fetch in background
        return cachedResponse || fetchPromise;
      })
    );
  }

  /**
   * Default: Network-first with cache fallback
   */
  else {
    event.respondWith(
      fetch(request)
        .then((response) => {
          if (response.ok) {
            const clonedResponse = response.clone();
            caches.open(RUNTIME_CACHE).then((cache) => {
              cache.put(request, clonedResponse);
            });
          }
          return response;
        })
        .catch(() => caches.match(request))
    );
  }
});

/**
 * Message Event - Handle messages from clients
 */
self.addEventListener('message', (event) => {
  if (event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
  
  if (event.data.type === 'CLEAR_CACHE') {
    caches.keys().then((cacheNames) => {
      cacheNames.forEach((cacheName) => {
        caches.delete(cacheName);
      });
    });
  }
});

/**
 * Helper Functions
 */

function isStaticAsset(url) {
  return url.match(/\.(js|css|woff|woff2|ttf|otf|eot)$/i) ||
         url.includes('/assets/') ||
         url.includes('/fonts/');
}

function isImageAsset(url) {
  return url.match(/\.(png|jpg|jpeg|gif|svg|webp|ico)$/i);
}

function isAPICall(url) {
  return url.includes('/api/') || 
         url.includes('/data/') ||
         url.includes('localhost:8000');
}

function createOfflineFallback(url) {
  if (url.endsWith('.html') || url.endsWith('/')) {
    return caches.match('/index.html').then((response) => {
      return response || new Response(
        '<html><body><h1>🦖 Dino Runner</h1><p>You are offline. Please try again when connected.</p></body></html>',
        { 
          headers: { 'Content-Type': 'text/html; charset=UTF-8' },
          status: 503,
          statusText: 'Service Unavailable'
        }
      );
    });
  }
  return new Response('', { status: 404 });
}

function createImageFallback() {
  // Return a placeholder image (1x1 transparent PNG)
  return new Response(
    new Uint8Array([
      0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 0x00, 0x00,
      0x00, 0x0D, 0x49, 0x48, 0x44, 0x52, 0x00, 0x00, 0x00, 0x01,
      0x00, 0x00, 0x00, 0x01, 0x08, 0x06, 0x00, 0x00, 0x00, 0x1F,
      0x15, 0xC4, 0x89, 0x00, 0x00, 0x00, 0x0A, 0x49, 0x44, 0x41,
      0x54, 0x08, 0x99, 0x63, 0x00, 0x01, 0x00, 0x00, 0x05, 0x00,
      0x01, 0x0D, 0x0A, 0x2D, 0xB4, 0x00, 0x00, 0x00, 0x00, 0x49,
      0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82
    ]),
    {
      headers: { 'Content-Type': 'image/png' },
      status: 200
    }
  );
}

function createAPIFallback() {
  return new Response(
    JSON.stringify({
      error: 'Offline',
      message: 'API unavailable while offline',
      data: []
    }),
    {
      headers: { 'Content-Type': 'application/json' },
      status: 503
    }
  );
}

// Log service worker status
console.log('[Service Worker] Ready - Version ' + CACHE_VERSION);
