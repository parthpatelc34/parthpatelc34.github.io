/* One person's fields, built in code so the add-parents form can show two side by side. */
(function () {
  'use strict';
  const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
  const label = (text, control) => el('label', {}, text, control);

  /* A square thumbnail, small enough that thousands of people stay manageable. */
  async function shrink(file, size = 320) {
    const img = await createImageBitmap(file, { imageOrientation: 'from-image' });
    const side = Math.min(img.width, img.height), out = Math.min(size, side);
    const c = el('canvas', { width: out, height: out }), g = c.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, out, out);
    g.drawImage(img, (img.width - side) / 2, (img.height - side) / 2, side, side, 0, 0, out, out);
    img.close();
    return c.toDataURL('image/jpeg', 0.82);
  }

  /* first: this slot keeps the plain field names and ids. */
  function slot(first) {
    const inputs = {};
    const field = (f, props = {}, tag = 'input') => inputs[f] = el(tag, Object.assign(tag === 'input' ? { type: 'text' } : {}, { autocomplete: 'off', name: first ? f : f + '2' }, props));
    const existing = el('input', { type: 'text', autocomplete: 'off', placeholder: 'Leave empty to add someone new' });
    existing.setAttribute('list', 'namelist');
    if (first) existing.id = 'existing';
    const existingRow = label('Already in the tree? Pick them instead', existing);
    const sex = field('sex', {}, 'select');
    sex.append(new Option('Not set', ''), new Option('Female', 'f'), new Option('Male', 'm'));

    let photo = '', picked = null, removed = false;
    const preview = el('img', { alt: '', className: 'preview' });
    const file = el('input', { type: 'file', accept: 'image/*' });
    const drop = el('button', { type: 'button', className: 'linkbtn', textContent: 'Remove photo' });
    const paint = () => { preview.hidden = !preview.getAttribute('src'); drop.hidden = preview.hidden && !picked; };
    file.addEventListener('change', async () => {
      picked = file.files[0] || null; removed = false;
      if (picked) try { preview.src = await shrink(picked); }
      catch (e) { picked = null; file.value = ''; preview.removeAttribute('src'); alert('That picture could not be read. Use a JPEG or PNG.'); }
      paint();
    });
    drop.addEventListener('click', () => { picked = null; removed = true; file.value = ''; preview.removeAttribute('src'); paint(); });

    const died = el('input', { type: 'checkbox', name: first ? 'deceased' : 'deceased2' });
    inputs.deceased = died;
    const fields = el('fieldset', {},
      el('div', { className: 'grid' },
        label('Given name', field('given')), label('Surname', field('surname')),
        label('Surname at birth', field('maiden')), label('Sex', sex),
        label('Born', field('birth', { placeholder: '12 Mar 1950, or c. 1920' })), label('Birthplace', field('birthPlace')),
        label('Died', field('death')), label('Place of death', field('deathPlace'))),
      el('label', { className: 'check' }, died, ' Has died'),
      label('Notes', field('notes', { rows: 2 }, 'textarea')),
      label('Sources (one per line)', field('sources', { rows: 2, placeholder: 'Birth certificate, or “told by Aunt Mira”' }, 'textarea')),
      el('div', { className: 'photorow' }, preview, label('Photo', file), drop));
    const title = el('h3');
    const box = el('section', { className: 'slot' }, title, existingRow, fields);
    existing.addEventListener('input', () => { fields.disabled = !!existing.value.trim(); });

    let prefilled = '';
    return {
      el: box, title, existing, existingRow, inputs,
      reset(p, url) {
        for (const [f, i] of Object.entries(inputs)) if (i.type === 'checkbox') i.checked = !!(p && p[f]); else i.value = (p && p[f]) || '';
        existing.value = ''; fields.disabled = false; file.value = ''; picked = null; removed = false; prefilled = '';
        photo = (p && p.photo) || '';
        if (url) preview.src = url; else preview.removeAttribute('src');
        paint();
      },
      prefill(surname) { inputs.surname.value = prefilled = surname || ''; },
      /* Nothing typed (a surname we filled in, or the preselected sex, does not count). */
      empty() {
        return !existing.value.trim() && !picked && Object.entries(inputs).every(([f, i]) =>
          i.type === 'checkbox' ? !i.checked : f === 'sex' || !i.value.trim() || (f === 'surname' && i.value.trim() === prefilled));
      },
      read() {
        const data = {};
        for (const [f, i] of Object.entries(inputs)) data[f] = i.type === 'checkbox' ? i.checked : i.value.trim();
        data.photo = removed ? '' : photo;
        return { data, file: picked, typed: existingRow.hidden ? '' : existing.value.trim() };
      }
    };
  }

  window.Forms = { slot, shrink };
})();
