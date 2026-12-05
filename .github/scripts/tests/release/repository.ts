/**
 * A throwaway git repository for the tests of release.ts: a root package and
 * two in packages/, each with its first version tagged, and helpers to
 * commit and tag in it.
 */
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";

export const script = join(import.meta.dirname, "..", "..", "release.ts");

export interface Repository {
    root: string;
    git: (...args: string[]) => string;
    /** Commits a change of the file, README.md if none; returns its short hash. */
    commit: (message: string, path?: string) => string;
    tag: (name: string) => void;
    remove: () => void;
}

export function repository(): Repository {
    // a committer for the commits and annotated tags
    for (const kind of ["AUTHOR", "COMMITTER"]) {
        process.env[`GIT_${kind}_NAME`] = "test";
        process.env[`GIT_${kind}_EMAIL`] = "test@example.org";
    }
    process.env.GIT_CONFIG_NOSYSTEM = "1";

    const root = mkdtempSync(join(tmpdir(), "release-"));
    const git = (...args: string[]) =>
        execFileSync("git", args, { cwd: root, encoding: "utf8" }).trim();
    const file = (path: string, text: string) => {
        mkdirSync(dirname(join(root, path)), { recursive: true });
        writeFileSync(join(root, path), text);
    };
    const commit = (message: string, path = "README.md") => {
        file(path, `${message}\n${Math.random()}\n`);
        git("add", "-A");
        git("commit", "-q", "-m", message);
        return git("rev-parse", "--short", "HEAD");
    };
    const tag = (name: string) => {
        git("tag", "-a", name, "-m", name);
    };

    git("init", "-q", "-b", "main");
    file("package.json", '{ "name": "root", "private": true }\n');
    file("packages/game/package.json", '{ "name": "@x/game" }\n');
    file("packages/tool/package.json", '{ "name": "@x/tool" }\n');
    file(".github/workflows/publish-game.yml", "name: publish\n");
    commit("chore: start");
    for (const name of ["v0.1.0", "@x/game@0.1.0", "@x/tool@0.2.0"]) tag(name);

    return {
        root,
        git,
        commit,
        tag,
        remove: () => rmSync(root, { recursive: true, force: true }),
    };
}
