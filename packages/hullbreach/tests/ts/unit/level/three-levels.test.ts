import { LEVELS } from "../../../../src/game/level";

test("the ship is boarded three times", () => {
    expect(LEVELS).toHaveLength(3);
});
