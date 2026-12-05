import { readFileSync } from "node:fs";
import { join } from "node:path";
import { SPECIES } from "../../../../src/game/rules";

// the game gives the n-th alien start of the map the species n % SPECIES.length
test("the ship's alien starts hold every species once", () => {
    const map = readFileSync(
        join(import.meta.dirname, "../../../../src/res/shooter-map.txt"),
        "utf8",
    );
    const starts = map.split("\n").filter((line) => line.startsWith("alien "));
    expect(starts).toHaveLength(SPECIES.length);
});
