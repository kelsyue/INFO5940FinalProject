import fc from "fast-check";
import { Selection } from "../../src/frontend/state/jobs";
import { initial, update } from "../../src/frontend/state/trip";
it("clears campus fields and ignores earlier selections", () => {
  fc.assert(
    fc.property(fc.array(fc.boolean(), { minLength: 2 }), (xs) => {
      const s = new Selection();
      let t = initial();
      for (const x of xs) {
        s.next();
        t = update(t, {
          mode: x ? "General" : "Cornell",
          campus: "West",
          board: "10:00",
        });
      }
      const general = update(t, { mode: "General" });
      expect(general.campus).toBeNull();
      expect(general.board).toBeNull();
      expect(update(general, { mode: "General" })).toEqual(general);
      expect(s.current(xs.length - 1)).toBe(false);
    }),
  );
});
