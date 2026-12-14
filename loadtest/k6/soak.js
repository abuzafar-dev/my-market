// SOAK (endurance): normal load for a long time.
// Question: does anything get worse over hours — memory leaks, a growing
// database making queries slower, connections running out?
//   k6 run -e DURATION=4h soak.js     (default 30m)
import { setup as shopSetup, sellerJourney, THRESHOLDS } from './lib/shop.js';

const USERS = Number(__ENV.USERS || 30);
const DURATION = __ENV.DURATION || '30m';

export const options = {
  stages: [
    { duration: '2m', target: USERS },
    { duration: DURATION, target: USERS },
    { duration: '2m', target: 0 },
  ],
  thresholds: THRESHOLDS,
};

export const setup = shopSetup;
export default sellerJourney;
