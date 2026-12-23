// Runs the dashboard strategy and the cards' HTML builders outside a browser.
// Usage: node render_strategy.mjs <strategy.js> <input.json>
//   input: { hass, config }; prints the results as JSON.
import { readFileSync } from "node:fs";
import vm from "node:vm";

const [, , strategyPath, inputPath] = process.argv;
const input = JSON.parse(readFileSync(inputPath, "utf8"));
const elements = {};
const context = {
  HTMLElement: class {},
  customElements: {
    get: (name) => elements[name],
    define: (name, cls) => {
      elements[name] = cls;
    },
  },
  console,
};
context.window = context;
vm.createContext(context);
vm.runInContext(readFileSync(strategyPath, "utf8"), context, { filename: strategyPath });

const { hass } = input;
const R = elements["xbox-status-overview"].render;
const T = R.texts(hass);
const services = R.readServices(hass);
const result = {
  dashboard: await elements["ll-strategy-dashboard-xbox-status"].generate(input.config || {}, hass),
  overview: R.overviewHtml(services, T, hass),
  services: Object.fromEntries(services.map((s) => [s.key, R.serviceHtml(s, T, false)])),
  support: R.supportHtml(T),
  times: (input.times || []).map(([value, now]) => R.formatTime(value, hass, new Date(now))),
  texts: R.all,
  keys: R.services,
  states: R.states,
  elements: Object.keys(elements),
};
process.stdout.write(JSON.stringify(result));
