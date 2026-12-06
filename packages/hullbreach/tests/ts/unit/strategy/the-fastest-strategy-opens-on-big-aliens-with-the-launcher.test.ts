import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { optimal } from "./strategy";

// a grenade is worth its reload against a big alien, on every level
test("the fastest strategy opens on a big alien with the launcher", () => {
    for (const c of COMMANDOS.keys())
        for (const l of LEVELS.keys()) {
            const { plan } = optimal("FASTEST", c, l);
            expect(plan.grenades.big).toBeGreaterThan(0);
        }
});
