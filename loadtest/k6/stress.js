// STRESS: keep raising the load past normal until the app degrades.
// Question: where is the breaking point, and does it recover afterwards?
// Thresholds are reported but do not stop the run — finding where they
// break is the point of this test.
import { setup as shopSetup, sellerJourney, THRESHOLDS } from './lib/shop.js';

export const options = {
  stages: [
    { duration: '1m', target: 50 },
    { duration: '2m', target: 100 },
    { duration: '2m', target: 200 },
    { duration: '2m', target: 300 },
    { duration: '1m', target: 0 },   // recovery
  ],
  thresholds: THRESHOLDS,
};

export const setup = shopSetup;
export default sellerJourney;
