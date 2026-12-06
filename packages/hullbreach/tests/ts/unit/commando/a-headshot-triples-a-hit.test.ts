import { COMMANDOS, hitDamage } from "../../../../src/game/commando";
import { HEADSHOT } from "../../../../src/game/rules";

test("a headshot multiplies the hit of every weapon", () => {
    for (const commando of COMMANDOS)
        for (const weapon of commando.weapons) {
            expect(hitDamage(weapon, false)).toBe(weapon.damage);
            expect(hitDamage(weapon, true)).toBe(weapon.damage * HEADSHOT);
        }
});
