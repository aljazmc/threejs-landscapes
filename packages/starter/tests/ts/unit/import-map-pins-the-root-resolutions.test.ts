import { readFileSync } from "node:fs";
import { join } from "node:path";
import root from "../../../../../package.json";

const src = join(import.meta.dirname, "../../../src");

test.each(["react", "react-dom", "three"] as const)(
    "the production import map pins %s to the root resolution",
    (name) => {
        const pinned = readFileSync(join(src, "prod/index.html"), "utf8").match(
            new RegExp(`esm\\.sh/${name}@([\\d.]+)`),
        );
        expect(pinned?.[1]).toBe(root.resolutions[name]);
    },
);
