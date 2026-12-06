import { readFileSync } from "node:fs";
import { join } from "node:path";
import { NAMES, TEXTS } from "../../../../src/game/lang";

// the characters of the HUD's pixel font (res/shooter-font.fnt): one it
// lacks is drawn as "?"
const FONT = readFileSync(
    join(import.meta.dirname, "../../../../src/res/shooter-font.fnt"),
    "utf8",
);
const ENTITIES: Record<string, string> = {
    "&quot;": '"',
    "&amp;": "&",
    "&lt;": "<",
    "&gt;": ">",
    "&apos;": "'",
};

test("every letter of every language has a glyph in the HUD's font", () => {
    const glyphs = new Set(
        [...FONT.matchAll(/code="([^"]+)"/g)].map(
            (m) => ENTITIES[m[1]!] ?? m[1]!,
        ),
    );
    const texts = [...NAMES, ...Object.entries(TEXTS).flat(2)];
    const missing = new Set(
        texts.flatMap((text) =>
            [...text].filter((c) => c !== "\n" && !glyphs.has(c)),
        ),
    );
    expect([...missing]).toEqual([]);
    for (const letter of ["ä", "ß", "ą", "ł", "ż", "č", "š", "ž"])
        expect(glyphs.has(letter)).toBe(true);
});
