import {
    alienSpeed,
    blowDamage,
    LASER_DAMAGE,
    SPEED,
} from "../../../../src/game/rules";

test("an alien the commando's size strikes as hard as his laser and keeps his pace", () => {
    expect(blowDamage("player")).toBe(LASER_DAMAGE);
    expect(alienSpeed("player")).toBe(SPEED);
});
