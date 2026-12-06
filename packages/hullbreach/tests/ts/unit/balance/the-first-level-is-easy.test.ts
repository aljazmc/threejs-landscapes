import { COMMANDOS } from "../../../../src/game/commando";
import { optimal } from "../strategy/strategy";

// standing its ground, either commando clears the first boarding almost
// untouched
test("the first level is easy", () => {
    COMMANDOS.forEach((_, c) => {
        expect(optimal("STEADFAST", c, 0).outcome.health).toBeGreaterThan(0.95);
    });
});
