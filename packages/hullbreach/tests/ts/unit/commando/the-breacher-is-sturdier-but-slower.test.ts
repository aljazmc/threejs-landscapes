import { BREACHER, RANGER } from "../../../../src/game/commando";

test("the breacher is sturdier but slower than the ranger", () => {
    expect(BREACHER.health).toBeGreaterThan(RANGER.health);
    expect(BREACHER.speed).toBeLessThan(RANGER.speed);
});
