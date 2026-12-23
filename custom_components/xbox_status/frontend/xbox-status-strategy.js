/* Dashboard of the Xbox Status integration for Home Assistant.
 *
 * A dashboard strategy (custom:xbox-status) that builds its view from the entities of the
 * integration, and three cards: the overall status with what is reported right now, the services
 * with their features, and the footer. No other card is needed, and nothing is loaded from other
 * sites.
 *
 * Text from Microsoft (features, devices, messages) goes through esc() before it becomes HTML.
 */

const DOMAIN = "xbox_status";
const OVERVIEW_TYPE = "xbox-status-overview";
const SERVICES_TYPE = "xbox-status-services";
const SUPPORT_TYPE = "xbox-status-support";
const SUPPORT_LINKS = {
  github: "https://github.com/sponsors/DarthSonic",
  kofi: "https://ko-fi.com/darthsonic",
};
// The services in the order of Microsoft's page, by the translation keys of their sensors.
const SERVICE_ICONS = {
  account: "mdi:account-circle-outline",
  safety: "mdi:shield-account-outline",
  store: "mdi:cart-outline",
  social: "mdi:account-group-outline",
  sharing: "mdi:share-variant-outline",
  devices: "mdi:router-network",
  multiplayer: "mdi:account-multiple-outline",
  cloud_gaming: "mdi:cloud-outline",
  support: "mdi:lifebuoy",
  games: "mdi:gamepad-variant-outline",
  apps: "mdi:apps",
};
const STATE_ICONS = {
  operational: "mdi:check-circle",
  limited: "mdi:alert-circle",
  disrupted: "mdi:alert-circle",
  major_outage: "mdi:close-octagon",
  maintenance: "mdi:wrench",
  unknown: "mdi:help-circle",
};

/* --- texts ------------------------------------------------------------------------ */

