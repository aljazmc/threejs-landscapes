import { RANGER } from "../../../../src/game/commando";
import {
    BLAST_RADIUS,
    GRENADE_DAMAGE,
    GRENADE_INTERVAL,
    LASER_DAMAGE,
    LASER_INTERVAL,
    PLAYER_HEALTH,
    SPEED,
} from "../../../../src/game/rules";

// the first commando is the space commando of rules.ts, so its balance
// tests hold for him as they did before there was a choice
test("the ranger fights by the rules", () => {
    const [laser, launcher] = RANGER.weapons;
    expect(RANGER.health).toBe(PLAYER_HEALTH);
    expect(RANGER.speed).toBe(SPEED);
    expect([laser.damage, laser.interval]).toEqual([
        LASER_DAMAGE,
        LASER_INTERVAL,
    ]);
    expect([launcher.damage, launcher.interval, launcher.blast]).toEqual([
        GRENADE_DAMAGE,
        GRENADE_INTERVAL,
        BLAST_RADIUS,
    ]);
});
