/* Top 100 AI Interactive Bilingual Portal (Zero-build vanilla ES module) */

const STORAGE_KEYS = {
  lang: "top100ai_lang",
  mode: "top100ai_mode",
  view: "top100ai_view",
};

const DEFAULT_REPO_URL = "https://github.com/konradhanus/top-100-ai";
const CORE_LANGUAGES = ["Python", "TypeScript", "C++", "Rust", "Go"];
const VALID_TABS = new Set(["top_100", "trending", "everyday_ai", "models", "markdown"]);
const VALID_SORTS = new Set(["stars", "growth", "pushed", "newest"]);
const VALID_VIEWS = new Set(["cards", "table"]);
const VALID_MODEL_SOURCES = new Set(["all", "github", "huggingface"]);

const FALLBACK_CATEGORIES = [
  {
    slug: "agents-automation",
    name_en: "AI Agents & Automation",
    name_pl: "Agenci AI i Automatyzacja",
    desc_en: "Autonomous AI agents, orchestration, and workflow automation.",
    desc_pl: "Autonomiczni agenci AI, orkiestracja i automatyzacja zadań.",
    count: 0,
  },
  {
    slug: "chat-assistants",
    name_en: "Chatbots, UI & Everyday Assistants",
    name_pl: "Chatboty, Interfejsy i Asystenci",
    desc_en: "Self-hosted chat interfaces and practical everyday AI apps.",
    desc_pl: "Interfejsy czatu i praktyczne aplikacje AI na co dzień.",
    count: 0,
  },
  {
    slug: "coding-devtools",
    name_en: "Coding & Developer Tools",
    name_pl: "Programowanie i Narzędzia Dev",
    desc_en: "AI coding assistants, terminal agents, and developer tools.",
    desc_pl: "Asystenci programowania, agenci terminalowi i narzędzia dev.",
    count: 0,
  },
  {
    slug: "models-local-llm",
    name_en: "Open Models & Local LLM Runners",
    name_pl: "Otwarte Modele i Lokalne LLM",
    desc_en: "Local inference engines, model runners, and open weights.",
    desc_pl: "Lokalne silniki LLM, runnery i otwarte wagi modeli.",
    count: 0,
  },
  {
    slug: "image-video-audio",
    name_en: "Image, Video & Audio AI",
    name_pl: "AI do Obrazu, Wideo i Dźwięku",
    desc_en: "Image generation, speech synthesis, transcription, and video AI.",
    desc_pl: "Generowanie obrazu, wideo, transkrypcja i synteza mowy.",
    count: 0,
  },
  {
    slug: "rag-productivity",
    name_en: "RAG, Knowledge & Productivity",
    name_pl: "RAG, Wiedza i Produktywność",
    desc_en: "Document retrieval, vector search, and personal knowledge tools.",
    desc_pl: "Wyszukiwanie w dokumentach, RAG i bazy wiedzy.",
    count: 0,
  },
  {
    slug: "frameworks-mlops",
    name_en: "Frameworks, Fine-Tuning & MLOps",
    name_pl: "Frameworki, Trenowanie i MLOps",
    desc_en: "Core ML frameworks, fine-tuning suites, and serving infrastructure.",
    desc_pl: "Frameworki ML, dostrajanie modeli i infrastruktura wdrożeniowa.",
    count: 0,
  },
  {
    slug: "multimodal-vision",
    name_en: "Multimodal, Vision & Robotics",
    name_pl: "Multimodalność, Wizja i Robotyka",
    desc_en: "Vision-language systems, OCR, perception, and robotics.",
    desc_pl: "Systemy wizyjne, OCR, multimodalność i robotyka.",
    count: 0,
  },
];

