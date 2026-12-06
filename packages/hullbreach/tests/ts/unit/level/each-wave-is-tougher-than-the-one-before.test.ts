import { LEVELS } from "../../../../src/game/level";

test("each wave of aliens is tougher, harder-hitting and quicker", () => {
    for (let l = 1; l < LEVELS.length; l++) {
        const [before, now] = [LEVELS[l - 1]!, LEVELS[l]!];
        expect(now.health).toBeGreaterThan(before.health);
        expect(now.blow).toBeGreaterThan(before.blow);
        expect(now.pace).toBeGreaterThan(before.pace);
    }
});