const TEXT = {
  en: {
    title: "Xbox Status",
    setup:
      "**Xbox Status is not set up yet.**\n\n[Add the integration]" +
      "(https://my.home-assistant.io/redirect/config_flow_start/?domain=xbox_status), then reload this page.",
    state: {
      operational: "Up and running", limited: "Limited", disrupted: "Disrupted",
      major_outage: "Major outage", maintenance: "Maintenance", unknown: "Unknown",
    },
    services: "Services",
    allGood: "All services are up and running",
    problems: "Problems with {n} services",
    problemsOne: "Problems with 1 service",
    upkeep: "Maintenance of {n} services",
    upkeepOne: "Maintenance of 1 service",
    unavailable: "The status cannot be read right now",
    partial: "Microsoft gives no status for some services",
    unavailableHint: "This says nothing about the Xbox network itself. The next try follows on its own.",
    source: "As reported by Microsoft",
    page: "Microsoft's status page",
    since: "since {time}",
    until: "expected until {time}",
    features: "{n} features",
    featuresOne: "1 feature",
    affected: "{n} of {total} affected",
    history: "History",
    support: { github: "Sponsor me on GitHub", kofi: "Support me on Ko-fi" },
  },
  de: {
    title: "Xbox Status",
    setup:
      "**Xbox Status ist noch nicht eingerichtet.**\n\n[Füge die Integration hinzu]" +
      "(https://my.home-assistant.io/redirect/config_flow_start/?domain=xbox_status) und lade diese Seite neu.",
    state: {
      operational: "In Betrieb", limited: "Eingeschränkt", disrupted: "Gestört",
      major_outage: "Größerer Ausfall", maintenance: "Wartung", unknown: "Unbekannt",
    },
    services: "Dienste",
    allGood: "Alle Dienste sind in Betrieb",
    problems: "Störung bei {n} Diensten",
    problemsOne: "Störung bei 1 Dienst",
    upkeep: "Wartung bei {n} Diensten",
    upkeepOne: "Wartung bei 1 Dienst",
    unavailable: "Der Status lässt sich gerade nicht abrufen",
    partial: "Für einzelne Dienste nennt Microsoft keinen Status",
    unavailableHint: "Über das Xbox-Netzwerk selbst sagt das nichts. Der nächste Versuch folgt von allein.",
    source: "Nach Angaben von Microsoft",
    page: "Statusseite von Microsoft",
    since: "seit {time}",
    until: "voraussichtlich bis {time}",
    features: "{n} Funktionen",
    featuresOne: "1 Funktion",
    affected: "{n} von {total} betroffen",
    history: "Verlauf",
    support: { github: "Sponsor me on GitHub", kofi: "Support me on Ko-fi" },
  },
  fr: {
    title: "Xbox Status",
    setup:
      "**Xbox Status n’est pas encore configuré.**\n\n[Ajoutez l’intégration]" +
      "(https://my.home-assistant.io/redirect/config_flow_start/?domain=xbox_status), puis rechargez cette page.",
    state: {
      operational: "Opérationnel", limited: "Limité", disrupted: "Perturbé",
      major_outage: "Panne majeure", maintenance: "Maintenance", unknown: "Inconnu",
    },
    services: "Services",
    allGood: "Tous les services sont opérationnels",
    problems: "Problèmes sur {n} services",
    problemsOne: "Problème sur 1 service",
    upkeep: "Maintenance de {n} services",
    upkeepOne: "Maintenance de 1 service",
    unavailable: "L’état ne peut pas être lu pour le moment",
    partial: "Microsoft n’indique pas l’état de certains services",
    unavailableHint: "Cela ne dit rien du réseau Xbox lui-même. Le prochain essai se fait tout seul.",
    source: "Selon Microsoft",
    page: "Page d’état de Microsoft",
    since: "depuis {time}",
    until: "fin prévue : {time}",
    features: "{n} fonctions",
    featuresOne: "1 fonction",
    affected: "{n} sur {total} touchées",
    history: "Historique",
    support: { github: "Sponsor me on GitHub", kofi: "Support me on Ko-fi" },
  },
  es: {
    title: "Xbox Status",
    setup:
      "**Xbox Status aún no está configurado.**\n\n[Añade la integración]" +
      "(https://my.home-assistant.io/redirect/config_flow_start/?domain=xbox_status) y recarga esta página.",
    state: {
      operational: "Operativo", limited: "Limitado", disrupted: "Con problemas",
      major_outage: "Interrupción grave", maintenance: "Mantenimiento", unknown: "Desconocido",
    },
    services: "Servicios",
    allGood: "Todos los servicios están operativos",
    problems: "Problemas en {n} servicios",
    problemsOne: "Problemas en 1 servicio",
    upkeep: "Mantenimiento de {n} servicios",
    upkeepOne: "Mantenimiento de 1 servicio",
    unavailable: "Ahora mismo no se puede leer el estado",
    partial: "Microsoft no indica el estado de algunos servicios",
    unavailableHint: "Esto no dice nada de la propia red de Xbox. El próximo intento se hace solo.",
    source: "Según Microsoft",
    page: "Página de estado de Microsoft",
    since: "desde {time}",
    until: "fin previsto: {time}",
    features: "{n} funciones",
    featuresOne: "1 función",
    affected: "{n} de {total} afectadas",
    history: "Historial",
    support: { github: "Sponsor me on GitHub", kofi: "Support me on Ko-fi" },
  },
  it: {
    title: "Xbox Status",
    setup:
      "**Xbox Status non è ancora configurato.**\n\n[Aggiungi l’integrazione]" +
      "(https://my.home-assistant.io/redirect/config_flow_start/?domain=xbox_status), poi ricarica questa pagina.",
    state: {
      operational: "Operativo", limited: "Limitato", disrupted: "Con problemi",
      major_outage: "Interruzione grave", maintenance: "Manutenzione", unknown: "Sconosciuto",
    },
    services: "Servizi",
    allGood: "Tutti i servizi sono operativi",
    problems: "Problemi in {n} servizi",
    problemsOne: "Problemi in 1 servizio",
    upkeep: "Manutenzione di {n} servizi",
    upkeepOne: "Manutenzione di 1 servizio",
    unavailable: "Al momento non è possibile leggere lo stato",
    partial: "Microsoft non indica lo stato di alcuni servizi",
    unavailableHint: "Questo non dice nulla della rete Xbox stessa. Il prossimo tentativo avviene da solo.",
    source: "Secondo Microsoft",
    page: "Pagina di stato di Microsoft",
    since: "inizio: {time}",
    until: "fine prevista: {time}",
    features: "{n} funzioni",
    featuresOne: "1 funzione",
    affected: "{n} su {total} interessate",
    history: "Cronologia",
    support: { github: "Sponsor me on GitHub", kofi: "Support me on Ko-fi" },
  },
};
// The status page in the language of the texts.
const PAGE_LOCALES = { en: "en-US", de: "de-DE", fr: "fr-FR", es: "es-ES", it: "it-IT" };

