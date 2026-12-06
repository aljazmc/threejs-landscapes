import { expect, test } from "playwright/test";
import { type Hooked, open } from "../hullbreach";

// the menu shows once every file of res/ has loaded, each once and without
// an error, the rail gun, its icon and reticle and the new sounds among them
test("every resource loads before the menu", async ({ page }) => {
    const fetched: { file: string; status: number }[] = [];
    page.on("response", (response) => {
        const path = new URL(response.url()).pathname;
        if (path.startsWith("/res/"))
            fetched.push({ file: path.slice(5), status: response.status() });
    });
    const start = Date.now();
    await open(page);
    const seconds = (Date.now() - start) / 1000;
    console.log(`${fetched.length} files of res/ in ${seconds.toFixed(1)} s`);
    expect(seconds).toBeLessThan(60);
    for (const { status } of fetched) expect(status).toBe(200);
    const files = fetched.map((f) => f.file);
    expect(new Set(files).size).toBe(files.length);
    for (const file of [
        "shooter-railgun.glb",
        "shooter-icons.png",
        "shooter-crosshair.png",
        "shooter-pick.wav",
        "shooter-levelup.wav",
        "shooter-rail.wav",
    ])
        expect(files).toContain(file);
    const loaded = await page.evaluate(() => {
        const { Res } = (window as unknown as Hooked).hullbreach;
        return ["pick", "levelup", "rail"].map((n) => Res.hasSound(n));
    });
    expect(loaded).toEqual([true, true, true]);
});