const I18N = {
  en: {
    docTitle: "Top 100 AI: Daily Open-Source AI Index",
    skipToContent: "Skip to directory",
    subtitle: "Daily GitHub index of open-source AI tools, agents, and models.",
    githubRepo: "GitHub",
    pageTitle: "Open-source AI directory",
    editionNote: "Automated daily snapshot of high-impact AI repositories and open weights.",
    metricUpdated: "Updated",
    metricTracked: "Tracked repos",
    metricTopStars: "Top 100 stars",
    metricSignal: "Growth signal",
    signalSnapshot24h: "24h snapshots",
    signalSnapshot7d: "7d snapshots",
    signalVelocity: "Stars / day",
    topMoverLabel: "Biggest gainers",
    newEntryTag: "New",
    tabTop100: "Top 100",
    tabTrending: "Fastest Growing",
    tabEveryday: "Everyday AI",
    tabModels: "Open Models",
    tabMarkdown: "Markdown Index",
    searchLabel: "Search projects",
    searchPlaceholder: "ollama, agents, voice, rag…",
    sortLabel: "Sort by",
    sortStars: "Stars (Most popular)",
    sortGrowth: "Growth / Velocity",
    sortPushed: "Recently updated",
    sortNewest: "Newest projects",
    languageLabel: "Language",
    langAll: "All languages",
    langOther: "Other",
    viewLabel: "Layout",
    viewCards: "Cards",
    viewTable: "Table",
    allCategories: "All categories",
    resetFilters: "Reset filters",
    showingResults: (shown, total) => `Showing ${shown} of ${total} projects`,
    showingModelsResults: (ghShown, hfShown) =>
      `Showing ${ghShown} GitHub repos and ${hfShown} Hugging Face models`,
    everydayBadge: "Everyday AI",
    websiteBtn: "Docs / Web",
    relatedLabel: "Related:",
    relatedFocusTitle: "Inspect this project in the directory",
    relatedExtTitle: "Open repository on GitHub",
    filterByCategory: (name) => `Filter by ${name}`,
    updatedPrefix: "Updated",
    perDayUnit: "/day",
    colRank: "Rank",
    colProject: "Project",
    colCategory: "Category",
    colStars: "Stars",
    colGrowth: "Growth",
    colMeta: "Stack",
    colModel: "Model",
    colTask: "Task",
    colLikes: "Likes",
    colDownloads: "Downloads",
    modelsAll: "All sources",
    modelsGithub: "GitHub repos",
    modelsHf: "Hugging Face",
    ghModelsHeading: "GitHub open models & local runners",
    hfHeading: "Hugging Face trending open models",
    hfSub: "Live snapshot of open-weight models ranked by Hugging Face trending score.",
    hfEmpty: "No Hugging Face trending models matched this snapshot or query.",
    hfLikesLabel: "likes",
    hfDownloadsLabel: "downloads",
    mdHeading: "Daily Markdown reports on GitHub",
    mdSub: "Every ranking, category file, and daily digest is generated in English and Polish and committed directly to the repository.",
    mdCoreTitle: "Core rankings",
    mdCategoriesTitle: "Category files",
    mdHistoryTitle: "Recent daily digests",
    mdReadmeTitle: "Repository Hub (README)",
    mdReadmeDesc: "Main bilingual index with top previews and category directory.",
    mdTop100Title: "Top 100 AI Projects",
    mdTop100Desc: "Full ranked table of the 100 most starred open-source AI projects.",
    mdTrendingTitle: "Fastest Growing AI Projects",
    mdTrendingDesc: "Rising repositories ordered by 24h/7d delta and star velocity.",
    mdEverydayTitle: "Everyday AI Tools",
    mdEverydayDesc: "Ready-to-use chat interfaces, local runners, and productivity apps.",
    mdModelsTitle: "Open Models & Local Runners",
    mdModelsDesc: "GitHub open-weight runners alongside Hugging Face trending models.",
    mdDailyTitle: (date) => `Daily Digest (${date})`,
    mdDailyDesc: "Snapshot summary, movers, and category counts for the latest run.",
    mdArchiveTitle: "Daily Digest Archive",
    mdArchiveDesc: "Chronological index of all saved daily snapshots.",
    projectsCount: (n) => `${n} projects`,
    errorTitle: "Could not load directory data",
    errorFileProtocol:
      "Browsers block fetching local data.json over file:// URLs. Serve the docs folder over local HTTP:",
    errorGeneric:
      "Could not fetch docs/data.json. Make sure the daily generator has populated data.json and reload.",
    retryLoad: "Retry",
    openRepoFallback: "Browse Markdown on GitHub",
    emptyTitle: "No matching projects",
    emptyDetail: "No entries match the active search query and filters in this view.",
    themeDark: "Dark",
    themeLight: "Light",
    themeToggleAria: (nextMode) =>
      nextMode === "dark" ? "Switch to dark mode" : "Switch to light mode",
    footerNote:
      "Automated daily index of open-source AI repositories and open weights. Static portal served from GitHub Pages.",
    footerReadme: "README (EN)",
    footerDataJson: "data.json",
    footerSource: "Repository",
    noLicense: "No license",
    unknownLang: "Unknown",
  },
  pl: {
    docTitle: "Top 100 AI: Codzienny Indeks Projektów AI",
    skipToContent: "Przejdź do katalogu",
    subtitle: "Codzienny indeks projektów AI, agentów i otwartych modeli z GitHuba.",
    githubRepo: "GitHub",
    pageTitle: "Katalog otwartych projektów AI",
    editionNote: "Automatyczny dzienny przegląd najpopularniejszych repozytoriów AI i otwartych modeli.",
    metricUpdated: "Aktualizacja",
    metricTracked: "Śledzone repo",
    metricTopStars: "Gwiazdki Top 100",
    metricSignal: "Tryb wzrostu",
    signalSnapshot24h: "Migawki 24h",
    signalSnapshot7d: "Migawki 7d",
    signalVelocity: "Gwiazdki / dzień",
    topMoverLabel: "Największe wzrosty",
    newEntryTag: "Nowy",
    tabTop100: "Top 100",
    tabTrending: "Najszybciej rosnące",
    tabEveryday: "AI na co dzień",
    tabModels: "Otwarte modele",
    tabMarkdown: "Raporty MD",
    searchLabel: "Szukaj projektów",
    searchPlaceholder: "ollama, agenci, głos, rag…",
    sortLabel: "Sortowanie",
    sortStars: "Gwiazdki (Najpopularniejsze)",
    sortGrowth: "Wzrost i tempo",
    sortPushed: "Ostatnio aktualizowane",
    sortNewest: "Najnowsze projekty",
    languageLabel: "Język",
    langAll: "Wszystkie języki",
    langOther: "Inne",
    viewLabel: "Widok",
    viewCards: "Karty",
    viewTable: "Tabela",
    allCategories: "Wszystkie kategorie",
    resetFilters: "Wyczyść filtry",
    showingResults: (shown, total) => `Wyświetlono ${shown} z ${total} projektów`,
    showingModelsResults: (ghShown, hfShown) =>
      `Wyświetlono ${ghShown} repozytoriów GitHub i ${hfShown} modeli Hugging Face`,
    everydayBadge: "AI na co dzień",
    websiteBtn: "Strona / Docs",
    relatedLabel: "Powiązane:",
    relatedFocusTitle: "Pokaż ten projekt w katalogu",
    relatedExtTitle: "Otwórz repozytorium na GitHubie",
    filterByCategory: (name) => `Filtruj według: ${name}`,
    updatedPrefix: "Akt.",
    perDayUnit: "/dzień",
    colRank: "Poz.",
    colProject: "Projekt",
    colCategory: "Kategoria",
    colStars: "Gwiazdki",
    colGrowth: "Wzrost",
    colMeta: "Technologia",
    colModel: "Model",
    colTask: "Zadanie",
    colLikes: "Polubienia",
    colDownloads: "Pobrania",
    modelsAll: "Wszystkie źródła",
    modelsGithub: "Repozytoria GitHub",
    modelsHf: "Hugging Face",
    ghModelsHeading: "Otwarte modele i lokalne runnery na GitHubie",
    hfHeading: "Popularne otwarte modele na Hugging Face",
    hfSub: "Bieżący zrzut otwartych modeli uporządkowanych według wskaźnika trendu Hugging Face.",
    hfEmpty: "Brak pasujących modeli Hugging Face dla tego zrzutu lub zapytania.",
    hfLikesLabel: "polubień",
    hfDownloadsLabel: "pobrań",
    mdHeading: "Codzienne raporty Markdown na GitHubie",
    mdSub: "Każdy ranking, plik kategorii i podsumowanie dnia generowane są po angielsku i po polsku prosto do repozytorium.",
    mdCoreTitle: "Główne rankingi",
    mdCategoriesTitle: "Pliki kategorii",
    mdHistoryTitle: "Ostatnie raporty dzienne",
    mdReadmeTitle: "Strona główna repozytorium (README.pl.md)",
    mdReadmeDesc: "Dwujęzyczny hub ze skrótem Top 15, trendami i katalogiem kategorii.",
    mdTop100Title: "Top 100 projektów AI",
    mdTop100Desc: "Pełna tabela 100 najpopularniejszych projektów open-source AI.",
    mdTrendingTitle: "Najszybciej rosnące projekty AI",
    mdTrendingDesc: "Zyskujące repozytoria według przyrostu 24h/7d oraz tempa gwiazdek.",
    mdEverydayTitle: "Narzędzia AI na co dzień",
    mdEverydayDesc: "Gotowe interfejsy czatu, lokalne runnery i aplikacje ułatwiające pracę.",
    mdModelsTitle: "Otwarte modele i lokalne LLM",
    mdModelsDesc: "Repozytoria modeli na GitHubie wraz z trendami z Hugging Face.",
    mdDailyTitle: (date) => `Raport dzienny (${date})`,
    mdDailyDesc: "Podsumowanie dnia, największe wzrosty i statystyki kategorii.",
    mdArchiveTitle: "Archiwum raportów dziennych",
    mdArchiveDesc: "Chronologiczny spis wszystkich zapisanych raportów dziennych.",
    projectsCount: (n) => `${n} proj.`,
    errorTitle: "Nie udało się wczytać danych katalogu",
    errorFileProtocol:
      "Przeglądarki blokują odczyt lokalnego pliku data.json przez protokół file://. Uruchom lokalny serwer HTTP dla katalogu docs:",
    errorGeneric:
      "Nie można pobrać docs/data.json. Upewnij się, że generator wygenerował plik danych i spróbuj ponownie.",
    retryLoad: "Spróbuj ponownie",
    openRepoFallback: "Otwórz raporty Markdown na GitHubie",
    emptyTitle: "Brak pasujących projektów",
    emptyDetail: "Żaden projekt nie spełnia bieżących filtrów i zapytania w tym widoku.",
    themeDark: "Ciemny",
    themeLight: "Jasny",
    themeToggleAria: (nextMode) =>
      nextMode === "dark" ? "Przełącz na tryb ciemny" : "Przełącz na tryb jasny",
    footerNote:
      "Automatyczny codzienny indeks projektów open-source AI i otwartych modeli. Statyczny portal na GitHub Pages.",
    footerReadme: "README (PL)",
    footerDataJson: "data.json",
    footerSource: "Repozytorium",
    noLicense: "Brak licencji",
    unknownLang: "Nieznany",
  },
};