function languageOf(hass) {
  return hass?.locale?.language || hass?.language || "en";
}

function textLanguage(hass) {
  const language = languageOf(hass).split("-")[0];
  return TEXT[language] ? language : "en";
}

function texts(hass) {
  return TEXT[textLanguage(hass)];
}

function fill(text, values) {
  return text.replace(/\{(\w+)\}/g, (match, key) => (key in values ? values[key] : match));
}

function counted(T, key, n) {
  return n === 1 ? T[`${key}One`] : fill(T[key], { n });
}

/* --- finding the entities --------------------------------------------------------- */

function ownEntities(hass) {
  // { "sensor.overall": entity_id, … }; the integration has one entry at most.
  const found = {};
  for (const entityId of Object.keys(hass?.entities || {}).sort()) {
    const entity = hass.entities[entityId];
    if (entity.platform !== DOMAIN || !entity.translation_key) continue;
    found[`${entityId.split(".")[0]}.${entity.translation_key}`] ??= entityId;
  }
  return found;
}

function readServices(hass) {
  // The services that have a sensor, with what the cards show of them.
  const own = ownEntities(hass);
  const services = [];
  for (const key of Object.keys(SERVICE_ICONS)) {
    const entityId = own[`sensor.${key}`];
    const stateObj = hass?.states?.[entityId];
    if (!stateObj) continue;
    const attributes = stateObj.attributes || {};
    services.push({
      key,
      entityId,
      name: hass.entities[entityId].name || attributes.friendly_name || key,
      state: STATE_ICONS[stateObj.state] ? stateObj.state : "unknown",
      available: stateObj.state !== "unavailable",
      affected: attributes.affected_features || [],
      incidents: attributes.incidents || [],
      features: attributes.features || [],
    });
  }
  return services;
}

function isAffected(service) {
  return !["operational", "unknown"].includes(service.state);
}

/* --- HTML ------------------------------------------------------------------------- */

const ESCAPES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ESCAPES[c]);
}

function icon(name, cls = "") {
  return `<ha-icon class="${cls}" icon="${name}" aria-hidden="true"></ha-icon>`;
}

function formatTime(value, hass, now = new Date()) {
  // The time alone for today, else with the day.
  const date = new Date(value || NaN);
  if (Number.isNaN(date.getTime())) return "";
  const options = { hour: "2-digit", minute: "2-digit" };
  if (hass?.locale?.time_format === "12") options.hour12 = true;
  if (hass?.locale?.time_format === "24") options.hourCycle = "h23";
  if (hass?.locale?.time_zone === "server" && hass?.config?.time_zone) {
    options.timeZone = hass.config.time_zone;
  }
  const day = { day: "2-digit", month: "2-digit", timeZone: options.timeZone };
  try {
    const language = languageOf(hass);
    const dayText = date.toLocaleDateString(language, day);
    const today = dayText === now.toLocaleDateString(language, day);
    // "1:00 PM", but "01:00", as in the rest of Home Assistant.
    if (new Intl.DateTimeFormat(language, options).resolvedOptions().hour12) options.hour = "numeric";
    const time = date.toLocaleTimeString(language, options);
    return today ? time : `${dayText} ${time}`;
  } catch (err) {
    return date.toISOString().slice(0, 16).replace("T", " ");
  }
}

