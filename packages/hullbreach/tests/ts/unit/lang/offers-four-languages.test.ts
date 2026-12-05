import { NAMES } from "../../../../src/game/lang";

test("offers English, German, Polish and Slovenian", () => {
    expect(NAMES).toEqual(["English", "Deutsch", "Polski", "Slovenščina"]);
});
