import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { idleSeconds, LIMIT } from "../strategy/strategy";

// the aliens win against a commando who does nothing, but even the last
// level's first rush gives him five seconds to start firing
test("an idle commando loses, but has time to react", () => {
    for (const commando of COMMANDOS)
        for (const level of LEVELS) {
            const seconds = idleSeconds(commando, level);
            expect(seconds).toBeLessThan(LIMIT);
            expect(seconds).toBeGreaterThan(5);
        }
});
