import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { idleSeconds, optimal } from "../strategy/strategy";

// level by level, the first rush kills a commando who does nothing sooner,
// and a beginner who stands and fires keeps no more health
test("the levels get harder", () => {
    COMMANDOS.forEach((commando, c) => {
        for (let l = 1; l < LEVELS.length; l++) {
            expect(idleSeconds(commando, LEVELS[l]!)).toBeLessThan(
                idleSeconds(commando, LEVELS[l - 1]!),
            );
            expect(
                optimal("STEADFAST", c, l).outcome.health,
            ).toBeLessThanOrEqual(
                optimal("STEADFAST", c, l - 1).outcome.health,
            );
        }
    });
});
