/* Driving License Medical Form B pre-fill tool.
   Everything runs in the browser: nothing is uploaded, stored or sent anywhere. */
(() => {
  const $ = id => document.getElementById(id);
  const canvas = $('fb-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const msg = JSON.parse($('fb-messages').textContent);

  // Positions in PDF points on the A4 blank form (594.96 x 841.92).
  const PAGE_W = 594.96, PAGE_H = 841.92;
  const S = canvas.width / PAGE_W;
  const CNIC = { x: 304.8, y: 102.4, size: 12.6 };
  const NAME = { x: 383.9, y: 596.9, size: 9.64, min: 6.5, max: 146 };
  const PHOTO = { x: 34.9, y: 644.6, w: 103.7, h: 105.3 };
  const font = size => '700 ' + (size * S) + 'px "FormB Bold", sans-serif';

  const cnicInput = $('fb-cnic'), nameInput = $('fb-name'), photoInput = $('fb-photo');
  const zoom = $('fb-zoom'), moveX = $('fb-x'), moveY = $('fb-y');
  const download = $('fb-download'), print = $('fb-print');
  let template = null, fontReady = false, photo = null;

  const digits = () => cnicInput.value.replace(/\D/g, '').slice(0, 13);
  const cleanName = () => nameInput.value.trim().replace(/\s+/g, ' ').toUpperCase();

  function nameSize(text) {
    ctx.font = font(NAME.size);
    const width = ctx.measureText(text).width / S;
    return width > NAME.max ? NAME.size * NAME.max / width : NAME.size;
  }
  function nameProblem() {
    const name = cleanName();
    if (!name) return msg.nameEmpty;
    if (!/^[A-Z][A-Z .'-]+$/.test(name)) return msg.nameLetters;
    if (nameSize(name) < NAME.min) return msg.nameLong;
    return '';
  }

  function drawPhoto() {
    const bw = PHOTO.w * S, bh = PHOTO.h * S;
    const scale = Math.max(bw / photo.naturalWidth, bh / photo.naturalHeight) * Number(zoom.value);
    const w = photo.naturalWidth * scale, h = photo.naturalHeight * scale;
    // Sliders run from -1 to 1 and never leave an empty strip inside the box.
    const x = PHOTO.x * S - (w - bw) / 2 * (1 - Number(moveX.value));
    const y = PHOTO.y * S - (h - bh) / 2 * (1 - Number(moveY.value));
    ctx.save();
    ctx.beginPath();
    ctx.rect(PHOTO.x * S, PHOTO.y * S, bw, bh);
    ctx.clip();
    ctx.drawImage(photo, x, y, w, h);
    ctx.restore();
  }

  function render() {
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    if (!template) return;
    ctx.drawImage(template, 0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#000';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    ctx.font = font(CNIC.size);
    ctx.fillText(digits(), CNIC.x * S, CNIC.y * S);
    const name = cleanName();
    if (name && !nameProblem()) {
      ctx.font = font(nameSize(name));
      ctx.fillText(name, NAME.x * S, NAME.y * S);
    }
    if (photo) drawPhoto();
  }

  const isReady = () => Boolean(template && fontReady && photo && digits().length === 13 && !nameProblem());

  function update() {
    render();
    const ready = isReady();
    download.disabled = print.disabled = !ready;
    document.body.classList.toggle('fb-ready', ready);
    if (!ready) $('fb-sheet').textContent = '';
    $('fb-status').textContent = ready ? msg.ready : msg.notReady;
  }

  cnicInput.addEventListener('input', () => {
    const d = digits();
    cnicInput.value = [d.slice(0, 5), d.slice(5, 12), d.slice(12)].filter(Boolean).join('-');
    $('fb-cnic-error').textContent = d.length && d.length < 13 ? msg.cnicShort : '';
    update();
  });
  nameInput.addEventListener('input', () => {
    $('fb-name-error').textContent = nameInput.value.trim() ? nameProblem() : '';
    update();
  });
  [zoom, moveX, moveY].forEach(el => el.addEventListener('input', update));

  function resetPhoto(error) {
    photo = null;
    $('fb-adjust').hidden = true;
    $('fb-photo-error').textContent = error || '';
    update();
  }
  photoInput.addEventListener('change', () => {
    const file = photoInput.files && photoInput.files[0];
    resetPhoto('');
    if (!file) return;
    if (!/^image\//.test(file.type)) return resetPhoto(msg.photoType);
    const reader = new FileReader();
    reader.onerror = () => resetPhoto(msg.photoType);
    reader.onload = () => {
      const image = new Image();
      image.onerror = () => resetPhoto(msg.photoType);
      image.onload = () => {
        if (photoInput.files[0] !== file) return;
        photo = image;
        zoom.value = 1;
        moveX.value = 0;
        moveY.value = 0;
        $('fb-adjust').hidden = false;
        update();
      };
      image.src = reader.result;
    };
    reader.readAsDataURL(file);
  });

  // A one-page A4 PDF that holds the filled form as a single JPEG.
  function makePdf(jpeg) {
    const parts = [], offsets = [];
    let length = 0;
    const add = data => {
      const bytes = typeof data === 'string' ? new TextEncoder().encode(data) : data;
      parts.push(bytes);
      length += bytes.length;
    };
    const object = (n, body, stream) => {
      offsets[n] = length;
      add(n + ' 0 obj\n' + body + '\n');
      if (stream) { add('stream\n'); add(stream); add('\nendstream\n'); }
      add('endobj\n');
    };
    const content = 'q ' + PAGE_W + ' 0 0 ' + PAGE_H + ' 0 0 cm /Im0 Do Q';
    add('%PDF-1.4\n');
    object(1, '<< /Type /Catalog /Pages 2 0 R >>');
    object(2, '<< /Type /Pages /Kids [3 0 R] /Count 1 >>');
    object(3, '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ' + PAGE_W + ' ' + PAGE_H + '] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>');
    object(4, '<< /Type /XObject /Subtype /Image /Width ' + canvas.width + ' /Height ' + canvas.height +
      ' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ' + jpeg.length + ' >>', jpeg);
    object(5, '<< /Length ' + content.length + ' >>', content);
    const xref = length;
    add('xref\n0 6\n0000000000 65535 f \n');
    for (let n = 1; n <= 5; n++) add(String(offsets[n]).padStart(10, '0') + ' 00000 n \n');
    add('trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n' + xref + '\n%%EOF');
    return new Blob(parts, { type: 'application/pdf' });
  }

  download.addEventListener('click', () => {
    if (!isReady()) return;
    render();
    const binary = atob(canvas.toDataURL('image/jpeg', 0.92).split(',')[1]);
    const jpeg = Uint8Array.from(binary, c => c.charCodeAt(0));
    const url = URL.createObjectURL(makePdf(jpeg));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'driving-license-medical-form-b-punjab.pdf';
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  });

  print.addEventListener('click', () => {
    if (!isReady()) return;
    render();
    const image = new Image();
    image.alt = msg.printAlt;
    image.onload = () => window.print();
    $('fb-sheet').textContent = '';
    $('fb-sheet').appendChild(image);
    image.src = canvas.toDataURL('image/jpeg', 0.92);
  });

  const blank = new Image();
  blank.onload = () => { template = blank; update(); };
  blank.onerror = () => { $('fb-status').textContent = msg.loadError; };
  blank.src = canvas.dataset.template;
  document.fonts.load('700 20px "FormB Bold"').then(() => { fontReady = true; update(); },
    () => { fontReady = true; update(); });
})();
