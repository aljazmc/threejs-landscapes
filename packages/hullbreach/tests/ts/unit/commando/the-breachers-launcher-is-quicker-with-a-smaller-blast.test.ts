import { LAUNCHER, SHOCK_LAUNCHER } from "../../../../src/game/commando";

test("the breacher's launcher is quicker, with a smaller, weaker blast", () => {
    expect(SHOCK_LAUNCHER.interval).toBeLessThan(LAUNCHER.interval);
    expect(SHOCK_LAUNCHER.damage).toBeLessThan(LAUNCHER.damage);
    expect(SHOCK_LAUNCHER.blast).toBeLessThan(LAUNCHER.blast);
    expect(SHOCK_LAUNCHER.model).toBe(LAUNCHER.model);
});
