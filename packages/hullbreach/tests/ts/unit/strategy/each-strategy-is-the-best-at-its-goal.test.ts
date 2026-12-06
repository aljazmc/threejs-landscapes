import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { backsAway, fight, optimal, plans } from "./strategy";

// checked against every plan, for every commando on every level: none
// clears faster than FASTEST, none with fewer shots than THRIFTIEST, and
// none that stands its ground keeps more health than STEADFAST
test("each of the three strategies is the best at its goal", () => {
    for (const [c, commando] of COMMANDOS.entries())
        for (const [l, level] of LEVELS.entries()) {
            const fastest = optimal("FASTEST", c, l).outcome;
            const thriftiest = optimal("THRIFTIEST", c, l).outcome;
            const steadfast = optimal("STEADFAST", c, l).outcome;
            for (const p of plans()) {
                const o = fight(commando, level, p);
                if (!o.won) continue;
                expect(o.seconds).toBeGreaterThanOrEqual(fastest.seconds);
                expect(o.shots).toBeGreaterThanOrEqual(thriftiest.shots);
                if (!backsAway(p))
                    expect(o.health).toBeLessThanOrEqual(steadfast.health);
            }
        }
});
