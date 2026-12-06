import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { backsAway, optimal } from "./strategy";

test("the steadfast strategy stands its ground", () => {
    for (const c of COMMANDOS.keys())
        for (const l of LEVELS.keys()) {
            expect(backsAway(optimal("STEADFAST", c, l).plan)).toBe(false);
        }
});
