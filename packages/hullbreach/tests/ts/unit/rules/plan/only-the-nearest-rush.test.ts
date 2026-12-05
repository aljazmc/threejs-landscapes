import { plan, RUSHERS } from "../../../../../src/game/rules";
import { alien } from "../fight";

// calm aliens come nearest to the commando first
test("of the others, only the RUSHERS nearest charge", () => {
    const calm = [
        alien("big", 1),
        alien("player", 2),
        alien("big", 3),
        alien("player", 40),
    ];
    const charging = plan(calm)
        .filter((o) => o.role === "charge")
        .flatMap((o) => o.aliens);
    expect(charging).toEqual(calm.slice(0, RUSHERS));
});
