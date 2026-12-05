import { latest, packages, versions } from "../../release.ts";
import { type Repository, repository } from "./repository";

let repo: Repository;
beforeEach(() => {
    repo = repository();
});
afterEach(() => repo.remove());

test("versions are sorted by number, not by text", () => {
    repo.commit("fix: one", "packages/game/a.ts");
    repo.tag("@x/game@0.1.10");
    repo.tag("@x/game@0.1.9");
    repo.tag("@x/game@next");
    const game = packages(repo.root)[1]!;
    expect(versions(repo.root, game)).toEqual(["0.1.10", "0.1.9", "0.1.0"]);
    expect(latest(repo.root)).toEqual([
        "v0.1.0",
        "@x/game@0.1.10",
        "@x/tool@0.2.0",
    ]);
});
