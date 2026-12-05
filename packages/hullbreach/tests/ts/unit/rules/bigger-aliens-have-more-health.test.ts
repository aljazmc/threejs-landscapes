import {
    HEALTH,
    SPECIES,
    sizeOf,
    startHealth,
} from "../../../../src/game/rules";
import { healthOf, SIZES } from "./fight";

test("a bigger alien starts with more health, one the commando's size with HEALTH", () => {
    const healths = SIZES.map(healthOf);
    expect(healths).toEqual([...healths].sort((a, b) => a - b));
    expect(new Set(healths).size).toBe(SIZES.length);
    expect(healthOf("player")).toBe(HEALTH);
    for (let species = 0; species < SPECIES.length; species++)
        expect(startHealth(species)).toBe(healthOf(sizeOf(species)));
});
