// k6: the same mix as the Locust file. Options (users, duration, thresholds) come from results/k6-options.json,
// written by `make load` from thresholds/<stage>.json.
import http from "k6/http";
import {check, sleep} from "k6";

const config = JSON.parse(open("../results/k6-options.json"));
export const options = config;
const BASE = __ENV.TARGET_URL;

export default function () {
  const r = Math.random();
  if (r < 0.67) {
    check(http.get(`${BASE}/api/v1/notes`), {"list 200": (res) => res.status === 200});
  } else if (r < 0.92) {
    check(http.get(`${BASE}/`), {"page 200": (res) => res.status === 200});
  } else {
    const body = JSON.stringify({title: `perf-${Math.random().toString(16).slice(2, 10)}`});
    check(http.post(`${BASE}/api/v1/notes`, body, {headers: {"Content-Type": "application/json"}}), {"create 201": (res) => res.status === 201});
  }
  sleep(1);
}
