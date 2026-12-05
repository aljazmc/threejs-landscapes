import { spawnSync } from "node:child_process";
import { usage } from "../../release.ts";
import { type Repository, repository, script } from "./repository";

let repo: Repository;
beforeEach(() => {
    repo = repository();
});
afterEach(() => repo.remove());

// wrong arguments and missing ones, with the exit codes
const cases: [string, number, string[], string][] = [
    ["no command", 2, [], usage],
    ["an unknown command", 2, ["publish"], usage],
    ["notes without a tag", 2, ["notes"], usage],
    ["notes with two tags", 2, ["notes", "v0.1.0", "v0.1.0"], usage],
    ["latest with an argument", 2, ["latest", "v0.1.0"], usage],
    ["notes of an unknown tag", 1, ["notes", "nope"], "nope is not"],
    ["notes of a missing tag", 1, ["notes", "v9.0.0"], "is not tagged"],
    ["the notes of a tag", 0, ["notes", "v0.1.0"], ""],
    ["the latest tags", 0, ["latest"], ""],
];
test.each(cases)("%s exits with %i", (_name, status, argv, error) => {
    const run = spawnSync(process.execPath, [script, ...argv], {
        cwd: repo.root,
        encoding: "utf8",
    });
    expect([run.status, run.stderr.includes(error)]).toEqual([status, true]);
    if (status === 0) expect(run.stdout).not.toBe("");
    else expect(run.stdout).toBe("");
});
