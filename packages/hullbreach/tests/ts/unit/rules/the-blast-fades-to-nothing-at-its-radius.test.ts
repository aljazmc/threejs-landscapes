import {
    BLAST_RADIUS,
    blastDamage,
    GRENADE_DAMAGE,
} from "../../../../src/game/rules";

test("the blast does a hit's damage at its centre, fading evenly to nothing at its radius", () => {
    expect(blastDamage(0)).toBe(GRENADE_DAMAGE);
    expect(blastDamage(BLAST_RADIUS / 2)).toBeCloseTo(GRENADE_DAMAGE / 2);
    expect(blastDamage(BLAST_RADIUS)).toBe(0);
    expect(blastDamage(BLAST_RADIUS * 3)).toBe(0);
    for (let d = 0; d < BLAST_RADIUS; d += 0.5)
        expect(blastDamage(d + 0.5)).toBeLessThan(blastDamage(d));
});
