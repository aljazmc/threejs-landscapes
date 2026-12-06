/**
 * The game's sources, for the tests of its texts: every module of
 * src/game but the table itself, and the texts each one shows through
 * Lang.t.
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const GAME = join(import.meta.dirname, "../../../../src/game");

/** Each module's source, by its file name, lang.ts left out. */
export function sources(): Map<string, string> {
    const found = new Map<string, string>();
    for (const file of readdirSync(GAME))
        if (file.endsWith(".ts") && file !== "lang.ts")
            found.set(file, readFileSync(join(GAME, file), "utf8"));
    return found;
}

/**
 * The string literals of every Lang.t( ... ) of a source, up to its
 * closing parenthesis or a comma outside brackets: its text, or each text
 * of a choice between them (`a ? "x" : "y"`), not its values.
 */
export function shownTexts(source: string): string[] {
    const texts: string[] = [];
    let at = source.indexOf("Lang.t(");
    while (at >= 0) {
        texts.push(...literalsOfCall(source, at + "Lang.t(".length));
        at = source.indexOf("Lang.t(", at + 1);
    }
    return texts;
}

function literalsOfCall(source: string, start: number): string[] {
    const literals: string[] = [];
    let depth = 0;
    for (let i = start; i < source.length && depth >= 0; i++) {
        const c = source[i]!;
        if (c === '"' || c === "`") {
            const end = source.indexOf(c, i + 1);
            literals.push(JSON.parse(`"${source.slice(i + 1, end)}"`));
            i = end;
        } else if (c === "(" || c === "[") depth++;
        else if (c === ")" || c === "]") depth--;
        else if (c === "," && depth === 0) break;
    }
    return literals;
}

/** The {0}, {1}... of a text, in order. */
export function placeholders(text: string): string[] {
    return (text.match(/\{[0-9]+\}/g) ?? []).sort();
}
