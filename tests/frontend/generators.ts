import fc from "fast-check";
export const party = fc.record({
  adults: fc.integer({ min: 1, max: 4 }),
  budget: fc.integer({ min: 2500, max: 30000 }),
  fee: fc.option(fc.nat(3000)),
});
