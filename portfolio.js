(() => {
  const panel = document.getElementById('demo-panel');
  if (!panel) return;
  const tablist = document.querySelector('.demo-tabs');
  const archive = panel.closest('details');
  const tabs = [...tablist.querySelectorAll('a[data-product]')];
  const open = document.getElementById('open-dashboard');
  const load = document.getElementById('load-dashboard');
  const label = document.getElementById('browser-label');
  const title = document.getElementById('selected-demo');
  const status = document.getElementById('demo-status');
  const mount = document.getElementById('demo-frame-mount');
  const langLink = document.querySelector('a.lang-link');
  const pt = document.documentElement.lang.toLowerCase().startsWith('pt');
  const messages = pt ? {
    idle: 'O site da demonstração só é acessado se você a carregar ou abrir o link.',
    loading: 'Solicitando a demonstração ao site externo…',
    open: 'Se a demonstração não aparecer, abra o site original em outra aba.',
    failed: 'A demonstração não respondeu. Tente de novo ou abra o site original.',
    load: 'Carregar demonstração aqui', close: 'Fechar demonstração',
  } : {
    idle: 'No demo site is contacted until you load it or follow a link.',
    loading: 'Requesting the demo from its host…',
    open: 'If the demo does not appear, open the original site in a new tab.',
    failed: 'The demo did not respond. Try again or open the original site.',
    load: 'Load demo here', close: 'Close demo',
  };
  const hosts = {
    signalpath: 'signalpath-growth-intelligence.pages.dev',
    aisleflow: 'aisleflow-retail-planning.pages.dev',
    clearline: 'clearline-semantic-lab.amateei1957.chatgpt.site',
    portsignal: 'portsignal-decision-operations.amateei1957.chatgpt.site',
    metriclab: 'metric-lab-conferencia-relatorios.amateei1957.chatgpt.site',
    marginops: 'app.hex.tech',
  };
  function destination(tab, attribute) {
    if (!tab || !Object.hasOwn(hosts, tab.dataset.product)) return null;
    try {
      const u = new URL(tab.getAttribute(attribute));
      return u.protocol === 'https:' && u.host === hosts[tab.dataset.product] && !u.username && !u.password ? u : null;
    } catch { return null; }
  }
  const available = tabs.filter(tab => destination(tab, 'href') && destination(tab, 'data-dashboard'));
  if (!available.length) return;

  let selected, frame = null, timeout;
  function reset(text = messages.idle) {
    clearTimeout(timeout);
    const old = frame;
    frame = null;
    old?.remove();
    load.textContent = messages.load;
    load.setAttribute('aria-expanded', 'false');
    status.textContent = text;
  }
  function setSelection(tab, changeHistory = false) {
    if (!tab) return;
    if (selected !== tab) reset();
    selected = tab;
    for (const link of available) {
      const active = link === tab;
      link.classList.toggle('active', active);
      link.setAttribute('aria-selected', String(active));
      link.tabIndex = active ? 0 : -1;
    }
    panel.setAttribute('aria-labelledby', tab.id);
    title.textContent = tab.querySelector('strong').textContent;
    label.textContent = destination(tab, 'href').host;
    open.href = destination(tab, 'href').href;
    const current = new URL(location.href);
    if (changeHistory && current.searchParams.get('demo') !== tab.dataset.product) {
      current.searchParams.set('demo', tab.dataset.product);
      history.pushState(null, '', current);
    }
    if (langLink) {
      const alternate = new URL(langLink.href);
      if (alternate.origin === location.origin) {
        if (current.searchParams.has('demo')) alternate.searchParams.set('demo', tab.dataset.product);
        else alternate.searchParams.delete('demo');
        langLink.href = alternate.href;
      }
    }
  }
  function restore() {
    const url = new URL(location.href);
    const slug = url.searchParams.get('demo');
    const requested = available.find(tab => tab.dataset.product === slug);
    if (archive && (requested || url.hash === '#' + archive.id)) archive.open = true;
    setSelection(requested || available[0]);
  }
  tablist.setAttribute('role', 'tablist');
  panel.setAttribute('role', 'tabpanel');
  available.forEach((tab, index) => {
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', panel.id);
    tab.addEventListener('click', event => {
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      setSelection(tab, true);
    });
    tab.addEventListener('keydown', event => {
      const next = {
        ArrowRight: (index + 1) % available.length,
        ArrowLeft: (index + available.length - 1) % available.length,
        Home: 0, End: available.length - 1, ' ': index,
      }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      available[next].focus();
      setSelection(available[next], true);
    });
  });
  load.hidden = false;
  load.addEventListener('click', () => {
    if (frame) { reset(); return; }
    const url = destination(selected, 'data-dashboard');
    if (!url) return;
    const next = document.createElement('iframe');
    next.id = 'dashboard-frame';
    next.title = selected.dataset.title;
    next.referrerPolicy = 'no-referrer';
    next.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-downloads');
    next.setAttribute('allow', "camera 'none'; microphone 'none'; geolocation 'none'");
    const fail = () => { if (frame === next) reset(messages.failed); };
    next.addEventListener('error', fail, { once: true });
    next.addEventListener('load', () => {
      if (frame !== next) return;
      clearTimeout(timeout);
      // Cross-origin load does not prove the host permits embedding or the app works.
      status.textContent = messages.open;
    }, { once: true });
    frame = next;
    load.textContent = messages.close;
    load.setAttribute('aria-expanded', 'true');
    status.textContent = messages.loading;
    timeout = setTimeout(fail, 12000);
    next.src = url.href;
    mount.replaceChildren(next);
  });
  archive?.addEventListener('toggle', () => { if (!archive.open) reset(); });
  window.addEventListener('popstate', restore);
  window.addEventListener('hashchange', restore);
  restore();
})();
