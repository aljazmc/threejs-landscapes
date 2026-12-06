import { LEVELS } from "../../../../src/game/level";

// the first level plays by rules.ts alone, so its balance tests describe it
test("the first level is the boarding as it was", () => {
    expect(LEVELS[0]).toEqual({ health: 1, blow: 1, pace: 1 });
});
