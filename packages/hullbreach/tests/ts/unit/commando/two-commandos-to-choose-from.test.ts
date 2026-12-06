import { COMMANDOS } from "../../../../src/game/commando";

test("two commandos to choose from, each with his own beam", () => {
    expect(COMMANDOS).toHaveLength(2);
    const [ranger, breacher] = COMMANDOS;
    expect(ranger!.name).not.toBe(breacher!.name);
    expect(ranger!.weapons[0].name).not.toBe(breacher!.weapons[0].name);
});
