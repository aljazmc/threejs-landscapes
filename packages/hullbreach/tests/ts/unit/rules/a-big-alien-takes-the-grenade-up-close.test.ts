import {
    GRENADE_INTERVAL,
    grenadeDamage,
    LASER_INTERVAL,
    laserDamage,
    PLAYER_HEALTH,
} from "../../../../src/game/rules";
import { healthOf, mostDamagePerSecond, secondsToKill } from "./fight";

// a big alien is the real danger: the laser alone is too slow at close
// quarters, a grenade with it ends the fight long before
test("up close, a big alien can outlast the laser alone, but not a grenade and the laser", () => {
    const its = PLAYER_HEALTH / mostDamagePerSecond("big");
    const laser = secondsToKill(
        healthOf("big"),
        laserDamage(false),
        LASER_INTERVAL,
    );
    expect(laser).toBeGreaterThan(its);
    // the grenade and the first shot at once, then a shot every LASER_INTERVAL
    const left = healthOf("big") - grenadeDamage(false);
    const both = secondsToKill(left, laserDamage(false), LASER_INTERVAL);
    expect(both).toBeLessThan(Math.min(GRENADE_INTERVAL, its / 2));
});