const CATEGORY_ICON_PATHS = {
  "agents-automation":
    '<rect x="4" y="4" width="6" height="6"></rect><rect x="14" y="4" width="6" height="6"></rect><rect x="9" y="14" width="6" height="6"></rect><path d="M7 10v2h10v-2M12 12v2"></path>',
  "chat-assistants":
    '<path d="M21 14a3 3 0 0 1-3 3H8l-5 4V6a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3z"></path>',
  "coding-devtools":
    '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"></path>',
  "models-local-llm":
    '<rect x="5" y="5" width="14" height="14"></rect><path d="M9 1v4M15 1v4M9 19v4M15 19v4M1 9h4M1 15h4M19 9h4M19 15h4"></path>',
  "image-video-audio":
    '<rect x="3" y="4" width="18" height="16"></rect><circle cx="8.5" cy="9.5" r="1.5"></circle><path d="m21 15-5-5-9 10"></path>',
  "rag-productivity":
    '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v18H6.5A2.5 2.5 0 0 1 4 18.5z"></path><path d="M4 18.5A2.5 2.5 0 0 1 6.5 16H20"></path>',
  "frameworks-mlops":
    '<path d="M12 3 3 7.5 12 12l9-4.5z"></path><path d="m3 12 9 4.5 9-4.5"></path><path d="m3 16.5 9 4.5 9-4.5"></path>',
  "multimodal-vision":
    '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"></path><circle cx="12" cy="12" r="2.5"></circle>',
  default: '<rect x="4" y="4" width="16" height="16"></rect><path d="M4 10h16"></path>',
};

const STAR_SVG =
  '<svg class="icon" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2L12 17.3 6.4 20.2l1.1-6.2L3 9.6l6.2-.9z"></path></svg>';

const EXT_SVG =
  '<svg class="icon" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path></svg>';

const state = {
  data: null,
  repoIndex: new Map(),
  categoryMap: new Map(),
  lang: detectInitialLang(),
  mode: detectInitialMode(),
  tab: "top_100",
  category: "all",
  language: "all",
  sort: "stars",
  userPickedSort: false,
  query: "",
  view: detectInitialView(),
  modelsSource: "all",
  highlightedRepo: null,
};

const dom = {};

function detectInitialLang() {
  try {
    const stored = localStorage.getItem(STORAGE_KEYS.lang);
    if (stored === "en" || stored === "pl") return stored;
  } catch (_) {}
  const browserLang = (navigator.language || "").toLowerCase();
  return browserLang.startsWith("pl") ? "pl" : "en";
}

function detectInitialMode() {
  try {
    const stored = localStorage.getItem(STORAGE_KEYS.mode);
    if (stored === "light" || stored === "dark") return stored;
  } catch (_) {}
  if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
    return "dark";
  }
  return "light";
}

function detectInitialView() {
  try {
    const stored = localStorage.getItem(STORAGE_KEYS.view);
    if (stored === "cards" || stored === "table") return stored;
  } catch (_) {}
  return "cards";
}

function readUrlState() {
  const params = new URLSearchParams(window.location.search);
  const lang = params.get("lang");
  if (lang === "en" || lang === "pl") state.lang = lang;

  const mode = params.get("mode");
  if (mode === "light" || mode === "dark") state.mode = mode;

  const tab = params.get("tab");
  if (tab && VALID_TABS.has(tab)) state.tab = tab;

  const cat = params.get("cat");
  if (cat) state.category = cat;

  const codeLang = params.get("code");
  if (codeLang) state.language = codeLang;

  const sort = params.get("sort");
  if (sort && VALID_SORTS.has(sort)) {
    state.sort = sort;
    state.userPickedSort = true;
  } else if (state.tab === "trending") {
    state.sort = "growth";
  }

  const q = params.get("q");
  if (q) state.query = q;

  const view = params.get("view");
  if (view && VALID_VIEWS.has(view)) state.view = view;

  const source = params.get("source");
  if (source && VALID_MODEL_SOURCES.has(source)) state.modelsSource = source;
}

function syncUrlState() {
  try {
    const params = new URLSearchParams();
    if (state.tab !== "top_100") params.set("tab", state.tab);
    if (state.category !== "all") params.set("cat", state.category);
    if (state.language !== "all") params.set("code", state.language);
    if (state.userPickedSort) params.set("sort", state.sort);
    if (state.query.trim()) params.set("q", state.query.trim());
    if (state.view !== "cards") params.set("view", state.view);
    if (state.tab === "models" && state.modelsSource !== "all") {
      params.set("source", state.modelsSource);
    }
    const qs = params.toString();
    const nextUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
    window.history.replaceState(null, "", nextUrl);
  } catch (_) {}
}

