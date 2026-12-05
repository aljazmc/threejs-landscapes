import { plan } from "../../../../../src/game/rules";

test("with no calm alien left there are no orders", () => {
    expect(plan([])).toEqual([]);
});
