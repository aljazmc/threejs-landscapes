import { alienSpeed, blowDamage } from "../../../../src/game/rules";
import { SIZES } from "./fight";

test("a bigger alien strikes harder but moves slower", () => {
    const damage = SIZES.map((size) => blowDamage(size));
    const pace = SIZES.map((size) => alienSpeed(size));
    for (let i = 1; i < SIZES.length; i++) {
        expect(damage[i]!).toBeGreaterThan(damage[i - 1]!);
        expect(pace[i]!).toBeLessThan(pace[i - 1]!);
    }
});
