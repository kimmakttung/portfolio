// 메일 주소 복사
for (const b of document.querySelectorAll('[data-copy]')) {
  if (!navigator.clipboard) continue;
  b.hidden = false;
  const label = b.textContent;
  b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); } catch { return; }
    b.textContent = b.dataset.done;
    setTimeout(() => { b.textContent = label; }, 2000);
  });
}
// 언어 메뉴는 바깥을 누르거나 Esc로 닫는다
const lang = document.querySelector('.lang');
if (lang) {
  document.addEventListener('click', ev => { if (!lang.contains(ev.target)) lang.open = false; });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && lang.open) { lang.open = false; lang.firstElementChild.focus(); } });
}
