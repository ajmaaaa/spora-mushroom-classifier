import { action, icon } from './icons.js';

const main = document.querySelector('#main');
const escape = value => String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[ch]));
const asset = path => `../${path}`;
const posters = {
  'Coprinopsis atramentaria': 'posters/tinta.webp',
  'Coprinus comatus': 'posters/shaggy.webp',
};
window.addEventListener('message', event => {
  if (event.data !== 'spora-preview-visible') return;
  for (const frame of main.querySelectorAll('.model-stage iframe')) {
    if (event.source === frame.contentWindow) frame.parentElement.classList.add('ready');
  }
});
async function load(file) {
  const result = await fetch(asset(file));
  if (!result.ok) throw new Error(`Tidak dapat membaca ${file}.`);
  return result.json();
}

try {
  const [catalog, consumption] = await Promise.all(['catalog.json','consumption.json'].map(load));
  const selectedTags = new Set();
  let pairId = catalog.pairs[0].id;
  let filterOpen = false;

   function stage(item) {
     const poster = posters[item.scientific];
     return `<div class="model-stage${poster ? ' has-poster' : ''}">${poster ? `<img src="${asset(poster)}" alt="Pratinjau ${escape(item.name)}"><small>Gambar pratinjau. Model interaktif memerlukan WebGL.</small>` : ''}<iframe src="${asset(item.model)}?compact=1" title="${escape(item.name)} 3D" sandbox="allow-scripts"></iframe></div>`;
   }

   function identity(item) {
     const status = consumption[item.scientific];
     return `<strong>${escape(item.name)}</strong><em>${escape(item.scientific)}</em><span class="model-status ${status.tone}">${escape(status.label)}</span>`;
   }

   function gallery(comparing = false) {
     const matches = catalog.pairs.filter(pair => [...selectedTags].every(tag => pair.tags.includes(tag)));
     const pair = matches.find(p => p.id === pairId) ?? matches[0];
     if (pair) pairId = pair.id;
     const menu = `<details class="gallery-menu"${filterOpen ? ' open' : ''}><summary class="model-action icon-action" aria-label="Katalog" title="Katalog">${icon('gallery')}</summary><div class="gallery-menu-body">${pair ? `<label for="pair">Pasangan jamur (${matches.length})</label><select id="pair">${matches.map(p => `<option value="${p.id}"${p.id === pairId ? ' selected' : ''}>${escape(p.left.name)} dan ${escape(p.right.name)}</option>`).join('')}</select>` : ''}<p>Saring menurut ciri</p><div class="tags">${catalog.tags.map(tag => `<label><input type="checkbox" value="${escape(tag)}"${selectedTags.has(tag) ? ' checked' : ''}>${escape(tag)}</label>`).join('')}</div></div></details>`;
     if (!pair) {
       main.innerHTML = `${menu}<p class="gallery-empty" role="status">Tidak ada pasangan dengan semua ciri yang dipilih.</p>`;
     } else {
       const items = comparing ? [pair.left, pair.right] : [pair.left];
       const heading = comparing ? `<button class="model-action" id="back-model" type="button">${action('close','Kembali')}</button>` : menu;
       const status = consumption[pair.left.scientific];
       const notesLabel = comparing ? 'Lihat pembeda' : 'Tentang jamur ini';
       main.innerHTML = `${heading}<div class="model-panes${comparing ? ' two' : ''}">${items.map(item => `<figure>${stage(item)}<figcaption>${identity(item)}</figcaption></figure>`).join('')}</div><section class="model-footer"><details><summary class="model-action icon-action" aria-label="${notesLabel}" title="${notesLabel}">${icon('info')}</summary><div class="model-notes"><p>${escape(comparing ? pair.difference : pair.similarity)}</p>${items.map(item => `<p><a href="${consumption[item.scientific].url}">Rujukan status ${escape(item.name)}</a></p>`).join('')}<a href="${pair.source_url}">Rujukan perbandingan</a><p>${escape(comparing ? 'Ilustrasi tidak menentukan keamanan konsumsi.' : status.detail)}</p></div></details><div class="model-actions"><button id="listen" class="model-action" type="button">${action('audio','Dengarkan')}</button>${comparing ? '' : `<button id="compare" class="model-action" type="button">${action('compare','Bandingkan')}</button>`}</div><audio id="narration" preload="none" src="${asset(pair.audio)}"></audio></section>`;
       const compare = document.querySelector('#compare');
       if (compare) compare.onclick = () => gallery(true);
       const back = document.querySelector('#back-model');
       if (back) back.onclick = () => gallery();
       const listen = document.querySelector('#listen');
       const player = document.querySelector('#narration');
       listen.onclick = async () => {
         if (!player.paused) { player.pause(); return; }
         try { await player.play(); } catch { listen.textContent = 'Audio gagal dimuat'; }
       };
       player.onplay = () => { listen.innerHTML = action('pause','Jeda audio'); };
       player.onpause = player.onended = () => { listen.innerHTML = action('audio','Dengarkan'); };
     }
     const filter = document.querySelector('.gallery-menu');
     if (!filter) return;
     filter.ontoggle = () => { filterOpen = filter.open; };
     const select = filter.querySelector('#pair');
     if (select) select.onchange = e => { pairId = e.target.value; filterOpen = false; gallery(); };
     filter.querySelectorAll('input').forEach(input => input.onchange = () => {
       if (input.checked) selectedTags.add(input.value);
       else selectedTags.delete(input.value);
       filterOpen = true;
       gallery();
     });
   }

  gallery();
} catch (err) {
  main.textContent = `Spora tidak dapat dimuat. ${err.message}`;
}
