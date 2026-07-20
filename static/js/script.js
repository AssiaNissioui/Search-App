const form = document.getElementById("search-form");
const input = document.getElementById("search-input");
const statusEl = document.getElementById("status");
const metaEl = document.getElementById("results-meta");
const resultsEl = document.getElementById("results");
const emptyEl = document.getElementById("empty-state");

function formatPrice(value) {
  return new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 0 }).format(value) + " DH";
}

function hide(el) { el.hidden = true; el.innerHTML = ""; }
function show(el) { el.hidden = false; }

function renderMeta(data) {
  metaEl.innerHTML = `
    <span class="results-meta__count">${data.count} resultat${data.count > 1 ? "s" : ""}</span>
    ${data.cheapest_price ? `<span class="results-meta__cheapest">meilleur prix : ${formatPrice(data.cheapest_price)}</span>` : ""}
    <span class="results-meta__stores">${data.stores_searched.join(" · ")}</span>
  `;
  show(metaEl);
}

function renderResults(data) {
  if (!data.results.length) {
    show(emptyEl);
    return;
  }

  const lowest = data.results[0].price;

  resultsEl.innerHTML = data.results.map(p => {
    const isBest = p.price === lowest;
    return `
      <article class="card ${isBest ? "card--best" : ""}">
        ${isBest ? '<span class="card__ribbon">Meilleur prix</span>' : ""}
        <span class="card__store">${escapeHtml(p.store)}</span>
        <h3 class="card__title">${escapeHtml(p.title)}</h3>
        <div class="card__price">${formatPrice(p.price)}</div>
        <span class="card__stock ${p.in_stock ? "" : "card__stock--out"}">
          ${p.in_stock ? "En stock" : "Rupture de stock"}
        </span>
        ${p.url && p.url !== "#" ? `<a class="card__link" href="${p.url}" target="_blank" rel="noopener">Voir l'offre &rarr;</a>` : ""}
      </article>
    `;
  }).join("");

  show(resultsEl);
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

async function runSearch(query) {
  hide(metaEl);
  hide(resultsEl);
  hide(emptyEl);
  show(statusEl);
  statusEl.textContent = `Recherche de "${query}" sur plusieurs boutiques...`;

  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
    const data = await res.json();

    if (!res.ok) {
      statusEl.textContent = data.error || "Une erreur est survenue.";
      return;
    }

    hide(statusEl);
    renderMeta(data);
    renderResults(data);
  } catch (err) {
    statusEl.textContent = "Impossible de contacter le serveur.";
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const query = input.value.trim();
  if (query) runSearch(query);
});
