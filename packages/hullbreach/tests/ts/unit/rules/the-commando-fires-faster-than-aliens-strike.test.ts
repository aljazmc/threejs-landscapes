import { ATTACK_INTERVAL, LASER_INTERVAL } from "../../../../src/game/rules";

test("the commando fires more often than an alien strikes", () => {
    expect(LASER_INTERVAL).toBeLessThan(ATTACK_INTERVAL);
});