function pill(state, T) {
  return `<span class="pill ${state}">${icon(STATE_ICONS[state])}${esc(T.state[state])}</span>`;
}

function pageLink(hass, T) {
  const url = `https://support.xbox.com/${PAGE_LOCALES[textLanguage(hass)]}/xbox-live-status`;
  return `<a href="${url}" target="_blank" rel="noreferrer noopener">${esc(T.page)}</a>`;
}

function incidentsHtml(service, T, hass) {
  // Features with the same report become one entry: an outage often hits several at once.
  const groups = new Map();
  for (const incident of service.incidents) {
    const { since, estimated_end: end, message, devices } = incident;
    const id = JSON.stringify([since, end, message, devices]);
    if (!groups.has(id)) groups.set(id, { since, end, message, devices: devices || [], features: [] });
    const { features } = groups.get(id);
    if (!features.includes(incident.feature)) features.push(incident.feature);
  }
  const named = new Set(service.incidents.map((incident) => incident.feature));
  const rest = service.affected.filter((name) => !named.has(name));
  if (rest.length) groups.set("", { devices: [], features: rest });
  return [...groups.values()].map((group) => {
    const since = formatTime(group.since, hass);
    const end = formatTime(group.end, hass);
    const times = [
      since && fill(T.since, { time: since }), end && fill(T.until, { time: end }),
    ].filter(Boolean).join(" · ");
    return (
      `<div class="incident"><div class="what">${group.features.map(esc).join(", ")}</div>` +
      (times ? `<div class="when">${esc(times)}</div>` : "") +
      (group.message ? `<div class="message">${esc(group.message)}</div>` : "") +
      (group.devices.length
        ? `<div class="chips">${group.devices.map((d) => `<span class="chip">${esc(d)}</span>`).join("")}</div>`
        : "") +
      `</div>`
    );
  }).join("");
}

function overviewHtml(services, T, hass) {
  const known = services.some((service) => service.state !== "unknown");
  const affected = services.filter(isAffected);
  const outages = affected.filter((service) => service.state !== "maintenance");
  let state = "operational";
  let headline = T.allGood;
  if (!known) {
    state = "unknown";
    headline = T.unavailable;
  } else if (outages.length) {
    const order = ["limited", "disrupted", "major_outage"];
    state = order[Math.max(...outages.map((service) => order.indexOf(service.state)))];
    headline = counted(T, "problems", outages.length);
  } else if (affected.length) {
    state = "maintenance";
    headline = counted(T, "upkeep", affected.length);
  } else if (services.some((service) => service.state === "unknown")) {
    // Nothing is reported, but not every service has a status: not "all" of them then.
    state = "unknown";
    headline = T.partial;
  }
  const hint = known ? `${esc(T.source)} · ${pageLink(hass, T)}` : esc(T.unavailableHint);
  return (
    `<div class="hero ${state}">${icon(STATE_ICONS[state], "big")}` +
    `<div><h2>${esc(headline)}</h2><p>${hint}</p></div></div>` +
    affected.map((service) =>
      `<section class="report ${service.state}"><header>` +
      `${icon(SERVICE_ICONS[service.key])}<h3>${esc(service.name)}</h3>${pill(service.state, T)}</header>` +
      `${incidentsHtml(service, T, hass)}</section>`).join("")
  );
}

function serviceHtml(service, T, open) {
  const affected = new Set(service.affected);
  const total = service.features.length;
  let count = "";
  if (total) {
    count = affected.size
      ? fill(T.affected, { n: affected.size, total }) : counted(T, "features", total);
  }
  // What is affected comes first.
  const features = [
    ...service.features.filter((name) => affected.has(name)),
    ...service.features.filter((name) => !affected.has(name)),
  ];
  const items = features.map((name) => {
    const state = affected.has(name) && isAffected(service) ? service.state : "operational";
    const shown = service.state === "unknown" ? "unknown" : state;
    return `<li class="${shown}">${icon(STATE_ICONS[shown])}<span>${esc(name)}</span></li>`;
  });
  return (
    `<details class="service ${service.state}" data-key="${service.key}"${open ? " open" : ""}>` +
    `<summary>${icon(SERVICE_ICONS[service.key], "own")}` +
    `<span class="name">${esc(service.name)}<small>${esc(T.state[service.state])}` +
    `${count ? ` · ${esc(count)}` : ""}</small></span>` +
    `${icon(STATE_ICONS[service.state], "state")}</summary>` +
    `<ul>${items.join("")}</ul>` +
    `<button type="button" class="history" data-entity="${esc(service.entityId)}">` +
    `${icon("mdi:history")}${esc(T.history)}</button></details>`
  );
}

