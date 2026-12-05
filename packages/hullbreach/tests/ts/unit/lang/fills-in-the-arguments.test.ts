import { Lang } from "../../../../src/game/lang";

afterEach(() => {
    Lang.current = 0;
});

test("fills in the arguments", () => {
    Lang.current = 1;
    expect(Lang.t("HEALTH {0}", [75])).toBe("LEBEN 75");
});
