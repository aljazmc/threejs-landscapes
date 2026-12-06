/**
 * The game in a language, for the language tests: every screen with
 * texts, each with the texts a frame of it writes on the HUD, and their
 * boxes (Ui.written).
 */
import type { Page } from "playwright/test";
import type { Hooked } from "../hullbreach";

export interface Written {
    value: string;
    x: number;
    y: number;
    w: number;
    h: number;
}

/**
 * The texts of every screen in a language, by the screen's name: the menu
 * with each of its messages, the languages, the choice of the commando, a
 * game, a level cleared, the ship cleared and the commando killed, with
 * the keyboard and with a touchscreen.
 */
export function screens(
    page: Page,
    language: number,
): Promise<Record<string, Written[]>> {
    return page.evaluate((language) => {
        const { main, Lang, Ui } = (window as unknown as Hooked).hullbreach;
        const frame = () => {
            Ui.written.texts = [];
            main.last = performance.now();
            main.frame(main.last);
            const texts = Ui.written.texts;
            Ui.written.texts = null;
            return texts;
        };
        const shown: Record<string, unknown[]> = {};
        Lang.current = language;
        for (const touch of [false, true]) {
            const how = touch ? ", touch" : "";
            main.input.touchMode = touch;
            for (const message of [
                undefined,
                "Game saved.",
                "There is no game in progress to save.",
                "There is no saved game yet.",
                "Paused. Play continues the mission.",
            ]) {
                main.showMenu(message);
                shown[`menu ${message ?? ""}${how}`] = frame();
            }
            main.screen.showLanguages();
            shown[`languages${how}`] = frame();
            // no game going on, so Play opens the choice
            main.game = null;
            main.play();
            main.screen.update(0.1);
            shown[`choice${how}`] = frame();
            main.newGame(1, 0);
            shown[`game${how}`] = frame();
            main.screen.over = true;
            main.screen.victory = true;
            shown[`level cleared${how}`] = frame();
            main.newGame(0, 2);
            main.screen.over = true;
            main.screen.victory = true;
            shown[`ship cleared${how}`] = frame();
            main.screen.victory = false;
            shown[`killed${how}`] = frame();
        }
        main.input.touchMode = false;
        Lang.current = 0;
        main.showMenu();
        return shown as Record<string, Written[]>;
    }, language);
}

/**
 * The words of the table's English that no text of a language has, of
 * three letters or more: shown in that language, one is a text left in
 * English.
 */
export function englishOnly(
    texts: Record<string, [string, string, string]>,
    language: number,
): Set<string> {
    const theirs = new Set(
        Object.values(texts).flatMap((t) => words(t[language - 1]!)),
    );
    return new Set(
        Object.keys(texts)
            .flatMap(words)
            .filter((w) => w.length >= 3 && !theirs.has(w)),
    );
}

/** The words of a text, in capitals. */
export function words(text: string): string[] {
    return (text.match(/\p{L}+/gu) ?? []).map((w) => w.toUpperCase());
}
