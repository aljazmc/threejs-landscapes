import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { blowDamage, HEAVY_BLOW } from "../../../../src/game/rules";
import { SIZES } from "../rules/fight";

// even a big alien's heavy blow leaves either commando three quarters of
// his health on the first level, and two thirds on the last
test("no blow takes a third of a commando's health on any level", () => {
    for (const commando of COMMANDOS)
        LEVELS.forEach((level, l) => {
            const share = l === 0 ? 1 / 4 : 1 / 3;
            for (const size of SIZES)
                expect(blowDamage(size) * HEAVY_BLOW * level.blow).toBeLessThan(
                    commando.health * share,
                );
        });
});
