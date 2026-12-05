import {
    GRENADE_INTERVAL,
    grenadeDamage,
    LASER_INTERVAL,
    laserDamage,
} from "../../../../src/game/rules";

test("a grenade reloads slower than the laser, but does more than the laser in that time", () => {
    expect(GRENADE_INTERVAL).toBeGreaterThan(LASER_INTERVAL);
    const shots = GRENADE_INTERVAL / LASER_INTERVAL;
    expect(grenadeDamage(false)).toBeGreaterThan(shots * laserDamage(false));
});
