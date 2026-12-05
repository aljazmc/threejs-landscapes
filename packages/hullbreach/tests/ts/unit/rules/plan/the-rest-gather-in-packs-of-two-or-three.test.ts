import { PACK_FOLLOWERS, plan, RUSHERS } from "../../../../../src/game/rules";
import { alien } from "../fight";

test("the others gather in packs of two or three, near each other", () => {
    const rushers = Array.from({ length: RUSHERS }, (_, i) =>
        alien("player", i),
    );
    const near = Array.from({ length: 5 }, (_, i) => alien("player", 30, i));
    const packs = plan([...rushers, ...near]).filter((o) => o.role === "pack");
    expect(packs.map((p) => p.aliens.length)).toEqual([3, 2]);
    for (const pack of packs)
        expect(pack.aliens.length).toBeLessThanOrEqual(PACK_FOLLOWERS + 1);
    expect(packs.flatMap((p) => p.aliens)).toEqual(near);
});
