import { grenadeDamage } from "../../../../src/game/rules";
import { healthOf } from "./fight";

test("a grenade kills a small or commando-sized alien it hits, a big one only in the head", () => {
    expect(grenadeDamage(false)).toBeGreaterThanOrEqual(healthOf("player"));
    expect(grenadeDamage(false)).toBeLessThan(healthOf("big"));
    expect(grenadeDamage(true)).toBeGreaterThanOrEqual(healthOf("big"));
});
