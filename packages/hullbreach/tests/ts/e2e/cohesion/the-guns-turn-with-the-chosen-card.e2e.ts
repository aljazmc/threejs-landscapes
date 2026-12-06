import { expect, test } from "playwright/test";
import {
    chooser,
    type Hooked,
    open,
    type Part,
    press,
    step,
} from "../hullbreach";

// the guns of the commando picked out rock and are shown bigger; the other
// pair waits still, so what moves on the screen is what the keys chose
test("the guns of the chosen commando rock, the others wait", async ({
    page,
}) => {
    await open(page);
    await chooser(page);
    const turns = () =>
        page.evaluate(() =>
            (window as unknown as Hooked).hullbreach.main.screen.models.map(
                (guns: Part[]) => [
                    guns[0].quaternion.toArray(),
                    guns[0].scale.x,
                ],
            ),
        );
    const [left0, right0] = await turns();
    await step(page, 0.5);
    const [left1, right1] = await turns();
    expect(left1[0]).not.toEqual(left0[0]);
    expect(left1[1]).toBeGreaterThan(right1[1]);
    await press(page, "ArrowRight");
    await step(page, 0.5);
    const [left2, right2] = await turns();
    expect(right2[0]).not.toEqual(right1[0]);
    expect(right2[1]).toBeGreaterThan(left2[1]);
    // picked out, a gun is shown 1.12 times its size
    expect(left0[1] / left2[1]).toBeCloseTo(1.12);
    expect(right2[1] / right0[1]).toBeCloseTo(1.12);
});
