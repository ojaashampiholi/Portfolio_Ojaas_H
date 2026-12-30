// Local, progressive enhancement for the statically rendered portfolio blog.
const normalize = value => String(value ?? '').normalize('NFKD').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();

export function matchesArticle(article, {topic = '', format = '', q = ''} = {}) {
  const words = normalize(q).split(/\s+/).filter(Boolean);
  const haystack = normalize(article.search);
  return (!topic || article.topics.includes(topic))
    && (!format || article.format === format)
    && words.every(word => haystack.includes(word));
}

export function readFilters(params, allowedTopics, allowedFormats) {
  const topic = params.get('topic') ?? '';
  const format = params.get('format') ?? '';
  return {
    topic: allowedTopics.includes(topic) ? topic : '',
    format: allowedFormats.includes(format) ? format : '',
    q: (params.get('q') ?? '').slice(0, 200),
    sort: params.get('sort') === 'oldest' ? 'oldest' : 'newest',
  };
}

function init() {
  const panel = document.querySelector('[data-blog-filters]');
  const list = document.querySelector('[data-blog-list]');
  if (!panel || !list) return;
  const query = panel.querySelector('[data-search]');
  const format = panel.querySelector('[data-format]');
  const sort = panel.querySelector('[data-sort]');
  const reset = panel.querySelector('[data-clear]');
  const status = document.querySelector('[data-result-count]');
  const empty = document.querySelector('[data-empty-results]');
  const buttons = [...panel.querySelectorAll('[data-topic]')];
  const cards = [...list.querySelectorAll('[data-article]')].map(node => ({
    node, topics: JSON.parse(node.dataset.topics), format: node.dataset.format, search: node.dataset.search
  }));
  const allowedTopics = buttons.map(button => button.dataset.topic);
  const allowedFormats = [...format.options].map(option => option.value);
  let topic = '';
  function render(updateUrl = true) {
    const state = {topic, format: format.value, q: query.value.trim(), sort: sort.value};
    let count = 0;
    for (const article of cards) {
      const match = matchesArticle(article, state);
      article.node.hidden = !match;
      count += Number(match);
    }
    for (const article of state.sort === 'oldest' ? [...cards].reverse() : cards) list.append(article.node);
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.topic === topic)));
    status.textContent = count === 1 ? '1 article' : `${count} articles`;
    empty.hidden = count !== 0;
    reset.hidden = !(topic || state.format || state.q || state.sort !== 'newest');
    if (updateUrl) {
      const url = new URL(window.location.href);
      for (const name of ['topic', 'format', 'q', 'sort']) url.searchParams.delete(name);
      if (topic) url.searchParams.set('topic', topic);
      if (state.format) url.searchParams.set('format', state.format);
      if (state.q) url.searchParams.set('q', state.q);
      if (state.sort === 'oldest') url.searchParams.set('sort', 'oldest');
      window.history.replaceState(null, '', url);
    }
  }
  function restore() {
    const state = readFilters(new URLSearchParams(window.location.search), allowedTopics, allowedFormats);
    topic = state.topic; format.value = state.format; query.value = state.q; sort.value = state.sort;
    render(false);
  }
  buttons.forEach(button => button.addEventListener('click', () => { topic = button.dataset.topic; render(); }));
  query.addEventListener('input', () => render());
  format.addEventListener('change', () => render());
  sort.addEventListener('change', () => render());
  reset.addEventListener('click', () => { topic = ''; format.value = ''; query.value = ''; sort.value = 'newest'; render(); query.focus(); });
  list.addEventListener('click', event => {
    const link = event.target.closest('[data-topic-link]');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault(); topic = link.dataset.topicLink; render();
    buttons.find(button => button.dataset.topic === topic)?.focus();
  });
  window.addEventListener('popstate', restore);
  restore();
  panel.removeAttribute('inert');
}
if (typeof document !== 'undefined') init();
