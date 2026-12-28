// Fetches the model and its baked light. main.js starts this before the 3D code
// itself has arrived, so both travel at the same time.
// File sizes keep the percentage honest when the server sends no length.
const FILES = { model: ['assets/lab.glb', 1355952], books: ['assets/books.json', 47615], room: ['assets/light_room.webp', 173654], hall: ['assets/light_hall.webp', 77582], table: ['assets/light_table.webp', 40684] };

export async function download(onProgress) {
  const total = Object.values(FILES).reduce((sum, [, size]) => sum + size, 0);
  const got = {};
  const report = () => onProgress(Math.min(Object.values(got).reduce((a, b) => a + b, 0) / total, 1));
  const entries = await Promise.all(Object.entries(FILES).map(async ([key, [url, length]]) => {
    let size = length;
    let answer = await fetch(url);
    // Hosts that refuse .glb (claude.ai artifacts) carry the model as base64 in JSON.
    const packed = !answer.ok && key === 'model';
    if (packed) { answer = await fetch(`${url}.json`); size = Math.round(size * 4 / 3); }
    if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
    const reader = answer.body.getReader(), parts = [];
    got[key] = 0;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      parts.push(value);
      got[key] = Math.min(got[key] + value.length * length / size, length);
      report();
    }
    got[key] = length;
    report();
    const file = new Blob(parts);
    if (!packed) return [key, file];
    const text = atob(JSON.parse(await file.text())[0]);
    return [key, new Blob([Uint8Array.from(text, (c) => c.charCodeAt(0))])];
  }));
  return Object.fromEntries(entries);
}
