import { LEVELS, levelOf } from "../../../../src/game/level";

// saves from before the levels have none: they go on at the first
test("an old save plays the first level", () => {
    expect(levelOf(Number.NaN)).toBe(LEVELS[0]);
    expect(levelOf(5)).toBe(LEVELS[0]);
});
