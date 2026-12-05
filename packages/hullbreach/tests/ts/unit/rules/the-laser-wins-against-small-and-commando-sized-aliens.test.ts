import {
    LASER_INTERVAL,
    laserDamage,
    PLAYER_HEALTH,
} from "../../../../src/game/rules";
import { healthOf, mostDamagePerSecond, secondsToKill } from "./fight";

// toe to toe, body shots only: the commando kills it at least twice as fast
// as it could kill him
test("the laser alone wins a fight with a small or a commando-sized alien", () => {
    for (const size of ["small", "player"] as const) {
        const his = secondsToKill(
            healthOf(size),
            laserDamage(false),
            LASER_INTERVAL,
        );
        const its = PLAYER_HEALTH / mostDamagePerSecond(size);
        expect(his * 2).toBeLessThan(its);
    }
});
