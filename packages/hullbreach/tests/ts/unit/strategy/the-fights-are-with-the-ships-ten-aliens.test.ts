import { SPECIES } from "../../../../src/game/rules";
import { aliensAboard } from "./strategy";

// the strategies fight the aliens the ship's map starts, one of each species
test("the fights are with the ship's ten aliens", () => {
    expect(aliensAboard()).toBe(SPECIES.length);
});
