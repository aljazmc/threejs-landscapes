import { plan, RUSHERS } from "../../../../../src/game/rules";
import { alien } from "../fight";

test("every small alien charges, however many rush already", () => {
    const calm = [
        ...Array.from({ length: RUSHERS + 1 }, (_, i) => alien("player", i)),
        alien("small", 50),
        alien("small", 60),
    ];
    const charging = plan(calm)
        .filter((o) => o.role === "charge")
        .flatMap((o) => o.aliens);
    expect(charging.filter((a) => a.size === "small")).toHaveLength(2);
});
