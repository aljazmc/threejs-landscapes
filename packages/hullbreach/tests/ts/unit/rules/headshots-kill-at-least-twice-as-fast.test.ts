import { laserDamage } from "../../../../src/game/rules";
import { healthOf, hitsToKill, SIZES } from "./fight";

test("shots in the head kill any alien in at most half the shots", () => {
    for (const size of SIZES) {
        const body = hitsToKill(healthOf(size), laserDamage(false));
        const head = hitsToKill(healthOf(size), laserDamage(true));
        expect(head * 2).toBeLessThanOrEqual(body);
    }
});
