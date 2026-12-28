/* Dastak 90807 shared site header.
   One file controls the header, navigation, search box and EN / اردو language switch on every page.
   Pages include it with:  <script src="/assets/shared-header.js?v=N"></script>
   The script sits exactly where the header should appear, and loads
   /assets/shared-header.css with the same version number.
   Urdu pages (<html lang="ur">) get the Urdu menu automatically. */
(() => {
  const script = document.currentScript;
  if (!script) return;
  const hasStaticHeader = Boolean(document.querySelector('header.hd'));

  const version = new URL(script.src, location.href).searchParams.get('v') || '1';
  const addCss = (href) => {
    if (Array.from(document.querySelectorAll('link[rel="stylesheet"]')).some(link => new URL(link.href, location.href).href === new URL(href, location.href).href)) return;
    const css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = href;
    css.setAttribute('blocking', 'render');
    document.head.appendChild(css);
  };
  // The server may already have added this stylesheet (functions/_middleware.js); don't load it twice.
  if (!document.querySelector('link[href^="/assets/shared-header.css"]')) addCss('/assets/shared-header.css?v=' + version);
  addCss('/assets/lang-switch.css?v=4');

  if (!window.__dastakAnalytics) {
    const analytics = document.createElement('script');
    analytics.defer = true;
    analytics.src = '/assets/analytics.js?v=3';
    document.head.appendChild(analytics);
  }

  if (!document.querySelector('script[data-channel-cta]')) {
    const channelCss = document.createElement('link');
    channelCss.rel = 'stylesheet';
    channelCss.href = '/assets/channel-cta.css?v=5';
    channelCss.setAttribute('blocking', 'render');
    document.head.appendChild(channelCss);

    const channelJs = document.createElement('script');
    channelJs.defer = true;
    channelJs.dataset.channelCta = '1';
    channelJs.src = '/assets/channel-cta.js?v=5';
    document.head.appendChild(channelJs);
  }

  // Pages that have an Urdu version. Add a path here when a new /ur/ page is published.
  const urduPages = [
    '/citizen-tools/driving-license-form-b/', '/citizen-tools/vehicle-registration-form-f/', '/', '/services/', '/guides/', '/calculators/', '/contact/', '/gujar-khan/',
    '/services/renewal-of-regular-license/', '/services/learner-driving-license/',
    '/services/character-certificate/', '/services/transfer-of-motor-vehicle/',
    '/services/token-tax/', '/services/domicile-certificate/',
    '/guides/punjab-driving-license-renewal-online/', '/guides/how-to-track-driving-license-in-punjab/',
    '/guides/punjab-police-character-certificate-online/', '/guides/vehicle-transfer-token-tax-punjab/',
    '/services/renewal-of-learners-driving-license/', '/services/duplicate-driving-license/',
    '/services/renewal-international-driving-license/', '/services/duplicate-international-driving-license/',
    '/services/general-police-verification/', '/services/tenant-registration/', '/services/loss-report/',
    '/services/crime-report/', '/services/copy-of-fir/', '/services/traffic-challan/', '/services/safe-city-challan/',
    '/services/motor-vehicle-registration/', '/services/duplicate-domicile/', '/services/modification-domicile/',
    '/services/noc-for-domicile-transfer/', '/services/e-stamping/', '/services/birth-certificate/',
    '/services/death-certificate/', '/services/marriage-certificate/', '/services/divorce-certificate/',
    '/services/general-inquiry-and-guide/', '/services/other-punjab-dastak-services/',
    '/services/fisheries-e-license/', '/services/ebiz-punjab-services/', '/services/wildlife-shooting-license/', '/services/wildlife-hunting-permit/',
    '/guides/punjab-token-tax-payment-and-penalty/', '/guides/domicile-stamp-paper-gujar-khan-rawalpindi/',
    '/guides/punjab-driving-license-renewal-from-abroad/', '/guides/punjab-e-license-download/', '/guides/learner-license-punjab-online/', '/guides/what-is-maryam-ki-dastak-facilitator-code/',
    '/rawalpindi/', '/citizen-tools/', '/document-checklist/', '/downloads/', '/how-it-works/', '/reviews/',
    '/about/', '/faqs/', '/disclaimer/', '/privacy/', '/terms/'
  ];

  const isUrdu = (document.documentElement.lang || '').toLowerCase().startsWith('ur');
  let path = location.pathname.replace(/index\.html$/, '');
  if (!path.endsWith('/')) path += '/';
  const rest = path.replace(/^\/(en|ur)\//, '/');
  const switchHref = isUrdu ? '/en' + rest : (urduPages.includes(rest) ? '/ur' + rest : '/ur/');

  const t = isUrdu ? {
    home: '/ur/', brandAlt: 'دستک 90807، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن', menu: 'مینو', navLabel: 'مرکزی مینو',
    links: [['/ur/', 'ہوم'], ['/ur/services/', 'خدمات'], ['/ur/calculators/', 'فیس کیلکولیٹر', 'nav-calc']],
    tools: 'شہری سہولیات',
    toolLinks: [['/ur/citizen-tools/driving-license-form-b/', 'میڈیکل فارم بی <span class="nav-free">مفت</span>'], ['/ur/citizen-tools/vehicle-registration-form-f/', 'فارم ایف (گاڑی) <span class="nav-free">مفت</span>'], ['/ur/document-checklist/', 'دستاویزات کی چیک لسٹ'], ['/ur/citizen-tools/', 'سرکاری پورٹلز'], ['/ur/downloads/', 'فارمز اور ڈاؤن لوڈز']],
    after: [['/ur/guides/', 'رہنمائی اور تازہ ترین معلومات'], ['/ur/about/', 'ہمارے بارے میں'], ['/ur/contact/', 'رابطہ کریں']],
    searchLabel: 'سروس، گائیڈ یا فارم تلاش کریں', searchAria: 'دستک میں تلاش', placeholder: 'سروس تلاش کریں…', searchBtn: 'تلاش',
    switchText: 'English', switchLang: 'en', switchAria: 'یہ صفحہ انگریزی میں پڑھیں', wa: 'واٹس ایپ'
  } : {
    home: '/en/', brandAlt: 'Dastak 90807 — Doorstep Delivery of Services', menu: 'Menu', navLabel: 'Main navigation',
    links: [['/en/', 'Home'], ['/en/services/', 'Services'], ['/en/calculators/', 'Fee Calculator', 'nav-calc']],
    tools: 'Citizen Tools',
    toolLinks: [['/en/citizen-tools/driving-license-form-b/', 'Medical Form B <span class="nav-free">Free</span>'], ['/en/citizen-tools/vehicle-registration-form-f/', 'Form F (Vehicle) <span class="nav-free">Free</span>'], ['/en/document-checklist/', 'Document Checklist'], ['/en/citizen-tools/', 'Official Portals'], ['/en/downloads/', 'Downloads &amp; Forms']],
    after: [['/en/guides/', 'Guides &amp; Updates'], ['/en/about/', 'About'], ['/en/contact/', 'Contact']],
    searchLabel: 'Find a service, guide or form', searchAria: 'Search Dastak', placeholder: 'Search services…', searchBtn: 'Search',
    switchText: 'اردو', switchLang: 'ur', switchAria: 'Read this page in Urdu', wa: 'WhatsApp'
  };

  const link = ([href, text, cls]) => '<a' + (cls ? ' class="' + cls + '"' : '') + ' href="' + href + '">' + text + '</a>';

  // Homepages include this same markup at build time to avoid a late header insertion.
  if (!hasStaticHeader) script.insertAdjacentHTML('beforebegin',
    '<header class="hd">' +
      '<a class="brand" href="' + t.home + '"><img class="brand-logo" src="/assets/dastak-90807-transparent.png" alt="' + t.brandAlt + '" width="2121" height="741"></a>' +
      '<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-navigation">' + t.menu + '</button>' +
      '<nav id="site-navigation" aria-label="' + t.navLabel + '">' +
        t.links.map(link).join('') +
        '<div class="nav-tools">' +
          '<button class="nav-tools-toggle" type="button" aria-expanded="false" aria-controls="citizen-tools-menu">' + t.tools + '</button>' +
          '<div class="nav-tools-menu" id="citizen-tools-menu">' + t.toolLinks.map(link).join('') + '</div>' +
        '</div>' +
        t.after.map(link).join('') +
      '</nav>' +
      '<div class="site-search hd-search" role="search" aria-label="' + t.searchAria + '">' +
        '<label class="hd-search-label" for="site-search-query">' + t.searchLabel + '</label>' +
        '<div class="site-search-field">' +
          '<span class="hd-search-icon" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4"/></svg></span>' +
          '<input id="site-search-query" type="search" placeholder="' + t.placeholder + '" autocomplete="off" aria-controls="site-search-results">' +
          '<button type="button" class="site-search-submit">' + t.searchBtn + '</button>' +
        '</div>' +
        '<div id="site-search-results" class="site-search-results" aria-live="polite" hidden></div>' +
      '</div>' +
      '<a class="lang-switch" href="' + switchHref + '" hreflang="' + t.switchLang + '" role="switch" aria-checked="' + (isUrdu ? 'true' : 'false') + '" aria-label="' + t.switchAria + '">' +
        '<span class="ls-en" lang="en">Eng</span><span class="ls-track" aria-hidden="true"><span class="ls-knob"></span></span><span class="ls-ur" lang="ur">اردو</span></a>' +
      '<a class="btn g sm" href="https://wa.me/923455583530">' + t.wa + '</a>' +
    '</header>');
})();
