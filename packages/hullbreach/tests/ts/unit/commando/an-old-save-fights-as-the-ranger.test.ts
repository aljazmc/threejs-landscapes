import { commandoOf, RANGER } from "../../../../src/game/commando";

// saves from before the choice have no commando: they go on as the ranger
test("an old save fights as the ranger", () => {
    expect(commandoOf(Number.NaN)).toBe(RANGER);
    expect(commandoOf(7)).toBe(RANGER);
    expect(commandoOf(0)).toBe(RANGER);
});
