import { COMMANDOS, weaponBlast } from "../../../../src/game/commando";

test("each launcher's blast fades to nothing at its radius", () => {
    for (const commando of COMMANDOS) {
        const launcher = commando.weapons[1];
        expect(launcher.kind).toBe("grenade");
        expect(weaponBlast(launcher, 0)).toBe(launcher.damage);
        expect(weaponBlast(launcher, launcher.blast / 2)).toBeCloseTo(
            launcher.damage / 2,
        );
        expect(weaponBlast(launcher, launcher.blast)).toBe(0);
        expect(weaponBlast(launcher, launcher.blast * 2)).toBe(0);
    }
});
