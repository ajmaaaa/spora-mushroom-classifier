const glyphs = {
  gallery: '<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Zm0 9 8-4.5m-8 4.5L4 7.5m8 4.5V21m-4-11.3 8-4.5"/>',
  info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5m0-8.5v.1"/>',
  camera: '<path d="M4 7h4l2-3h4l2 3h4v13H4z"/><circle cx="12" cy="13" r="3.5"/>',
  compare: '<path d="M11 3v18M3 6h5v12H3zM15 6h6v12h-6z"/>',
  audio: '<path d="M4 10h4l4-4v12l-4-4H4zM15 9c2 1 2 5 0 6m3-8c3 2 3 8 0 10"/>',
  pause: '<path d="M8 5v14M16 5v14"/>',
  close: '<path d="m6 6 12 12M18 6 6 18"/>',
  controls: '<path d="M4 6h9m4 0h3M4 12h3m4 0h9M4 18h11m4 0h1"/><path d="M13 4h4v4h-4zM7 10h4v4H7zm8 6h4v4h-4z"/>',
  rotate: '<path d="M19 10a7.5 7.5 0 1 0-.8 6M19 5v5h-5"/>',
  labels: '<path d="M4 6h10l6 6-6 6H4zM8 9v6m-2-2h4"/>',
  reset: '<path d="M8 4H4v4m12-4h4v4m0 8v4h-4m-8 0H4v-4m5-4h6m-3-3v6"/>',
  classify: '<path d="M9 3h6v5l4 8a3 3 0 0 1-2.7 4.3H7.7A3 3 0 0 1 5 16l4-8V3Z"/><path d="M8 3h8M7 15h10"/>'
};

export const icon = name => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${glyphs[name]}</svg>`;
export const action = (glyph, text) => `${icon(glyph)}<span>${text}</span>`;
