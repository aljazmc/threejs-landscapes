import {
    AMBUSH_SPOT,
    AMBUSH_TIME,
    PACK_SPOT,
    PACK_TIME,
} from "../../../../src/game/rules";

test("an ambusher or a pack attacks within half a minute, and springs out from close by", () => {
    for (const time of [AMBUSH_TIME, PACK_TIME]) {
        expect(time).toBeGreaterThan(0);
        expect(time).toBeLessThanOrEqual(30);
    }
    for (const spot of [AMBUSH_SPOT, PACK_SPOT]) {
        expect(spot).toBeGreaterThan(0);
        expect(spot).toBeLessThan(10);
    }
});