function t(key, ...args) {
  const dict = I18N[state.lang] || I18N.en;
  const val = dict[key] !== undefined ? dict[key] : I18N.en[key];
  return typeof val === "function" ? val(...args) : val;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function safeHref(url) {
  if (!url || typeof url !== "string") return "";
  const trimmed = url.trim();
  if (trimmed.startsWith("https://") || trimmed.startsWith("http://")) {
    return trimmed;
  }
  return "";
}

function formatCompact(n) {
  const num = Number(n) || 0;
  if (num >= 1_000_000) return `${(num / 1_000_000).toFixed(num >= 10_000_000 ? 1 : 2)}M`;
  if (num >= 1_000) return `${(num / 1_000).toFixed(num >= 100_000 ? 0 : 1)}k`;
  return num.toLocaleString(state.lang === "pl" ? "pl-PL" : "en-US");
}

function formatFullNumber(n) {
  return (Number(n) || 0).toLocaleString(state.lang === "pl" ? "pl-PL" : "en-US");
}

function formatShortDate(iso) {
  if (!iso || typeof iso !== "string") return "";
  return iso.slice(0, 10);
}

function categoryIconSvg(slug) {
  const inner = CATEGORY_ICON_PATHS[slug] || CATEGORY_ICON_PATHS.default;
  return `<svg class="icon" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${inner}</svg>`;
}

function getCategoryLabel(slug) {
  const cat = state.categoryMap.get(slug);
  if (!cat) return slug;
  return state.lang === "pl" ? cat.name_pl || cat.name_en : cat.name_en;
}

function getRepoDescription(repo) {
  if (state.lang === "pl") {
    return repo.description_pl || repo.description_en || "";
  }
  return repo.description_en || repo.description_pl || "";
}

function formatGrowthDisplay(repo) {
  if (typeof repo.delta_1d === "number" && repo.delta_1d > 0) {
    return {
      text: `+${formatCompact(repo.delta_1d)}/24h`,
      title: `+${formatFullNumber(repo.delta_1d)} (24h)`,
      positive: true,
    };
  }
  if (typeof repo.delta_7d === "number" && repo.delta_7d > 0) {
    return {
      text: `+${formatCompact(repo.delta_7d)}/7d`,
      title: `+${formatFullNumber(repo.delta_7d)} (7d)`,
      positive: true,
    };
  }
  const velocity = Number(repo.stars_per_day) || 0;
  return {
    text: `${velocity.toFixed(velocity >= 100 ? 0 : 1)}${t("perDayUnit")}`,
    title: `${velocity.toFixed(2)} ${t("signalVelocity")}`,
    positive: velocity >= 20,
  };
}

function applyTheme(mode, persist = false) {
  state.mode = mode === "dark" ? "dark" : "light";
  document.documentElement.dataset.mode = state.mode;
  if (persist) {
    try {
      localStorage.setItem(STORAGE_KEYS.mode, state.mode);
    } catch (_) {}
  }
  updateThemeButton();
}

function updateThemeButton() {
  if (!dom.themeToggle) return;
  const nextMode = state.mode === "dark" ? "light" : "dark";
  dom.themeToggle.setAttribute("aria-pressed", String(state.mode === "dark"));
  dom.themeToggle.setAttribute("aria-label", t("themeToggleAria", nextMode));
  dom.themeToggleLabel.textContent = nextMode === "dark" ? t("themeDark") : t("themeLight");
}

function applyLanguage(lang, persist = false) {
  state.lang = lang === "pl" ? "pl" : "en";
  document.documentElement.lang = state.lang;
  document.title = t("docTitle");
  if (persist) {
    try {
      localStorage.setItem(STORAGE_KEYS.lang, state.lang);
    } catch (_) {}
  }

  for (const btn of dom.langSwitcher.querySelectorAll("[data-lang]")) {
    btn.setAttribute("aria-pressed", String(btn.dataset.lang === state.lang));
  }

  for (const el of document.querySelectorAll("[data-i18n]")) {
    const key = el.dataset.i18n;
    const val = t(key);
    if (typeof val === "string") el.textContent = val;
  }

  for (const el of document.querySelectorAll("[data-i18n-placeholder]")) {
    const key = el.dataset.i18nPlaceholder;
    const val = t(key);
    if (typeof val === "string") el.placeholder = val;
  }

  updateThemeButton();
  updateRepoLinks();

  if (state.data) {
    populateLanguageSelect();
    renderEditionBar();
    renderMoversBanner();
    renderActiveTab();
  } else if (dom.stateError && !dom.stateError.hidden) {
    showLoadError();
  }
}

function updateRepoLinks() {
  const repoUrl = safeHref(state.data?.repo_url) || DEFAULT_REPO_URL;
  const readmeFile = state.lang === "pl" ? "README.pl.md" : "README.md";
  if (dom.headerRepoLink) dom.headerRepoLink.href = repoUrl;
  if (dom.errorRepoLink) dom.errorRepoLink.href = `${repoUrl}/blob/main/${readmeFile}`;
  if (dom.footerRepoLink) dom.footerRepoLink.href = repoUrl;
  if (dom.footerReadmeLink) {
    dom.footerReadmeLink.href = `${repoUrl}/blob/main/${readmeFile}`;
    dom.footerReadmeLink.textContent = t("footerReadme");
  }
}

function indexDataset(data) {
  state.data = data;
  state.repoIndex = new Map();
  state.categoryMap = new Map();

  for (const cat of data.categories || []) {
    if (cat?.slug) state.categoryMap.set(cat.slug, cat);
  }

  const lists = [
    data.top_100 || [],
    data.trending || [],
    data.everyday_ai || [],
    data.github_models || [],
  ];
  for (const list of lists) {
    for (const repo of list) {
      if (repo?.full_name && !state.repoIndex.has(repo.full_name)) {
        state.repoIndex.set(repo.full_name, repo);
      }
    }
  }
}

function getTabRepos(tabName) {
  if (!state.data) return [];
  switch (tabName) {
    case "top_100":
      return state.data.top_100 || [];
    case "trending":
      return state.data.trending || [];
    case "everyday_ai":
      return state.data.everyday_ai || [];
    case "models":
      return state.data.github_models || [];
    default:
      return [];
  }
}

function repoMatchesCategory(repo, catSlug) {
  if (catSlug === "all") return true;
  if (repo.category === catSlug) return true;
  return Array.isArray(repo.secondary_categories) && repo.secondary_categories.includes(catSlug);
}

function repoMatchesLanguage(repo, langFilter) {
  if (langFilter === "all") return true;
  if (langFilter === "__other__") {
    return !repo.language || !CORE_LANGUAGES.includes(repo.language);
  }
  return (repo.language || "").toLowerCase() === langFilter.toLowerCase();
}

function repoMatchesQuery(repo, query) {
  if (!query) return true;
  const q = query.toLowerCase();
  const hay = [
    repo.full_name,
    repo.name,
    repo.owner,
    repo.description_en,
    repo.description_pl,
    repo.language,
    repo.category,
    getCategoryLabel(repo.category),
    ...(repo.topics || []),
  ]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();
  return hay.includes(q);
}

function hfMatchesQuery(model, query) {
  if (!query) return true;
  const q = query.toLowerCase();
  const hay = [model.id, model.author, model.name, model.pipeline_tag, ...(model.tags || [])]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();
  return hay.includes(q);
}

function sortRepos(repos) {
  const list = [...repos];
  switch (state.sort) {
    case "growth":
      list.sort((a, b) => {
        const scoreDiff = (Number(b.rising_score) || 0) - (Number(a.rising_score) || 0);
        if (scoreDiff !== 0) return scoreDiff;
        const d1 = (Number(b.delta_1d) || -1) - (Number(a.delta_1d) || -1);
        if (d1 !== 0) return d1;
        return (Number(b.stars_per_day) || 0) - (Number(a.stars_per_day) || 0);
      });
      break;
    case "pushed":
      list.sort((a, b) => String(b.pushed_at || "").localeCompare(String(a.pushed_at || "")));
      break;
    case "newest":
      list.sort((a, b) => String(b.created_at || "").localeCompare(String(a.created_at || "")));
      break;
    case "stars":
    default:
      list.sort((a, b) => (Number(b.stars) || 0) - (Number(a.stars) || 0));
      break;
  }
  return list;
}

function populateLanguageSelect() {
  const allRepos = [...state.repoIndex.values()];
  const freq = new Map();
  for (const repo of allRepos) {
    if (repo.language) {
      freq.set(repo.language, (freq.get(repo.language) || 0) + 1);
    }
  }

  const ordered = [...CORE_LANGUAGES];
  const extras = [...freq.entries()]
    .filter(([lang]) => !CORE_LANGUAGES.includes(lang))
    .sort((a, b) => b[1] - a[1])
    .slice(0, 6)
    .map(([lang]) => lang);

  const options = [
    `<option value="all">${escapeHtml(t("langAll"))}</option>`,
    ...ordered.map(
      (lang) =>
        `<option value="${escapeHtml(lang)}">${escapeHtml(lang)}${
          freq.has(lang) ? ` (${freq.get(lang)})` : ""
        }</option>`
    ),
    ...extras.map(
      (lang) => `<option value="${escapeHtml(lang)}">${escapeHtml(lang)} (${freq.get(lang)})</option>`
    ),
    `<option value="__other__">${escapeHtml(t("langOther"))}</option>`,
  ];

  dom.langFilter.innerHTML = options.join("");
  const hasCurrent = [...dom.langFilter.options].some((opt) => opt.value === state.language);
  dom.langFilter.value = hasCurrent ? state.language : "all";
  if (!hasCurrent) state.language = "all";
}

function renderEditionBar() {
  const data = state.data;
  const stats = data.stats || {};
  dom.statDate.textContent = data.date || formatShortDate(data.generated_at) || "…";
  dom.statDate.setAttribute("datetime", data.date || "");
  dom.statTracked.textContent = formatFullNumber(stats.total_tracked || state.repoIndex.size);
  dom.statStars.textContent = formatCompact(stats.total_stars_top100 || 0);

  if (data.has_24h_delta) {
    dom.statSignal.textContent = t("signalSnapshot24h");
  } else if (data.has_7d_delta) {
    dom.statSignal.textContent = t("signalSnapshot7d");
  } else {
    dom.statSignal.textContent = t("signalVelocity");
  }

  dom.countTop100.textContent = String((data.top_100 || []).length);
  dom.countTrending.textContent = String((data.trending || []).length);
  dom.countEveryday.textContent = String((data.everyday_ai || []).length);
  dom.countModels.textContent = String(
    (data.github_models || []).length + (data.hf_models || []).length
  );
  dom.countMarkdown.textContent = String(7 + (data.categories || []).length);
}

function renderMoversBanner() {
  const movers = state.data?.movers || {};
  const gainers = Array.isArray(movers.biggest_gainers) ? movers.biggest_gainers.slice(0, 4) : [];
  const newEntries = Array.isArray(movers.new_entries) ? movers.new_entries.slice(0, 2) : [];
  if (!gainers.length && !newEntries.length) {
    dom.moversBanner.hidden = true;
    return;
  }

  const seen = new Set();
  const chips = [];

  for (const item of gainers) {
    const fullName = item.full_name || "";
    if (!fullName || seen.has(fullName)) continue;
    seen.add(fullName);
    const shortName = item.name || fullName.split("/")[1] || fullName;
    let badge = "";
    if (typeof item.delta_1d === "number" && item.delta_1d > 0) {
      badge = `+${formatCompact(item.delta_1d)}/24h`;
    } else if (typeof item.stars_per_day === "number" && item.stars_per_day > 0) {
      badge = `${item.stars_per_day.toFixed(1)}${t("perDayUnit")}`;
    }
    chips.push(
      `<button type="button" class="mover-chip" data-focus-repo="${escapeHtml(fullName)}">
        <span>${escapeHtml(shortName)}</span>
        ${badge ? `<span class="mover-delta num">${escapeHtml(badge)}</span>` : ""}
      </button>`
    );
  }

  for (const item of newEntries) {
    const fullName = typeof item === "string" ? item : item.full_name || "";
    if (!fullName || seen.has(fullName)) continue;
    seen.add(fullName);
    const shortName = (typeof item === "object" && item.name) || fullName.split("/")[1] || fullName;
    chips.push(
      `<button type="button" class="mover-chip" data-focus-repo="${escapeHtml(fullName)}">
        <span>${escapeHtml(shortName)}</span>
        <span class="mover-delta">${escapeHtml(t("newEntryTag"))}</span>
      </button>`
    );
  }

  dom.moversBanner.hidden = chips.length === 0;
  dom.moversList.innerHTML = chips.join("");
}

function renderCategoryPills(baseRepos) {
  const categories = state.data?.categories || [];
  const counts = new Map();
  for (const cat of categories) {
    counts.set(cat.slug, 0);
  }
  for (const repo of baseRepos) {
    if (counts.has(repo.category)) {
      counts.set(repo.category, counts.get(repo.category) + 1);
    }
    for (const sec of repo.secondary_categories || []) {
      if (sec !== repo.category && counts.has(sec)) {
        counts.set(sec, counts.get(sec) + 1);
      }
    }
  }

  const allPressed = state.category === "all";
  const pills = [
    `<button type="button" class="cat-pill" data-cat="all" aria-pressed="${allPressed}">
      <span>${escapeHtml(t("allCategories"))}</span>
      <span class="cat-pill-count num">${baseRepos.length}</span>
    </button>`,
    ...categories.map((cat) => {
      const pressed = state.category === cat.slug;
      const label = state.lang === "pl" ? cat.name_pl || cat.name_en : cat.name_en;
      const cnt = counts.get(cat.slug) || 0;
      return `<button type="button" class="cat-pill" data-cat="${escapeHtml(cat.slug)}" aria-pressed="${pressed}">
        ${categoryIconSvg(cat.slug)}
        <span>${escapeHtml(label)}</span>
        <span class="cat-pill-count num">${cnt}</span>
      </button>`;
    }),
  ];

  dom.categoryPills.innerHTML = pills.join("");
}

function renderRelatedHtml(relatedList) {
  if (!Array.isArray(relatedList) || !relatedList.length) return "";
  const items = relatedList
    .slice(0, 4)
    .map((fullName) => {
      const shortName = fullName.includes("/") ? fullName.split("/")[1] : fullName;
      const tracked = state.repoIndex.has(fullName);
      if (tracked) {
        return `<button type="button" class="related-btn" data-focus-repo="${escapeHtml(
          fullName
        )}" title="${escapeHtml(t("relatedFocusTitle"))}">${escapeHtml(shortName)}</button>`;
      }
      const ghHref = `https://github.com/${encodeURI(fullName)}`;
      return `<a class="related-ext" href="${escapeHtml(
        ghHref
      )}" target="_blank" rel="noopener noreferrer" title="${escapeHtml(
        t("relatedExtTitle")
      )}">${escapeHtml(shortName)}</a>`;
    })
    .join("");

  return `<div class="related-row">
    <span class="related-label">${escapeHtml(t("relatedLabel"))}</span>
    ${items}
  </div>`;
}

function renderRepoCards(repos) {
  dom.cardsContainer.innerHTML = repos
    .map((repo, idx) => {
      const displayRank = state.sort === "stars" && state.tab === "top_100" ? repo.rank || idx + 1 : idx + 1;
      const podiumClass = displayRank <= 3 ? " is-podium" : "";
      const highlightClass = state.highlightedRepo === repo.full_name ? " is-highlighted" : "";
      const repoUrl = safeHref(repo.url) || `https://github.com/${encodeURI(repo.full_name)}`;
      const homepageUrl = safeHref(repo.homepage);
      const growth = formatGrowthDisplay(repo);
      const catLabel = getCategoryLabel(repo.category);
      const desc = getRepoDescription(repo);
      const ownerPart = repo.owner ? `<span class="repo-owner">${escapeHtml(repo.owner)}/</span>` : "";
      const repoName = repo.name || repo.full_name;
      const pushedDate = formatShortDate(repo.pushed_at);

      return `<article class="repo-card${highlightClass}" data-repo="${escapeHtml(repo.full_name)}">
        <div class="card-top">
          <div class="card-title-wrap">
            <span class="rank-badge num${podiumClass}">#${displayRank}</span>
            <a class="repo-link" href="${escapeHtml(repoUrl)}" target="_blank" rel="noopener noreferrer">${ownerPart}${escapeHtml(repoName)}</a>
          </div>
          <div class="card-metrics">
            <span class="stat-stars num" title="${escapeHtml(formatFullNumber(repo.stars))} ${escapeHtml(t("colStars"))}">
              ${STAR_SVG}
              <span>${escapeHtml(formatCompact(repo.stars))}</span>
            </span>
            <span class="growth-pill num${growth.positive ? "" : " is-neutral"}" title="${escapeHtml(growth.title)}">${escapeHtml(growth.text)}</span>
          </div>
        </div>

        <p class="repo-desc">${escapeHtml(desc)}</p>

        <div class="card-meta">
          <button type="button" class="inline-cat-btn" data-cat-jump="${escapeHtml(repo.category)}" title="${escapeHtml(t("filterByCategory", catLabel))}">
            ${categoryIconSvg(repo.category)}
            <span>${escapeHtml(catLabel)}</span>
          </button>
          ${repo.everyday_useful ? `<span class="everyday-tag">${escapeHtml(t("everydayBadge"))}</span>` : ""}
          ${repo.language ? `<span class="meta-item">${escapeHtml(repo.language)}</span>` : ""}
          ${repo.license ? `<span class="meta-item">${escapeHtml(repo.license)}</span>` : ""}
          ${pushedDate ? `<span class="meta-item">${escapeHtml(t("updatedPrefix"))} <time class="num">${escapeHtml(pushedDate)}</time></span>` : ""}
          ${
            homepageUrl
              ? `<a class="docs-link" href="${escapeHtml(homepageUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("websiteBtn"))} ${EXT_SVG}</a>`
              : ""
          }
        </div>

        ${renderRelatedHtml(repo.related)}
      </article>`;
    })
    .join("");
}

function renderRepoTable(repos) {
  dom.tableBody.innerHTML = repos
    .map((repo, idx) => {
      const displayRank = state.sort === "stars" && state.tab === "top_100" ? repo.rank || idx + 1 : idx + 1;
      const podiumClass = displayRank <= 3 ? " is-podium" : "";
      const repoUrl = safeHref(repo.url) || `https://github.com/${encodeURI(repo.full_name)}`;
      const homepageUrl = safeHref(repo.homepage);
      const growth = formatGrowthDisplay(repo);
      const catLabel = getCategoryLabel(repo.category);
      const desc = getRepoDescription(repo);
      const ownerPart = repo.owner ? `<span class="repo-owner">${escapeHtml(repo.owner)}/</span>` : "";
      const repoName = repo.name || repo.full_name;
      const relatedHtml =
        Array.isArray(repo.related) && repo.related.length
          ? `<div class="table-related">
              <span class="related-label">${escapeHtml(t("relatedLabel"))}</span>
              ${repo.related
                .slice(0, 3)
                .map((fn) => {
                  const shortName = fn.includes("/") ? fn.split("/")[1] : fn;
                  if (state.repoIndex.has(fn)) {
                    return `<button type="button" class="related-btn" data-focus-repo="${escapeHtml(fn)}">${escapeHtml(shortName)}</button>`;
                  }
                  return `<a class="related-ext" href="https://github.com/${encodeURI(fn)}" target="_blank" rel="noopener noreferrer">${escapeHtml(shortName)}</a>`;
                })
                .join("")}
            </div>`
          : "";

      return `<tr>
        <td class="col-rank"><span class="rank-badge num${podiumClass}">#${displayRank}</span></td>
        <td class="col-project">
          <div class="table-project-head">
            <a class="repo-link" href="${escapeHtml(repoUrl)}" target="_blank" rel="noopener noreferrer">${ownerPart}${escapeHtml(repoName)}</a>
            ${repo.everyday_useful ? `<span class="everyday-tag">${escapeHtml(t("everydayBadge"))}</span>` : ""}
            ${
              homepageUrl
                ? `<a class="docs-link" href="${escapeHtml(homepageUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("websiteBtn"))} ${EXT_SVG}</a>`
                : ""
            }
          </div>
          <p class="table-desc">${escapeHtml(desc)}</p>
          ${relatedHtml}
        </td>
        <td class="col-category">
          <button type="button" class="inline-cat-btn" data-cat-jump="${escapeHtml(repo.category)}" title="${escapeHtml(t("filterByCategory", catLabel))}">
            ${categoryIconSvg(repo.category)}
            <span>${escapeHtml(catLabel)}</span>
          </button>
        </td>
        <td class="col-stars num" data-label="${escapeHtml(t("colStars"))}" title="${escapeHtml(formatFullNumber(repo.stars))}">${escapeHtml(formatCompact(repo.stars))}</td>
        <td class="col-growth" data-label="${escapeHtml(t("colGrowth"))}">
          <span class="growth-pill num${growth.positive ? "" : " is-neutral"}" title="${escapeHtml(growth.title)}">${escapeHtml(growth.text)}</span>
        </td>
        <td class="col-meta">
          <div class="table-stack">
            <span class="table-stack-lang">${escapeHtml(repo.language || t("unknownLang"))}</span>
            <span>${escapeHtml(repo.license || t("noLicense"))}</span>
          </div>
        </td>
      </tr>`;
    })
    .join("");
}

function renderHfModels(models) {
  const showHf =
    state.tab === "models" && (state.modelsSource === "all" || state.modelsSource === "huggingface");
  dom.hfResultsSection.hidden = !showHf;
  if (!showHf) return;

  if (!models.length) {
    dom.hfEmpty.hidden = false;
    dom.hfCardsContainer.hidden = true;
    dom.hfTableContainer.hidden = true;
    return;
  }

  dom.hfEmpty.hidden = true;

  if (state.view === "cards") {
    dom.hfCardsContainer.hidden = false;
    dom.hfTableContainer.hidden = true;
    dom.hfCardsContainer.innerHTML = models
      .map((model, idx) => {
        const href = safeHref(model.url) || `https://huggingface.co/${encodeURI(model.id)}`;
        const authorPart = model.author ? `<span class="repo-owner">${escapeHtml(model.author)}/</span>` : "";
        const tags = (model.tags || [])
          .slice(0, 5)
          .map((tag) => `<span class="hf-tag">${escapeHtml(tag)}</span>`)
          .join("");
        return `<article class="repo-card">
          <div class="card-top">
            <div class="card-title-wrap">
              <span class="rank-badge num${idx < 3 ? " is-podium" : ""}">#${idx + 1}</span>
              <a class="repo-link" href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">${authorPart}${escapeHtml(model.name || model.id)}</a>
            </div>
            <div class="card-metrics">
              <span class="stat-stars num">${escapeHtml(formatCompact(model.likes))} ${escapeHtml(t("hfLikesLabel"))}</span>
              <span class="growth-pill num">${escapeHtml(formatCompact(model.downloads))} ${escapeHtml(t("hfDownloadsLabel"))}</span>
            </div>
          </div>
          <div class="card-meta">
            ${model.pipeline_tag ? `<span class="everyday-tag">${escapeHtml(model.pipeline_tag)}</span>` : ""}
            ${
              model.trending_score
                ? `<span class="meta-item num">score ${escapeHtml(String(model.trending_score))}</span>`
                : ""
            }
          </div>
          ${tags ? `<div class="hf-tags">${tags}</div>` : ""}
        </article>`;
      })
      .join("");
  } else {
    dom.hfCardsContainer.hidden = true;
    dom.hfTableContainer.hidden = false;
    dom.hfTableBody.innerHTML = models
      .map((model, idx) => {
        const href = safeHref(model.url) || `https://huggingface.co/${encodeURI(model.id)}`;
        const authorPart = model.author ? `<span class="repo-owner">${escapeHtml(model.author)}/</span>` : "";
        return `<tr>
          <td class="col-rank"><span class="rank-badge num${idx < 3 ? " is-podium" : ""}">#${idx + 1}</span></td>
          <td class="col-project">
            <a class="repo-link" href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">${authorPart}${escapeHtml(model.name || model.id)}</a>
          </td>
          <td class="col-category">${escapeHtml(model.pipeline_tag || "open-weights")}</td>
          <td class="col-stars num" data-label="${escapeHtml(t("colLikes"))}">${escapeHtml(formatCompact(model.likes))}</td>
          <td class="col-growth num" data-label="${escapeHtml(t("colDownloads"))}">${escapeHtml(formatCompact(model.downloads))}</td>
        </tr>`;
      })
      .join("");
  }
}

