(() => {
  const form = document.querySelector("form.search");
  const input = document.getElementById("q");
  const filterBox = form.querySelector(".filters");
  const results = document.getElementById("results");
  const count = document.getElementById("count");
  const hits = document.getElementById("hits");
  const browse = document.getElementById("browse");
  const chosen = { verdict: "", topic: "" };
  const MAX_RESULTS = 50;
  let pagefind = null;
  let latest = 0;

  const load = () => {
    pagefind ??= import("./pagefind/pagefind.js").then(async (module) => {
      await module.init();
      return module;
    });
    return pagefind;
  };

  const escapeHtml = (text) =>
    String(text).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

  const line = (data) => {
    const value = data.filters?.verdict?.[0];
    const word = value
      ? `<span class="v v-${value.toLowerCase()}">${escapeHtml(value)}</span>`
      : '<span class="v">Problem</span>';
    const topic = data.filters?.topic?.[0];
    const note = topic ? ` <span class="note">${escapeHtml(topic)}</span>` : "";
    return `<li>${word}<span><a href="${escapeHtml(data.url)}">${escapeHtml(data.meta.title)}</a>${note}</span></li>`;
  };

  const summary = (query, shown, total) => {
    const about = query ? ` for “${escapeHtml(query)}”` : "";
    if (total === 0) {
      return `Nothing found${about}. Tried it yourself? <a href="${escapeHtml(form.dataset.add)}">Add a record</a>.`;
    }
    const more = total > shown ? `, first ${shown} shown` : "";
    return `${total} result${total === 1 ? "" : "s"}${about}${more}`;
  };

  const update = async () => {
    const ticket = ++latest;
    const query = input.value.trim();
    const filters = Object.fromEntries(Object.entries(chosen).filter(([, value]) => value));
    const searching = query !== "" || Object.keys(filters).length > 0;
    browse.hidden = searching;
    results.hidden = !searching;
    if (!searching) {
      count.textContent = "";
      hits.innerHTML = "";
      return;
    }
    try {
      const module = await load();
      const search = await module.debouncedSearch(query || null, { filters }, 120);
      if (search === null || ticket !== latest) return;
      const data = await Promise.all(search.results.slice(0, MAX_RESULTS).map((result) => result.data()));
      if (ticket !== latest) return;
      if (!query) data.sort((a, b) => a.meta.title.localeCompare(b.meta.title));
      count.innerHTML = summary(query, data.length, search.results.length);
      hits.innerHTML = data.map(line).join("");
    } catch (error) {
      count.textContent = "Search could not load. It needs the site served over http(s), not opened as a file.";
      hits.innerHTML = "";
    }
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    hits.querySelector("a")?.focus();
  });
  input.addEventListener("focus", () => load().catch(() => {}), { once: true });
  input.addEventListener("input", update);
  filterBox.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const group = button.closest(".filter");
    chosen[group.dataset.filter] = button.dataset.value;
    for (const other of group.querySelectorAll("button")) {
      other.setAttribute("aria-pressed", String(other === button));
    }
    update();
  });
  window.addEventListener("pageshow", () => {
    if (input.value.trim()) update();
  });
  filterBox.hidden = false;
})();
