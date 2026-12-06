import { LASER, RAIL } from "../../../../src/game/commando";

// a rail shot is worth two laser shots and more, as often as two of them,
// and goes through every alien in line: even against one alien it does as
// much a second
test("the rail gun hits harder and slower than the laser, and pierces", () => {
    expect(RAIL.damage).toBeGreaterThanOrEqual(2 * LASER.damage);
    expect(RAIL.interval).toBeGreaterThanOrEqual(2 * LASER.interval);
    expect(RAIL.damage / RAIL.interval).toBeGreaterThanOrEqual(
        LASER.damage / LASER.interval,
    );
    expect(RAIL.pierce).toBe(true);
    expect(LASER.pierce).toBe(false);
});
