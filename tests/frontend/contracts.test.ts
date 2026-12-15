import { party } from "./generators";
import fc from "fast-check";
import sample from "../fixtures/contract-cases.json";
it("round trips cents and missing fees", () => {
  expect(sample.food).toBe(2500);
  fc.assert(
    fc.property(party, (p) => {
      expect(JSON.parse(JSON.stringify(p))).toEqual(p);
    }),
  );
});
