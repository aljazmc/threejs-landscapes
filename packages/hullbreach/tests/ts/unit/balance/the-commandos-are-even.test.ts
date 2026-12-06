import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { optimal } from "../strategy/strategy";

// neither commando is the only right choice: played at their fastest, they
// clear each level within 15 % of each other's time
test("the commandos are even", () => {
    LEVELS.forEach((_, l) => {
        const times = COMMANDOS.map(
            (_, c) => optimal("FASTEST", c, l).outcome.seconds,
        );
        expect(Math.max(...times) / Math.min(...times)).toBeLessThan(1.15);
    });
});
