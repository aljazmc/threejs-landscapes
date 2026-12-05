import { notes } from "../../release.ts";
import { type Repository, repository } from "./repository";

let repo: Repository;
beforeEach(() => {
    repo = repository();
});
afterEach(() => repo.remove());

test("a first version, and one without changes", () => {
    expect(notes(repo.root, "@x/tool@0.2.0")).toContain("- start (");
    repo.tag("@x/tool@0.2.1");
    expect(notes(repo.root, "@x/tool@0.2.1")).toBe(
        [
            "[changes since 0.2.0](https://github.com/" +
                "aljazmc/threejs-landscapes/compare/" +
                "%40x%2Ftool%400.2.0...%40x%2Ftool%400.2.1)",
            "",
            "No changes since the version before.",
            "",
        ].join("\n"),
    );
});