function renderMarkdownIndex() {
  const data = state.data;
  const repoUrl = safeHref(data?.repo_url) || DEFAULT_REPO_URL;
  const blobBase = `${repoUrl.replace(/\/$/, "")}/blob/main`;
  const langDir = state.lang === "pl" ? "pl" : "en";
  const readmePath = state.lang === "pl" ? "README.pl.md" : "README.md";
  const currentDate = data?.date || formatShortDate(data?.generated_at) || "latest";

  const coreFiles = [
    {
      title: t("mdReadmeTitle"),
      desc: t("mdReadmeDesc"),
      path: readmePath,
    },
    {
      title: t("mdTop100Title"),
      desc: t("mdTop100Desc"),
      path: `rankings/${langDir}/top-100.md`,
    },
    {
      title: t("mdTrendingTitle"),
      desc: t("mdTrendingDesc"),
      path: `rankings/${langDir}/trending.md`,
    },
    {
      title: t("mdEverydayTitle"),
      desc: t("mdEverydayDesc"),
      path: `rankings/${langDir}/everyday-ai.md`,
    },
    {
      title: t("mdModelsTitle"),
      desc: t("mdModelsDesc"),
      path: `rankings/${langDir}/models.md`,
    },
    {
      title: t("mdDailyTitle", currentDate),
      desc: t("mdDailyDesc"),
      path: `rankings/${langDir}/daily/${currentDate}.md`,
    },
    {
      title: t("mdArchiveTitle"),
      desc: t("mdArchiveDesc"),
      path: `rankings/${langDir}/archive.md`,
    },
  ];

  dom.mdCoreList.innerHTML = coreFiles
    .map(
      (item) => `<li class="md-item">
        <a class="md-link" href="${escapeHtml(`${blobBase}/${item.path}`)}" target="_blank" rel="noopener noreferrer">
          <span class="md-link-main">
            <span class="md-link-title">${escapeHtml(item.title)}</span>
            <span class="md-link-desc">${escapeHtml(item.desc)}</span>
          </span>
          <span class="md-link-path num">${escapeHtml(item.path)}</span>
        </a>
      </li>`
    )
    .join("");

  const categories =
    Array.isArray(data?.categories) && data.categories.length
      ? data.categories
      : FALLBACK_CATEGORIES;
  dom.mdCategoriesList.innerHTML = categories
    .map((cat) => {
      const name = state.lang === "pl" ? cat.name_pl || cat.name_en : cat.name_en;
      const desc = state.lang === "pl" ? cat.desc_pl || cat.desc_en : cat.desc_en;
      const path = `rankings/${langDir}/categories/${cat.slug}.md`;
      return `<li class="md-item">
        <a class="md-link" href="${escapeHtml(`${blobBase}/${path}`)}" target="_blank" rel="noopener noreferrer">
          <span class="md-link-main">
            <span class="md-link-title">${escapeHtml(name)} (${escapeHtml(t("projectsCount", cat.count || 0))})</span>
            <span class="md-link-desc">${escapeHtml(desc)}</span>
          </span>
          <span class="md-link-path num">${escapeHtml(path)}</span>
        </a>
      </li>`;
    })
    .join("");

  const historyDates = [...(data?.history_dates || [])].reverse().slice(0, 14);
  if (historyDates.length) {
    dom.mdHistorySection.hidden = false;
    dom.mdHistoryList.innerHTML = historyDates
      .map((dateStr) => {
        const path = `rankings/${langDir}/daily/${dateStr}.md`;
        return `<li><a class="md-date-link num" href="${escapeHtml(`${blobBase}/${path}`)}" target="_blank" rel="noopener noreferrer">${escapeHtml(dateStr)}</a></li>`;
      })
      .join("");
  } else {
    dom.mdHistorySection.hidden = true;
  }
}

