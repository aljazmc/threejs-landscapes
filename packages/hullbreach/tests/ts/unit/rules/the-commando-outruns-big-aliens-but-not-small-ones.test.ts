import { alienSpeed, SPEED } from "../../../../src/game/rules";

test("the commando outruns a big alien, but a small one catches him", () => {
    expect(SPEED).toBeGreaterThan(alienSpeed("big"));
    expect(alienSpeed("small")).toBeGreaterThan(SPEED);
});
