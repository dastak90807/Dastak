(() => {
  const selector = document.getElementById('checklist-service');
  if (!selector) return;
  selector.disabled = true;
  const content = document.getElementById('checklist-content');
  const title = document.getElementById('checklist-title');
  const variantField = document.getElementById('checklist-variant-field');
  const variantSelect = document.getElementById('checklist-variant');
  const list = document.getElementById('checklist-items');
  const notes = document.getElementById('checklist-notes');
  const progressText = document.getElementById('checklist-progress-text');
  const progress = document.querySelector('.checklist-progress');
  const share = document.getElementById('checklist-share');
  let services = [];
  const make = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };
  const ur = (document.documentElement.lang || '').toLowerCase().startsWith('ur');
  const L = ur ? {
    ready: (a, b) => b + ' میں سے ' + a + ' ضروری دستاویزات تیار',
    head: 'پنجاب دستاویزات کی چیک لسٹ\nسروس: ', readyH: '\n\nتیار دستاویزات:\n', missH: '\n\nموجود نہیں / رہنمائی چاہیے:\n',
    noneReady: 'کوئی تیار نہیں', none: 'کوئی نہیں', pickType: 'درخواست کی قسم منتخب کریں',
    choose: 'چیک لسٹ دیکھنے کے لیے دستاویز کی قسم منتخب کریں۔', ifApp: ' (اگر لاگو ہو)',
    data: '/assets/checklist-data-ur.json',
    pdf: 'پی ڈی ایف محفوظ کریں / پرنٹ', guide: 'اس سروس کی مکمل تفصیل', base: '/ur/services/',
    title: 'پنجاب دستاویزات کی چیک لسٹ', yes: 'تیار', no: 'موجود نہیں',
    by: 'محمد عثمان — رجسٹرڈ فیسیلیٹیٹر، کوڈ 90807', wa: 'واٹس ایپ:',
    disc: 'دستک 90807 ایک رجسٹرڈ سٹیزن فیسیلیٹیٹر ہے، سرکاری محکمہ یا سرکاری پورٹل نہیں۔ تازہ ترین تقاضے dastak.punjab.gov.pk پر چیک کریں۔', down: '<p class="note">چیک لسٹ عارضی طور پر دستیاب نہیں۔</p>',
    labels: ['لرنر ڈرائیونگ پرمٹ', 'لائسنس کی تجدید / ڈپلیکیٹ', 'انٹرنیشنل ڈرائیونگ پرمٹ', 'گاڑی کی ملکیت کی منتقلی', 'نئی گاڑی کی رجسٹریشن', 'پولیس کریکٹر سرٹیفیکیٹ', 'پولیس گمشدگی رپورٹ', 'کرایہ دار کی رجسٹریشن', 'ڈومیسائل سرٹیفیکیٹ', 'پیدائش، نکاح یا ای اسٹامپ']
  } : {
    ready: (a, b) => a + ' of ' + b + ' required documents ready',
    head: 'Punjab document checklist\nService: ', readyH: '\n\nDocuments ready:\n', missH: '\n\nDocuments missing / need guidance:\n',
    noneReady: 'None marked ready', none: 'None', pickType: 'Select application type',
    choose: 'Choose a document type to see its checklist.', ifApp: ' (if applicable)',
    data: '/assets/checklist-data.json',
    pdf: 'Save PDF / Print', guide: 'Full details for this service', base: '/en/services/',
    title: 'Punjab Document Checklist', yes: 'Ready', no: 'Missing',
    by: 'Muhammad Usman — Registered Facilitator, Code 90807', wa: 'WhatsApp:',
    disc: 'Dastak 90807 is a Registered Citizen Facilitator, not a government department or official portal. Check the latest requirements on dastak.punjab.gov.pk.', down: '<p class="note">The checklist is temporarily unavailable.</p>',
    labels: ['Learner driving permit', 'License renewal / duplicate', 'International driving permit', 'Vehicle ownership transfer', 'New vehicle registration', 'Police character certificate', 'Police loss report', 'Tenant registration', 'Domicile certificate', 'Birth, marriage or e-stamp']
  };

  // Service page for each dropdown entry; arrays follow the "Application type" order.
  const PAGES = ['learner-driving-license', ['renewal-of-regular-license', 'duplicate-driving-license'], 'renewal-international-driving-license', 'transfer-of-motor-vehicle', 'motor-vehicle-registration', 'character-certificate', 'loss-report', 'tenant-registration', 'domicile-certificate', ['birth-certificate', 'marriage-certificate', 'e-stamping']];

  const pdfButton = make('button', 'btn o ck-pdf', L.pdf);
  pdfButton.type = 'button';
  pdfButton.hidden = true;
  pdfButton.addEventListener('click', () => window.print());
  const guideLink = make('a', 'ck-guide', L.guide);
  guideLink.hidden = true;
  share.after(pdfButton);
  notes.after(guideLink);
  const sheet = make('div');
  sheet.id = 'ck-print';
  document.body.append(sheet);

  const setGuide = () => {
    const page = PAGES[Number(selector.value)];
    const slug = Array.isArray(page) ? (variantSelect.value === '' ? null : page[Number(variantSelect.value)]) : page;
    guideLink.hidden = !selector.value || !slug;
    if (!guideLink.hidden) guideLink.href = L.base + slug + '/';
  };

  const buildSheet = serviceName => {
    const logo = make('img', 'ck-p-logo');
    logo.src = '/assets/dastak-90807-transparent.png';
    logo.alt = 'Dastak 90807';
    const rows = make('ul');
    list.querySelectorAll('input').forEach(input => {
      const row = make('li');
      row.append(make('span', '', input.dataset.label), make('b', input.checked ? 'ok' : 'miss', input.checked ? '✓ ' + L.yes : '✗ ' + L.no));
      rows.append(row);
    });
    const contact = make('p', 'ck-p-contact', L.wa + ' ');
    const phone = make('bdi', '', '+92-345-5583530');
    phone.dir = 'ltr';
    contact.append(phone, ' · www.dastak90807.com');
    sheet.replaceChildren(
      make('div', 'ck-p-mark', 'DASTAK 90807'), logo, make('h2', '', L.title), make('h3', '', serviceName),
      make('p', 'ck-p-date', new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })),
      rows, ...[...notes.children].map(note => note.cloneNode(true)),
      make('p', 'ck-p-contact', L.by), contact, make('p', 'ck-p-disc', L.disc));
  };

  // Empties the print sheet and hides the button until a full checklist is on screen.
  const reset = () => {
    pdfButton.hidden = true;
    sheet.replaceChildren();
    document.body.classList.remove('ck-can-print');
  };

  const update = () => {
    const service = services[Number(selector.value)];
    if (!service) return;
    const variant = service.variants?.[Number(variantSelect.value)];
    const checked = [...list.querySelectorAll('input:checked')];
    const required = [...list.querySelectorAll('input:not([data-optional])')];
    const ready = required.filter(input => input.checked).length;
    const percent = required.length ? Math.round(ready / required.length * 100) : 100;
    progressText.textContent = L.ready(ready, required.length);
    progress.setAttribute('aria-valuenow', String(percent));
    progress.querySelector('span').style.width = percent + '%';
    const readyList = checked.map(input => '✅ ' + input.dataset.label);
    const missingList = [...list.querySelectorAll('input:not(:checked)')].map(input => '❌ ' + input.dataset.label);
    const message = L.head + service.name + (variant ? ' — ' + variant.name : '') + L.readyH + (readyList.join('\n') || L.noneReady) + L.missH + (missingList.join('\n') || L.none);
    share.href = 'https://wa.me/923455583530?text=' + encodeURIComponent(message);
    buildSheet(service.name + (variant ? ' — ' + variant.name : ''));
    pdfButton.hidden = false;
    document.body.classList.add('ck-can-print');
  };

  const show = () => {
    const service = services[Number(selector.value)];
    content.hidden = !selector.value || !service;
    reset();
    setGuide();
    if (content.hidden) return;
    title.textContent = service.name;
    variantField.hidden = !service.variants;
    if (service.variants) {
      variantSelect.replaceChildren(new Option(L.pickType, ''));
      service.variants.forEach((variant, index) => variantSelect.add(new Option(variant.name, String(index))));
      variantSelect.value = '';
    }
    renderItems();
  };

  const renderItems = () => {
    const service = services[Number(selector.value)];
    const items = service.variants ? service.variants[Number(variantSelect.value)]?.items : service.items;
    list.replaceChildren();
    notes.replaceChildren();
    reset();
    setGuide();
    if (!items || (service.variants && !variantSelect.value)) {
      progressText.textContent = L.choose;
      progress.setAttribute('aria-valuenow', '0');
      progress.querySelector('span').style.width = '0%';
      share.hidden = true;
      return;
    }
    share.hidden = false;
    items.forEach(item => {
      const label = document.createElement('label');
      label.className = 'checklist-item';
      const checkbox = document.createElement('input');
      checkbox.type = 'checkbox';
      checkbox.dataset.label = item.text + (item.optional ? L.ifApp : '');
      if (item.optional) checkbox.dataset.optional = 'true';
      const text = document.createElement('span');
      text.textContent = item.text + (item.optional ? L.ifApp : '');
      label.append(checkbox, text);
      list.append(label);
    });
    service.notes.forEach(note => {
      const paragraph = document.createElement('p');
      paragraph.className = 'note';
      paragraph.textContent = note;
      notes.append(paragraph);
    });
    update();
  };
  list.addEventListener('change', update);
  variantSelect.addEventListener('change', renderItems);
  selector.addEventListener('change', () => {
    show();
    if (typeof window.gtag === 'function') window.gtag('event', 'checklist_service_select', { service: services[Number(selector.value)]?.name });
  });
  fetch(L.data, { cache: 'no-cache' }).then(response => {
    if (!response.ok) throw new Error('Checklist unavailable');
    return response.json();
  }).then(data => {
    services = data;
    const labels = L.labels;
    [...selector.options].slice(1).forEach((option, index) => { option.textContent = labels[index]; });
    selector.disabled = false;
    show();
  }).catch(() => {
    selector.disabled = true;
    selector.insertAdjacentHTML('afterend', L.down);
  });
})();
