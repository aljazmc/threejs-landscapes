import {
    blowDamage,
    HEAVY_BLOW,
    PLAYER_HEALTH,
} from "../../../../src/game/rules";
import { SIZES } from "./fight";

// the HUD warns below a quarter of his health: no blow takes him there from full
test("no blow, not even a big alien's heavy one, takes a quarter of the commando's health", () => {
    for (const size of SIZES)
        expect(blowDamage(size) * HEAVY_BLOW).toBeLessThan(PLAYER_HEALTH / 4);
});
