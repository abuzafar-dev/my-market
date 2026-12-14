// The user journey every k6 test runs: a seller at the till who looks up
// products, glances at the dashboard and rings up sales — the same API calls
// the Vue frontend makes. Only the load shape (options) differs per test.

import http from 'k6/http';
import { check, group, sleep, fail } from 'k6';
import { Trend, Counter } from 'k6/metrics';
import { uuidv4 } from './uuid.js';

export const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:8000';

// The demo shop from `manage.py seed_demo` (its credentials are public).
const OWNER = { phone: '+998900000001', password: 'demo12345' };
const SELLER = { phone: '+998900000002', password: 'demo12345' };

const SEARCH_TERMS = ['non', 'sut', 'choy', 'shakar', 'guruch', 'cola', 'tuxum', 'yog'];

export const saleDuration = new Trend('sale_duration', true);
export const salesMade = new Counter('sales_made');

// Shared thresholds: what "the app copes" means for this project.
export const THRESHOLDS = {
  http_req_failed: ['rate<0.01'],             // under 1% errors
  http_req_duration: ['p(95)<800'],           // 95% of requests under 0.8 s
  'http_req_duration{name:sale}': ['p(95)<1500'], // checkout may take longer
  checks: ['rate>0.99'],
};

const JSON_HEADERS = { 'Content-Type': 'application/json' };

function body(res) {
  try {
    return res.json('data');
  } catch (e) {
    return null;
  }
}

export function login(who) {
  const res = http.post(`${BASE_URL}/api/auth/login/`, JSON.stringify(who), {
    headers: JSON_HEADERS,
    tags: { name: 'login' },
  });
  check(res, { 'login 200': (r) => r.status === 200 });
  const data = body(res);
  if (!data || !data.access) fail(`login failed: ${res.status} ${res.body}`);
  return data.access;
}

function auth(token, name) {
  return { headers: { ...JSON_HEADERS, Authorization: `Bearer ${token}` }, tags: { name } };
}

// Runs once before the test: top up stock so a long test does not sell the
// shelves empty and start measuring "out of stock" errors instead of speed.
export function setup() {
  const token = login(OWNER);
  const res = http.get(`${BASE_URL}/api/products/?page_size=100`, auth(token, 'products'));
  const products = (body(res) || {}).results || [];
  const sellable = products.filter((p) => p.price && p.unit === 'piece').slice(0, 30);
  if (sellable.length === 0) fail('no products — run `manage.py seed_demo` first');

  for (const p of sellable) {
    const r = http.post(
      `${BASE_URL}/api/batches/`,
      JSON.stringify({
        product: p.id,
        qty_initial: '100000',
        cost_price: String(Math.max(100, Math.floor((p.price * 0.8) / 100) * 100)),
        sale_price: String(p.price),
      }),
      auth(token, 'restock'),
    );
    check(r, { 'restock 201': (x) => x.status === 201 });
  }
  return { productIds: sellable.map((p) => p.id) };
}

// One token per virtual user, renewed when it expires (access lives 30 min,
// a soak test runs longer).
let token = null;

function request(fn) {
  if (!token) token = login(SELLER);
  let res = fn(token);
  if (res.status === 401) {
    token = login(SELLER);
    res = fn(token);
  }
  return res;
}

export function sellerJourney(data) {
  group('browse products', () => {
    const res = request((t) => http.get(`${BASE_URL}/api/products/?page_size=20`, auth(t, 'products')));
    check(res, { 'products 200': (r) => r.status === 200 });
  });

  group('search', () => {
    const term = SEARCH_TERMS[Math.floor(Math.random() * SEARCH_TERMS.length)];
    const res = request((t) =>
      http.get(`${BASE_URL}/api/products/?search=${term}`, auth(t, 'search')),
    );
    check(res, { 'search 200': (r) => r.status === 200 });
  });

  group('dashboard', () => {
    const res = request((t) => http.get(`${BASE_URL}/api/dashboard/`, auth(t, 'dashboard')));
    check(res, { 'dashboard 200': (r) => r.status === 200 });
  });

  group('sale', () => {
    const lines = 1 + Math.floor(Math.random() * 3);
    const items = [];
    for (let i = 0; i < lines; i++) {
      const id = data.productIds[Math.floor(Math.random() * data.productIds.length)];
      if (!items.some((x) => x.product_id === id)) items.push({ product_id: id, qty: '1' });
    }
    const payload = JSON.stringify({ client_id: uuidv4(), payment_type: 'cash', items });
    const res = request((t) => http.post(`${BASE_URL}/api/sales/`, payload, auth(t, 'sale')));
    const ok = check(res, { 'sale 201': (r) => r.status === 201 });
    saleDuration.add(res.timings.duration);
    if (ok) salesMade.add(1);
  });

  sleep(1 + Math.random()); // think time between customers
}
