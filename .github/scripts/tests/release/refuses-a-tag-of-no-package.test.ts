import { notes, owner, packages } from "../../release.ts";
import { type Repository, repository } from "./repository";

let repo: Repository;
beforeEach(() => {
    repo = repository();
});
afterEach(() => repo.remove());

test("a tag of no package is refused", () => {
    expect(() => owner(packages(repo.root), "@x/none@1.0.0")).toThrow(
        "@x/none@1.0.0 is not the tag of a version of a package.",
    );
    expect(() => owner(packages(repo.root), "@x/game@next")).toThrow(
        "is not the tag of a version",
    );
    expect(() => notes(repo.root, "@x/game@9.9.9")).toThrow(
        "@x/game@9.9.9 is not tagged.",
    );
});
