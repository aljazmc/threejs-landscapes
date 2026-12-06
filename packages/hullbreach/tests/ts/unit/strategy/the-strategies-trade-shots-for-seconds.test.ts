import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { optimal } from "./strategy";

// the fastest way fires more, the thriftiest takes longer: on some level
// each commando has to choose, the two are not one plan
test("the fastest and the thriftiest strategies trade shots for seconds", () => {
    COMMANDOS.forEach((_, c) => {
        let traded = false;
        LEVELS.forEach((_, l) => {
            const fastest = optimal("FASTEST", c, l).outcome;
            const thriftiest = optimal("THRIFTIEST", c, l).outcome;
            expect(fastest.seconds).toBeLessThanOrEqual(thriftiest.seconds);
            expect(thriftiest.shots).toBeLessThanOrEqual(fastest.shots);
            if (
                fastest.seconds < thriftiest.seconds &&
                thriftiest.shots < fastest.shots
            )
                traded = true;
        });
        expect(traded).toBe(true);
    });
});
