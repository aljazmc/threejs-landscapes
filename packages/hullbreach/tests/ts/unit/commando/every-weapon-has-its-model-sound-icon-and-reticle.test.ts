import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { COMMANDOS } from "../../../../src/game/commando";

const res = join(import.meta.dirname, "../../../../src/res");

/** The width of a PNG, from its header. */
function width(file: string): number {
    return readFileSync(join(res, file)).readUInt32BE(16);
}

// what the game loads for each weapon is in res/, and the HUD's sheets
// have a cell at its index: icons 112 pixels wide, reticles 128
test("every weapon has its model, sound, icon and reticle", () => {
    for (const commando of COMMANDOS)
        for (const weapon of commando.weapons) {
            expect(existsSync(join(res, `shooter-${weapon.model}.glb`))).toBe(
                true,
            );
            expect(existsSync(join(res, `shooter-${weapon.sound}.wav`))).toBe(
                true,
            );
            expect(width("shooter-icons.png")).toBeGreaterThanOrEqual(
                (weapon.icon + 1) * 112,
            );
            expect(width("shooter-crosshair.png")).toBeGreaterThanOrEqual(
                (weapon.icon + 1) * 128,
            );
        }
});