/* --- cards ------------------------------------------------------------------------ */

const COLORS = `
  :host { display: block; }
  .operational { --tone: var(--success-color, #43a047); }
  .limited, .disrupted { --tone: var(--warning-color, #ffa600); }
  .major_outage { --tone: var(--error-color, #db4437); }
  .maintenance { --tone: var(--info-color, #039be5); }
  .unknown { --tone: var(--secondary-text-color, #727272); }
  a { color: var(--primary-color); }
`;

const OVERVIEW_STYLE = `${COLORS}
  ha-card { overflow: hidden; }
  .hero {
    display: flex; align-items: center; gap: 16px; padding: 20px;
    background: color-mix(in srgb, var(--tone) 14%, transparent);
  }
  .hero .big { --mdc-icon-size: 48px; color: var(--tone); flex: none; }
  h2, h3, p { margin: 0; }
  h2 { font-size: 22px; font-weight: 500; line-height: 1.25; }
  .hero p { margin-top: 4px; color: var(--secondary-text-color); font-size: 14px; line-height: 1.4; }
  .report { padding: 16px 20px; border-top: 1px solid var(--divider-color); }
  .report header { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; }
  .report header > ha-icon { color: var(--secondary-text-color); }
  h3 { font-size: 16px; font-weight: 500; }
  .pill {
    display: inline-flex; align-items: center; gap: 4px; padding: 2px 10px 2px 6px;
    border-radius: 12px; font-size: 13px; line-height: 20px;
    background: color-mix(in srgb, var(--tone) 18%, transparent);
  }
  .pill ha-icon { --mdc-icon-size: 16px; color: var(--tone); }
  .incident { margin: 10px 0 0 34px; line-height: 1.45; }
  .what { font-weight: 500; }
  .when { color: var(--secondary-text-color); font-size: 14px; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
  .chip {
    padding: 1px 9px; border-radius: 10px; font-size: 12px; line-height: 18px;
    border: 1px solid var(--divider-color); color: var(--secondary-text-color);
  }
`;

const SERVICES_STYLE = `${COLORS}
  .services {
    display: grid; gap: 8px; align-items: start; grid-auto-flow: dense;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));
  }
  .service { display: block; }
  /* An open service takes the whole width, so it leaves no gap next to it. */
  ha-card:has(details[open]) { grid-column: 1 / -1; }
  ha-card { border-left: 4px solid var(--tone); overflow: hidden; }
  summary {
    display: flex; align-items: center; gap: 12px; padding: 12px; cursor: pointer;
    list-style: none;
  }
  summary::-webkit-details-marker { display: none; }
  summary:focus-visible, .history:focus-visible {
    outline: 2px solid var(--primary-color); outline-offset: -2px; border-radius: 8px;
  }
  .own { color: var(--secondary-text-color); flex: none; }
  .state { color: var(--tone); flex: none; }
  .name { flex: 1; min-width: 0; font-weight: 500; line-height: 1.3; }
  small { display: block; font-size: 13px; font-weight: 400; color: var(--secondary-text-color); }
  ul { list-style: none; margin: 0; padding: 0 12px 4px; font-size: 14px; line-height: 1.4; columns: 240px; }
  li { display: flex; gap: 8px; padding: 3px 0; break-inside: avoid; }
  li ha-icon { --mdc-icon-size: 18px; color: var(--tone); flex: none; }
  .history {
    display: inline-flex; align-items: center; gap: 6px; margin: 4px 6px 8px; padding: 6px;
    border: 0; background: none; color: var(--primary-color); font: inherit; font-size: 14px;
    cursor: pointer;
  }
  .history ha-icon { --mdc-icon-size: 18px; }
`;

