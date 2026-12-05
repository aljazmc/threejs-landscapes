import { PACK_AREA, plan, RUSHERS } from "../../../../../src/game/rules";
import { alien } from "../fight";

test("one with no other near enough to gather with lies in wait instead", () => {
    const rushers = Array.from({ length: RUSHERS }, (_, i) =>
        alien("player", i),
    );
    const lone = alien("player", 30);
    const far = alien("player", 30 + PACK_AREA);
    const orders = plan([...rushers, lone, far]);
    expect(orders.slice(RUSHERS)).toEqual([
        { role: "ambush", aliens: [lone] },
        { role: "ambush", aliens: [far] },
    ]);
});
