import { plan, type Size } from "../../../../../src/game/rules";
import { alien } from "../fight";

test("every calm alien gets exactly one order, whatever the crowd", () => {
    const sizes: Size[] = ["small", "player", "big"];
    // a fixed pseudo-random crowd, so the test is the same every run
    let seed = 7;
    const next = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let crowd = 0; crowd < 50; crowd++) {
        const calm = Array.from({ length: 1 + Math.floor(next() * 12) }, () =>
            alien(sizes[Math.floor(next() * 3)]!, next() * 80, next() * 20),
        );
        const ordered = plan(calm).flatMap((o) => o.aliens);
        expect(ordered.length).toBe(calm.length);
        expect(new Set(ordered)).toEqual(new Set(calm));
    }
});
