// Copy buttons on commands
document.querySelectorAll('.cmd button').forEach(b => b.addEventListener('click', async () => {
  const code = b.parentElement.querySelector('code');
  try {
    await navigator.clipboard.writeText(code.textContent);
    b.textContent = 'Copied';
  } catch {
    getSelection().selectAllChildren(code);
    b.textContent = 'Press Ctrl+C';
  }
  setTimeout(() => { b.textContent = 'Copy'; }, 2000);
}));

// Home page search: every word typed must match the start of a word in the guide
const q = document.getElementById('q');
if (q) {
  const skip = new Set(['my', 'the', 'a', 'is', 'in', 'on', 'to', 'of', 'and', 'pc', 'i', 'it', 'not', 'with', 'does', 'wont', 'cant', 'problem']);
  const items = [...document.querySelectorAll('.lines li')].map(el => [el, ' ' + el.dataset.words.replace(/[^a-z0-9]+/g, ' ')]);
  const count = document.getElementById('count');
  const filter = () => {
    const words = q.value.toLowerCase().replace(/['’]/g, '').split(/[^a-z0-9]+/).filter(w => w && !skip.has(w));
    let n = 0;
    items.forEach(([el, text]) => {
      const hit = words.every(w => text.includes(' ' + w));
      el.hidden = !hit;
      n += hit;
    });
    document.querySelectorAll('.lines section').forEach(s => s.classList.toggle('empty', !s.querySelector('li:not([hidden])')));
    count.textContent = !words.length ? '' : n ? `${n} ${n === 1 ? 'guide matches' : 'guides match'}` : 'No guide matches. Try one word, such as “printer” or “sound”.';
  };
  q.addEventListener('input', filter);
  document.getElementById('find').addEventListener('submit', e => {
    e.preventDefault();
    const hits = items.filter(([el]) => !el.hidden);
    if (q.value && hits.length === 1) hits[0][0].querySelector('a').click();
  });
  filter();
}
