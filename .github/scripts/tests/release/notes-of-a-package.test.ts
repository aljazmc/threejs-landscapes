import { notes } from "../../release.ts";
import { type Repository, repository } from "./repository";

let repo: Repository;
beforeEach(() => {
    repo = repository();
});
afterEach(() => repo.remove());

test("the notes of a package: its commits by kind, a link to play", () => {
    const feat = repo.commit("feat: a new enemy", "packages/game/enemy.ts");
    const fix = repo.commit("fix(input): touch", "packages/game/input.ts");
    repo.commit("feat: a tool", "packages/tool/tool.ts");
    repo.commit("version: update @x/game to v0.2.0", "packages/game/x");
    repo.tag("@x/game@0.2.0");
    expect(notes(repo.root, "@x/game@0.2.0", { repository: "o/r" })).toBe(
        [
            "[Play game 0.2.0](https://aljazmc.github.io/game-preview/)" +
                " · [changes since 0.1.0](https://github.com/o/r/compare/" +
                "%40x%2Fgame%400.1.0...%40x%2Fgame%400.2.0)",
            "",
            "### Features",
            "",
            `- a new enemy (${feat})`,
            "",
            "### Fixes",
            "",
            `- touch (${fix})`,
            "",
        ].join("\n"),
    );
});
