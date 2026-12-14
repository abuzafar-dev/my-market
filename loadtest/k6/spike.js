// SPIKE: a sudden jump from a quiet shop to a crowd, then back.
// Question: does the app survive the jump and come back to normal speed?
import { setup as shopSetup, sellerJourney, THRESHOLDS } from './lib/shop.js';

const PEAK = Number(__ENV.PEAK || 300);

export const options = {
  stages: [
    { duration: '30s', target: 10 },   // quiet
    { duration: '10s', target: PEAK }, // sudden spike
    { duration: '1m', target: PEAK },  // stays high
    { duration: '10s', target: 10 },   // drops back
    { duration: '1m', target: 10 },    // recovery: speed back to normal?
    { duration: '10s', target: 0 },
  ],
  thresholds: THRESHOLDS,
};

export const setup = shopSetup;
export default sellerJourney;
