import { SIZES, SPECIES } from "../../../../src/game/rules";

test("every species has a size, and every size a species", () => {
    expect(Object.keys(SIZES).sort()).toEqual([...SPECIES].sort());
    expect(new Set(Object.values(SIZES))).toEqual(
        new Set(["small", "player", "big"]),
    );
});
