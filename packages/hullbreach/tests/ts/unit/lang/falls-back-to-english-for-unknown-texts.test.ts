import { Lang } from "../../../../src/game/lang";

afterEach(() => {
    Lang.current = 0;
});

test("falls back to English for unknown texts", () => {
    Lang.current = 2;
    expect(Lang.t("No such text")).toBe("No such text");
});
