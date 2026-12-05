import { Lang } from "../../../../src/game/lang";

afterEach(() => {
    Lang.current = 0;
});

test("looks a text up by its English wording", () => {
    expect(Lang.t("Play")).toBe("Play");
    Lang.current = 1;
    expect(Lang.t("Play")).toBe("Spielen");
    Lang.current = 3;
    expect(Lang.t("Play")).toBe("Igraj");
});
