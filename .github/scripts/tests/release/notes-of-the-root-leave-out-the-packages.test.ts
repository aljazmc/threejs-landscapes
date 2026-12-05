import { notes } from "../../release.ts";
import { type Repository, repository } from "./repository";

let repo: Repository;
beforeEach(() => {
    repo = repository();
});
afterEach(() => repo.remove());

test("the notes of the root leave out the packages", () => {
    repo.commit("feat: a game", "packages/game/game.ts");
    const ci = repo.commit("ci: a check", ".github/workflows/ci.yml");
    const breaking = repo.commit("refactor!: the scripts", "project.sh");
    repo.tag("v0.2.0");
    expect(notes(repo.root, "v0.2.0", { repository: "o/r" })).toBe(
        [
            "[changes since 0.1.0](https://github.com/o/r/compare/" +
                "v0.1.0...v0.2.0)",
            "",
            "### Breaking changes",
            "",
            `- the scripts (${breaking})`,
            "",
            "### Other changes",
            "",
            `- a check (${ci})`,
            "",
        ].join("\n"),
    );
});
