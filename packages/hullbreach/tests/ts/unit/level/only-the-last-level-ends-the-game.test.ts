import { hasNext, LEVELS } from "../../../../src/game/level";

test("every level but the last goes on to the next", () => {
    LEVELS.forEach((_, l) => {
        expect(hasNext(l)).toBe(l < LEVELS.length - 1);
    });
});
