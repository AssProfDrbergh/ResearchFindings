(() => {
  const status=document.querySelector('#copy-status');
  for (const button of document.querySelectorAll('[data-copy]')) {
    button.addEventListener('click', async () => {
      const text=button.dataset.copy;
      let success=false;
      try { await navigator.clipboard.writeText(text); success=true; }
      catch {
        const area=document.createElement('textarea');
        area.value=text; area.style.position='fixed'; area.style.left='-9999px'; document.body.append(area);
        area.select(); try { success=document.execCommand('copy'); } catch {} area.remove();
      }
      if(status) status.textContent=success?'Citation copied.':'Copy unavailable; select the sentence and copy it manually.';
      if(success){button.textContent='Copied';setTimeout(()=>button.textContent='Copy',1400);}
    });
  }
})();
