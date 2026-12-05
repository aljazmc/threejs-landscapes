import { Lang } from "../../../../src/game/lang";

afterEach(() => {
    Lang.current = 0;
});

test("keeps the choice without storage", () => {
    Lang.choose(2);
    expect(Lang.current).toBe(2);
});
