import { TEXTS } from "../../../../src/game/lang";
import { shownTexts, sources } from "./sources";

test("every text the game shows through Lang.t is in the table", () => {
    const shown = [...sources().values()].flatMap(shownTexts);
    expect(shown.length).toBeGreaterThan(30);
    expect(shown.filter((text) => !(text in TEXTS))).toEqual([]);
});
