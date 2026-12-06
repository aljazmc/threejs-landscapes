import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { optimal } from "../strategy/strategy";

// without ever backing away or aiming for the head, either commando wins
// every level and keeps at least a third of his health
test("a beginner who stands and fires wins every level", () => {
    for (const c of COMMANDOS.keys())
        for (const l of LEVELS.keys()) {
            const { outcome } = optimal("STEADFAST", c, l);
            expect(outcome.won).toBe(true);
            expect(outcome.health).toBeGreaterThanOrEqual(1 / 3);
        }
});