function updateControlsUi() {
  for (const btn of dom.primaryTabs.querySelectorAll("[data-tab]")) {
    const selected = btn.dataset.tab === state.tab;
    btn.setAttribute("aria-selected", String(selected));
    btn.tabIndex = selected ? 0 : -1;
  }

  for (const btn of dom.viewSwitcher.querySelectorAll("[data-view]")) {
    btn.setAttribute("aria-pressed", String(btn.dataset.view === state.view));
  }

  for (const btn of dom.modelsSourceSwitcher.querySelectorAll("[data-source]")) {
    btn.setAttribute("aria-pressed", String(btn.dataset.source === state.modelsSource));
  }

  dom.sortSelect.value = state.sort;
  dom.searchInput.value = state.query;
  dom.searchClear.hidden = !state.query.length;
  dom.langFilter.value = state.language;
}

function renderActiveTab() {
  updateControlsUi();
  syncUrlState();

  const isMarkdown = state.tab === "markdown";
  dom.controlsBand.hidden = isMarkdown;
  dom.panelDirectory.hidden = isMarkdown;
  dom.panelMarkdown.hidden = !isMarkdown;

  if (isMarkdown) {
    renderMarkdownIndex();
    return;
  }

  dom.panelDirectory.setAttribute("aria-labelledby", `tab-${state.tab}`);
  dom.stateLoading.hidden = true;
  dom.stateError.hidden = true;

  const baseRepos = getTabRepos(state.tab);
  renderCategoryPills(baseRepos);

  const trimmedQuery = state.query.trim();
  const filteredRepos = sortRepos(
    baseRepos.filter(
      (repo) =>
        repoMatchesCategory(repo, state.category) &&
        repoMatchesLanguage(repo, state.language) &&
        repoMatchesQuery(repo, trimmedQuery)
    )
  );

  const allHf = state.data?.hf_models || [];
  const filteredHf = allHf.filter((m) => hfMatchesQuery(m, trimmedQuery));

  const isModels = state.tab === "models";
  dom.modelsSubnav.hidden = !isModels;
  const hfOnly = isModels && state.modelsSource === "huggingface";
  dom.categoryPills.hidden = hfOnly;
  dom.langFilter.disabled = hfOnly;
  dom.sortSelect.disabled = hfOnly;
  const showGhSection = !isModels || state.modelsSource === "all" || state.modelsSource === "github";

  const hasFilters =
    state.category !== "all" ||
    state.language !== "all" ||
    trimmedQuery.length > 0 ||
    (isModels && state.modelsSource !== "all");
  dom.resetFilters.hidden = !hasFilters;

  if (isModels) {
    const ghCount = showGhSection ? filteredRepos.length : 0;
    const hfCount = state.modelsSource === "github" ? 0 : filteredHf.length;
    dom.resultsSummary.textContent = t("showingModelsResults", ghCount, hfCount);
  } else {
    dom.resultsSummary.textContent = t("showingResults", filteredRepos.length, baseRepos.length);
  }

  const totalVisible =
    (showGhSection ? filteredRepos.length : 0) +
    (isModels && state.modelsSource !== "github" ? filteredHf.length : 0);

  if (totalVisible === 0) {
    dom.stateEmpty.hidden = false;
    dom.repoResultsSection.hidden = true;
    dom.hfResultsSection.hidden = true;
    return;
  }

  dom.stateEmpty.hidden = true;
  dom.repoResultsSection.hidden = !showGhSection || filteredRepos.length === 0;

  if (showGhSection && filteredRepos.length > 0) {
    dom.repoSectionHeading.hidden = !isModels;
    dom.repoSectionHeading.textContent = t("ghModelsHeading");
    if (state.view === "cards") {
      dom.cardsContainer.hidden = false;
      dom.tableContainer.hidden = true;
      renderRepoCards(filteredRepos);
    } else {
      dom.cardsContainer.hidden = true;
      dom.tableContainer.hidden = false;
      renderRepoTable(filteredRepos);
    }
  } else {
    dom.cardsContainer.hidden = true;
    dom.tableContainer.hidden = true;
  }

  renderHfModels(filteredHf);
}

