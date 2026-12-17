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
  const STEM_MIN_LENGTH = 5;
  const SUFFIXES = ["ing", "ed", "es", "e", "s"];

  const words = (text) =>
    text.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? [];
  const unique = (text) => [...new Set(words(text))];

  // Query words only: "rescale", "rescaled" and "rescaling" all become "rescal", which then matches each of them.
  const stem = (term) => {
    if (term.length < STEM_MIN_LENGTH) return term;
    const suffix = SUFFIXES.find((end) => term.endsWith(end));
    return suffix ? term.slice(0, -suffix.length) : term;
  };

  // Fields in ranking order: title, then also_searched_as, then everything else.
  const pages = JSON.parse(document.getElementById("search-index").textContent).map((page) => {
    const rest = [page.verdict, page.topic, page.problem, ...page.authors, page.text].join(" ");
    return {
      ...page,
      fields: [unique(page.title), unique(page.also.join(" ")), unique(rest)],
      all: words([page.title, ...page.also, rest].join(" ")),
    };
  });

  const rank = (page, terms) => {
    const counts = page.fields.map(() => 0);
    for (const term of terms) {
      const field = page.fields.findIndex((list) => list.some((word) => word.startsWith(term)));
      if (field === -1) return null;
      counts[field] += 1;
    }
    const occurrences = terms.reduce((sum, term) => sum + page.all.filter((word) => word.startsWith(term)).length, 0);
    return { counts, occurrences };
  };

  const byRank = (a, b) =>
    b.score.counts[0] - a.score.counts[0] ||
    b.score.counts[1] - a.score.counts[1] ||
    b.score.occurrences - a.score.occurrences ||
    a.page.title.localeCompare(b.page.title);

  const escapeHtml = (text) =>
    String(text).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

  const line = (page) => {
    const word = page.verdict
      ? `<span class="v v-${page.verdict.toLowerCase()}">${escapeHtml(page.verdict)}</span>`
      : '<span class="v">Problem</span>';
    const note = page.topic ? ` <span class="note">${escapeHtml(page.topic)}</span>` : "";
    return `<li>${word}<span><a href="${escapeHtml(page.url)}">${escapeHtml(page.title)}</a>${note}</span></li>`;
  };

  const summary = (query, shown, total) => {
    const about = query ? ` for “${escapeHtml(query)}”` : "";
    if (total === 0) {
      return `Nothing found${about}. Tried it yourself? <a href="${escapeHtml(form.dataset.add)}">Add a record</a>.`;
    }
    const more = total > shown ? `, first ${shown} shown` : "";
    return `${total} result${total === 1 ? "" : "s"}${about}${more}`;
  };

  const update = () => {
    const query = input.value.trim();
    const filters = Object.entries(chosen).filter(([, value]) => value);
    const searching = query !== "" || filters.length > 0;
    browse.hidden = searching;
    results.hidden = !searching;
    if (!searching) {
      count.textContent = "";
      hits.innerHTML = "";
      return;
    }
    const terms = words(query).map(stem);
    const found = pages
      .filter((page) => filters.every(([name, value]) => page[name] === value))
      .map((page) => ({ page, score: rank(page, terms) }))
      .filter((match) => match.score !== null);
    // The index is newest first; with no words to rank by, results keep that order.
    if (terms.length > 0) found.sort(byRank);
    const shown = found.slice(0, MAX_RESULTS).map((match) => match.page);
    count.innerHTML = summary(query, shown.length, found.length);
    hits.innerHTML = shown.map(line).join("");
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    hits.querySelector("a")?.focus();
  });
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