class XboxStatusCard extends HTMLElement {
  // Draws only when a sensor of the integration or the language changed.
  setConfig(config) {
    this._config = config || {};
    this._seen = null;
  }

  set hass(hass) {
    this._hass = hass;
    const own = ownEntities(hass);
    const seen = [
      texts(hass),
      ...Object.keys(SERVICE_ICONS).flatMap((key) => {
        const id = own[`sensor.${key}`];
        return [hass.states?.[id], hass.entities?.[id]?.name];
      }),
    ];
    if (this._seen && seen.every((value, i) => value === this._seen[i])) return;
    this._seen = seen;
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
      this.listen?.();
    }
    this.shadowRoot.innerHTML = this.html(readServices(hass), texts(hass), hass);
  }

  getGridOptions() {
    return { columns: "full", rows: "auto" };
  }
}

class XboxStatusOverviewCard extends XboxStatusCard {
  html(services, T, hass) {
    return `<style>${OVERVIEW_STYLE}</style><ha-card>${overviewHtml(services, T, hass)}</ha-card>`;
  }

  getCardSize() {
    return 3;
  }

  static getStubConfig() {
    return {};
  }
}

class XboxStatusServicesCard extends XboxStatusCard {
  listen() {
    this._open = new Set();
    // "toggle" does not bubble, so it is caught on the way down.
    this.shadowRoot.addEventListener("toggle", (event) => {
      const { key } = event.target.dataset;
      if (event.target.open) this._open.add(key);
      else this._open.delete(key);
    }, true);
    this.shadowRoot.addEventListener("click", (event) => {
      const button = event.target.closest?.(".history");
      if (!button) return;
      this.dispatchEvent(new CustomEvent("hass-more-info", {
        bubbles: true, composed: true, detail: { entityId: button.dataset.entity },
      }));
    });
  }

  html(services, T) {
    const cards = services.map((service) =>
      `<ha-card class="${service.state}">${serviceHtml(service, T, this._open?.has(service.key))}</ha-card>`);
    return `<style>${SERVICES_STYLE}</style><div class="services">${cards.join("")}</div>`;
  }

  getCardSize() {
    return 6;
  }

  static getStubConfig() {
    return {};
  }
}

/* --- footer card: links to support the project ---------------------------------- */

// Octicons' heart-fill (MIT, GitHub Inc.), as on the button of the README.
const HEART =
  "M7.655 14.916v-.001h-.002l-.006-.003-.018-.01a22.066 22.066 0 0 1-3.744-2.584C2.045 " +
  "10.731 0 8.35 0 5.5 0 2.836 2.086 1 4.25 1 5.797 1 7.153 1.802 8 3.02 8.847 1.802 10.203 " +
  "1 11.75 1 13.914 1 16 2.836 16 5.5c0 2.85-2.044 5.231-3.886 6.818a22.094 22.094 0 0 " +
  "1-3.433 2.48 20.11 20.11 0 0 1-.31.17l-.018.01-.008.004a.75.75 0 0 1-.69 0Z";

function supportHtml(T) {
  // The two buttons of the README, drawn here: the dashboard loads nothing from other sites.
  const link = (key, mark) =>
    `<a class="sponsor ${key}" href="${SUPPORT_LINKS[key]}" target="_blank" ` +
    `rel="noreferrer noopener">${mark}${esc(T.support[key])}</a>`;
  return (
    `<div class="support">` +
    link("github", `<svg viewBox="0 0 16 16" aria-hidden="true"><path d="${HEART}"/></svg>`) +
    link("kofi", icon("mdi:coffee")) +
    `</div>`
  );
}

