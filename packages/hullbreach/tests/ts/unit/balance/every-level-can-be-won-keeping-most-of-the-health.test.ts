import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { optimal } from "../strategy/strategy";

// the game stays easy: played well, a level costs at most a quarter of the
// commando's health, with either commando, on every level
test("every level can be won keeping three quarters of the health", () => {
    for (const c of COMMANDOS.keys())
        for (const l of LEVELS.keys()) {
            const { outcome } = optimal("FASTEST", c, l);
            expect(outcome.won).toBe(true);
            expect(outcome.health).toBeGreaterThanOrEqual(0.75);
        }
});