function focusTrackedRepo(fullName) {
  if (!fullName) return;
  const target = state.repoIndex.get(fullName);
  if (!target) return;

  const inTop100 = (state.data?.top_100 || []).some((r) => r.full_name === fullName);
  const inTrending = (state.data?.trending || []).some((r) => r.full_name === fullName);
  const inEveryday = (state.data?.everyday_ai || []).some((r) => r.full_name === fullName);
  const inModels = (state.data?.github_models || []).some((r) => r.full_name === fullName);

  const currentHasIt = getTabRepos(state.tab).some((r) => r.full_name === fullName);
  if (!currentHasIt) {
    if (inTop100) state.tab = "top_100";
    else if (inTrending) state.tab = "trending";
    else if (inEveryday) state.tab = "everyday_ai";
    else if (inModels) state.tab = "models";
  }

  state.category = "all";
  state.language = "all";
  state.query = fullName;
  state.highlightedRepo = fullName;
  renderActiveTab();
  dom.controlsBand.scrollIntoView({ behavior: "smooth", block: "start" });
}

function resetAllFilters() {
  state.category = "all";
  state.language = "all";
  state.query = "";
  state.highlightedRepo = null;
  state.modelsSource = "all";
  renderActiveTab();
}

function showLoadError() {
  dom.stateLoading.hidden = true;
  dom.stateEmpty.hidden = true;
  dom.repoResultsSection.hidden = true;
  dom.hfResultsSection.hidden = true;
  dom.stateError.hidden = false;

  const isFile = window.location.protocol === "file:";
  dom.errorTitle.textContent = t("errorTitle");
  dom.errorMessage.textContent = isFile ? t("errorFileProtocol") : t("errorGeneric");
  dom.errorCommand.hidden = !isFile;
}

async function loadData() {
  dom.stateError.hidden = true;
  dom.stateEmpty.hidden = true;
  dom.stateLoading.hidden = false;
  dom.repoResultsSection.hidden = true;
  dom.hfResultsSection.hidden = true;

  try {
    const response = await fetch("./data.json", { cache: "no-cache" });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const payload = await response.json();
    if (!payload || typeof payload !== "object") {
      throw new Error("Invalid JSON payload");
    }
    indexDataset(payload);
    populateLanguageSelect();
    updateRepoLinks();
    renderEditionBar();
    renderMoversBanner();
    dom.repoResultsSection.hidden = false;
    renderActiveTab();
  } catch (_) {
    showLoadError();
  }
}