const SUPPORT_STYLE = `
  :host { display: block; }
  .support {
    display: flex; flex-wrap: wrap; justify-content: center; align-items: center;
    gap: 10px 12px; padding: 18px 8px 6px; border-top: 1px solid var(--divider-color);
  }
  .sponsor {
    box-sizing: border-box; display: inline-flex; align-items: center; gap: 8px;
    height: 30px; padding: 0 14px 0 12px; border-radius: 8px; white-space: nowrap;
    color: #202020; text-decoration: none; font-size: 15px; font-weight: 600; line-height: 1;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial,
      sans-serif;
  }
  .sponsor:hover { filter: brightness(1.07); }
  .sponsor:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .github { background: #ea4aaa; }
  .github svg { width: 19px; height: 19px; fill: #fff; }
  .kofi { background: #72a4f2; }
  .kofi ha-icon { --mdc-icon-size: 20px; color: #fff; }
`;

class XboxStatusSupportCard extends HTMLElement {
  setConfig(config) {
    this._config = config || {};
  }

  set hass(hass) {
    const T = texts(hass);
    if (this._texts === T) return; // drawn once per language
    this._texts = T;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${SUPPORT_STYLE}</style>${supportHtml(T)}`;
  }

  getCardSize() {
    return 1;
  }

  getGridOptions() {
    return { columns: "full", rows: "auto" };
  }
}

/* --- the strategy ----------------------------------------------------------------- */

const COLUMNS = 4;

class XboxStatusDashboardStrategy extends HTMLElement {
  static getCreateSuggestions(hass) {
    return { title: texts(hass).title, icon: "mdi:lan-check" };
  }

  static async generate(config, hass) {
    const T = texts(hass);
    const wide = (cards) => ({ type: "grid", column_span: COLUMNS, cards });
    const full = (type) => ({ type: `custom:${type}`, grid_options: { columns: "full" } });
    const view = {
      title: T.title, path: "status", type: "sections", max_columns: COLUMNS, sections: [],
    };
    if (ownEntities(hass)["sensor.overall"]) {
      view.sections.push(
        wide([full(OVERVIEW_TYPE)]),
        wide([
          { type: "heading", heading: T.services, heading_style: "title", icon: "mdi:lan" },
          full(SERVICES_TYPE),
        ]),
      );
    } else {
      view.sections.push(wide([{ type: "markdown", content: T.setup }]));
    }
    if (config.sponsor !== false) view.sections.push(wide([full(SUPPORT_TYPE)]));
    return { title: config.title || T.title, views: [view] };
  }
}

// Building blocks, for the tests of this file.
XboxStatusOverviewCard.render = {
  readServices, overviewHtml, serviceHtml, supportHtml, formatTime, texts, all: TEXT,
  services: Object.keys(SERVICE_ICONS), states: Object.keys(STATE_ICONS),
};

/* --- registration ----------------------------------------------------------------- */

const DOCUMENTATION = "https://github.com/DarthSonic/ha-xbox-status#dashboard";

if (!customElements.get(OVERVIEW_TYPE)) {
  customElements.define(OVERVIEW_TYPE, XboxStatusOverviewCard);
  customElements.define(SERVICES_TYPE, XboxStatusServicesCard);
  // Not in the card picker: it is the footer of the dashboard.
  customElements.define(SUPPORT_TYPE, XboxStatusSupportCard);
  customElements.define("ll-strategy-dashboard-xbox-status", XboxStatusDashboardStrategy);
  window.customCards = window.customCards || [];
  window.customCards.push(
    {
      type: OVERVIEW_TYPE,
      name: "Xbox Status overview",
      description: "The overall status of the Xbox network and what is reported right now.",
      preview: true,
      documentationURL: DOCUMENTATION,
    },
    {
      type: SERVICES_TYPE,
      name: "Xbox Status services",
      description: "Every Xbox service with its status; a click opens its features.",
      preview: true,
      documentationURL: DOCUMENTATION,
    },
  );
  window.customStrategies = window.customStrategies || [];
  window.customStrategies.push({
    type: "xbox-status",
    strategyType: "dashboard",
    name: "Xbox Status",
    description: "Whether the Xbox network is up: the overall status, reported outages and every service.",
    documentationURL: DOCUMENTATION,
  });
}
