import { TEXTS } from "../../../../src/game/lang";
import { sources } from "./sources";

test("every text of the table is in the game's sources, so none is left over", () => {
    const code = [...sources().values()].join("\n");
    const unused = Object.keys(TEXTS).filter(
        (english) => !code.includes(JSON.stringify(english)),
    );
    expect(unused).toEqual([]);
});
