// SMOKE: 1 user, 30 s — does the script and the server work at all?
// Run this first; the bigger tests are pointless if it fails.
import { setup as shopSetup, sellerJourney, THRESHOLDS } from './lib/shop.js';

export const options = {
  vus: 1,
  duration: '30s',
  thresholds: THRESHOLDS,
};

export const setup = shopSetup;
export default sellerJourney;
