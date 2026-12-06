import { TEXTS } from "../../../../src/game/lang";
import { placeholders } from "./sources";

test("every text has a German, a Polish and a Slovenian translation, with the same values", () => {
    expect(Object.keys(TEXTS).length).toBeGreaterThan(40);
    for (const [english, translations] of Object.entries(TEXTS)) {
        expect(translations).toHaveLength(3);
        for (const text of translations) {
            expect(text.trim()).not.toBe("");
            expect(placeholders(text)).toEqual(placeholders(english));
        }
    }
});
