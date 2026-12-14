// LOAD: the expected busy-hour traffic, held steady.
// Question: at normal peak load, do we stay within the thresholds?
import { setup as shopSetup, sellerJourney, THRESHOLDS } from './lib/shop.js';

const USERS = Number(__ENV.USERS || 50);

export const options = {
  stages: [
    { duration: '1m', target: USERS }, // ramp up
    { duration: '3m', target: USERS }, // hold
    { duration: '1m', target: 0 },     // ramp down
  ],
  thresholds: THRESHOLDS,
};

export const setup = shopSetup;
export default sellerJourney;
