import { packages } from "../../release.ts";
import { type Repository, repository } from "./repository";

let repo: Repository;
beforeEach(() => {
    repo = repository();
});
afterEach(() => repo.remove());

test("the root and the packages, with the prefixes of their tags", () => {
    expect(packages(repo.root)).toEqual([
        { name: "root", dir: ".", prefix: "v" },
        { name: "@x/game", dir: "packages/game", prefix: "@x/game@" },
        { name: "@x/tool", dir: "packages/tool", prefix: "@x/tool@" },
    ]);
});
