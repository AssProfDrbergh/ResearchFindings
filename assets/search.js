(() => {
  const search = document.querySelector('#paper-search');
  if (!search) return;
  const filters = [...document.querySelectorAll('[data-filter]')];
  const cards = [...document.querySelectorAll('.paper-card')];
  const topics = [...document.querySelectorAll('.topic-group')];
  const results = document.querySelector('#results');
  const clear = document.querySelector('#clear-search');
  const noResults = document.querySelector('#no-results');
  const normal = (str) => str.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();
  const data = cards.map(card => ({card, value: normal(card.dataset.search || '')}));
  let filter = 'all';
  function apply() {
    const terms = normal(search.value.trim()).split(/\s+/).filter(Boolean);
    let n=0, findings=0;
    for (const {card,value} of data) {
      const visible=(filter==='all'||card.dataset.group===filter) && terms.every(term=>value.includes(term));
      card.hidden=!visible;
      if (visible) { n++; findings+=Number.parseInt(card.querySelector('.count').textContent, 10); }
    }
    for (const topic of topics) topic.hidden=![...topic.querySelectorAll('.paper-card')].some(card=>!card.hidden);
    results.textContent=n+' '+(n===1?'publication':'publications')+' · '+findings+' '+(findings===1?'finding':'findings');
    noResults.hidden=n!==0;
    clear.hidden=!search.value;
  }
  search.addEventListener('input', apply);
  clear.addEventListener('click',()=>{search.value='';apply();search.focus();});
  for (const btn of filters) btn.addEventListener('click',()=>{
    filter=btn.dataset.filter;
    for(const f of filters) { f.classList.toggle('active',f===btn); f.setAttribute('aria-pressed',String(f===btn)); }
    apply();
  });
  apply();
})();