function bindEvents() {
  dom.brandHomeLink.addEventListener("click", (event) => {
    event.preventDefault();
    state.tab = "top_100";
    state.sort = "stars";
    state.userPickedSort = false;
    resetAllFilters();
  });

  dom.langSwitcher.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-lang]");
    if (!btn) return;
    applyLanguage(btn.dataset.lang, true);
  });

  dom.themeToggle.addEventListener("click", () => {
    applyTheme(state.mode === "dark" ? "light" : "dark", true);
  });

  dom.primaryTabs.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-tab]");
    if (!btn) return;
    const nextTab = btn.dataset.tab;
    if (!VALID_TABS.has(nextTab) || nextTab === state.tab) return;
    state.tab = nextTab;
    state.highlightedRepo = null;
    if (!state.userPickedSort) {
      state.sort = nextTab === "trending" ? "growth" : "stars";
    }
    renderActiveTab();
  });

  dom.primaryTabs.addEventListener("keydown", (event) => {
    const tabs = [...dom.primaryTabs.querySelectorAll('[role="tab"]')];
    const currentIndex = tabs.indexOf(document.activeElement);
    if (currentIndex === -1) return;
    let targetIndex = -1;
    if (event.key === "ArrowRight") targetIndex = (currentIndex + 1) % tabs.length;
    else if (event.key === "ArrowLeft") targetIndex = (currentIndex - 1 + tabs.length) % tabs.length;
    else if (event.key === "Home") targetIndex = 0;
    else if (event.key === "End") targetIndex = tabs.length - 1;
    if (targetIndex >= 0) {
      event.preventDefault();
      tabs[targetIndex].focus();
      tabs[targetIndex].click();
    }
  });

  dom.searchInput.addEventListener("input", () => {
    state.query = dom.searchInput.value;
    state.highlightedRepo = null;
    renderActiveTab();
  });

  dom.searchInput.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && state.query) {
      event.preventDefault();
      state.query = "";
      state.highlightedRepo = null;
      renderActiveTab();
    }
  });

  dom.searchClear.addEventListener("click", () => {
    state.query = "";
    state.highlightedRepo = null;
    renderActiveTab();
    dom.searchInput.focus();
  });

  dom.sortSelect.addEventListener("change", () => {
    if (VALID_SORTS.has(dom.sortSelect.value)) {
      state.sort = dom.sortSelect.value;
      state.userPickedSort = true;
      renderActiveTab();
    }
  });

  dom.langFilter.addEventListener("change", () => {
    state.language = dom.langFilter.value || "all";
    renderActiveTab();
  });

  dom.viewSwitcher.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-view]");
    if (!btn) return;
    const nextView = btn.dataset.view;
    if (!VALID_VIEWS.has(nextView) || nextView === state.view) return;
    state.view = nextView;
    try {
      localStorage.setItem(STORAGE_KEYS.view, state.view);
    } catch (_) {}
    renderActiveTab();
  });

  dom.modelsSourceSwitcher.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-source]");
    if (!btn) return;
    const nextSource = btn.dataset.source;
    if (!VALID_MODEL_SOURCES.has(nextSource)) return;
    state.modelsSource = nextSource;
    renderActiveTab();
  });

  dom.categoryPills.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-cat]");
    if (!btn) return;
    const nextCat = btn.dataset.cat;
    state.category = state.category === nextCat && nextCat !== "all" ? "all" : nextCat;
    state.highlightedRepo = null;
    renderActiveTab();
  });

  dom.resetFilters.addEventListener("click", resetAllFilters);
  dom.emptyReset.addEventListener("click", resetAllFilters);
  dom.retryLoad.addEventListener("click", loadData);

  document.addEventListener("click", (event) => {
    const catBtn = event.target.closest("[data-cat-jump]");
    if (catBtn) {
      state.category = catBtn.dataset.catJump;
      state.highlightedRepo = null;
      renderActiveTab();
      dom.controlsBand.scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }

    const focusBtn = event.target.closest("[data-focus-repo]");
    if (focusBtn) {
      focusTrackedRepo(focusBtn.dataset.focusRepo);
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey) return;
    const tag = (document.activeElement?.tagName || "").toLowerCase();
    if (tag === "input" || tag === "textarea" || tag === "select") return;
    if (state.tab === "markdown") return;
    event.preventDefault();
    dom.searchInput.focus();
    dom.searchInput.select();
  });
}

function cacheDom() {
  dom.brandHomeLink = document.getElementById("brand-home-link");
  dom.langSwitcher = document.getElementById("lang-switcher");
  dom.themeToggle = document.getElementById("theme-toggle");
  dom.themeToggleLabel = document.getElementById("theme-toggle-label");
  dom.headerRepoLink = document.getElementById("header-repo-link");
  dom.statDate = document.getElementById("stat-date");
  dom.statTracked = document.getElementById("stat-tracked");
  dom.statStars = document.getElementById("stat-stars");
  dom.statSignal = document.getElementById("stat-signal");
  dom.moversBanner = document.getElementById("movers-banner");
  dom.moversList = document.getElementById("movers-list");
  dom.primaryTabs = document.getElementById("primary-tabs");
  dom.countTop100 = document.getElementById("count-top_100");
  dom.countTrending = document.getElementById("count-trending");
  dom.countEveryday = document.getElementById("count-everyday_ai");
  dom.countModels = document.getElementById("count-models");
  dom.countMarkdown = document.getElementById("count-markdown");
  dom.controlsBand = document.getElementById("controls-band");
  dom.searchInput = document.getElementById("search-input");
  dom.searchClear = document.getElementById("search-clear");
  dom.sortSelect = document.getElementById("sort-select");
  dom.langFilter = document.getElementById("lang-filter");
  dom.viewSwitcher = document.getElementById("view-switcher");
  dom.categoryPills = document.getElementById("category-pills");
  dom.resultsSummary = document.getElementById("results-summary");
  dom.resetFilters = document.getElementById("reset-filters");
  dom.panelDirectory = document.getElementById("panel-directory");
  dom.panelMarkdown = document.getElementById("panel-markdown");
  dom.stateLoading = document.getElementById("state-loading");
  dom.stateError = document.getElementById("state-error");
  dom.errorTitle = document.getElementById("error-title");
  dom.errorMessage = document.getElementById("error-message");
  dom.errorCommand = document.getElementById("error-command");
  dom.errorRepoLink = document.getElementById("error-repo-link");
  dom.retryLoad = document.getElementById("retry-load");
  dom.stateEmpty = document.getElementById("state-empty");
  dom.emptyReset = document.getElementById("empty-reset");
  dom.modelsSubnav = document.getElementById("models-subnav");
  dom.modelsSourceSwitcher = document.getElementById("models-source-switcher");
  dom.repoResultsSection = document.getElementById("repo-results-section");
  dom.repoSectionHeading = document.getElementById("repo-section-heading");
  dom.cardsContainer = document.getElementById("cards-container");
  dom.tableContainer = document.getElementById("table-container");
  dom.tableBody = document.getElementById("table-body");
  dom.hfResultsSection = document.getElementById("hf-results-section");
  dom.hfEmpty = document.getElementById("hf-empty");
  dom.hfCardsContainer = document.getElementById("hf-cards-container");
  dom.hfTableContainer = document.getElementById("hf-table-container");
  dom.hfTableBody = document.getElementById("hf-table-body");
  dom.mdCoreList = document.getElementById("md-core-list");
  dom.mdCategoriesList = document.getElementById("md-categories-list");
  dom.mdHistorySection = document.getElementById("md-history-section");
  dom.mdHistoryList = document.getElementById("md-history-list");
  dom.footerReadmeLink = document.getElementById("footer-readme-link");
  dom.footerRepoLink = document.getElementById("footer-repo-link");
}

function init() {
  cacheDom();
  readUrlState();
  applyTheme(state.mode, false);
  applyLanguage(state.lang, false);
  bindEvents();
  loadData();
}

init();
