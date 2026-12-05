import { readFileSync } from "node:fs";
import { join } from "node:path";

const src = join(import.meta.dirname, "../../../src");

test.each(["index.html", "prod/index.html"])(
    "%s has the root the scene renders into",
    (file) => {
        expect(readFileSync(join(src, file), "utf8")).toContain(
            '<div id="root"></div>',
        );
    },
);
