import { expect, test } from "playwright/test";
import { cards, chooser, colors, gunBoxes, open } from "../hullbreach";

// Play, with no game in progress, opens the choice: two cards side by side,
// each commando's two guns whole in view over the middle of his card
test("the choice shows both commandos with their guns", async ({ page }) => {
    await open(page);
    await chooser(page);
    expect(await colors(page)).toBeGreaterThan(200);
    const shown = await cards(page);
    expect(shown).toHaveLength(2);
    expect(shown[0]!.x + shown[0]!.w).toBeLessThan(shown[1]!.x);
    (await gunBoxes(page)).forEach((guns, i) => {
        const card = shown[i]!;
        expect(guns).toHaveLength(2);
        for (const gun of guns) {
            expect(gun.inView).toBe(true);
            expect((gun.left + gun.right) / 2).toBeGreaterThan(card.x);
            expect((gun.left + gun.right) / 2).toBeLessThan(card.x + card.w);
            expect(gun.bottom).toBeLessThan(card.y + 4);
        }
        // the beam above the launcher
        expect(guns[0]!.top).toBeLessThan(guns[1]!.top);
    });
});
