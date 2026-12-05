import { plan, RUSHERS } from "../../../../../src/game/rules";
import { alien } from "../fight";

test("a big alien that does not rush lies in wait, alone", () => {
    const rushers = Array.from({ length: RUSHERS }, (_, i) =>
        alien("player", i),
    );
    const big = [alien("big", 10), alien("big", 11)];
    const orders = plan([...rushers, ...big]);
    for (const a of big)
        expect(orders).toContainEqual({ role: "ambush", aliens: [a] });
});
