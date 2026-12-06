import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { alienSpeed, SPEED } from "../../../../src/game/rules";

// backing away from a big alien still works on the last level, even for the
// slower breacher; running from a small one never does
test("either commando outruns big aliens but not small ones, on every level", () => {
    for (const commando of COMMANDOS)
        for (const level of LEVELS) {
            const pace = SPEED * level.pace;
            expect(commando.speed).toBeGreaterThan(alienSpeed("big", pace));
            expect(commando.speed).toBeLessThan(alienSpeed("small", pace));
        }
});
