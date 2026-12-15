/** A model standing in the ship, as the map places it. */
export interface Prop {
    name: string;
    x: number;
    y: number;
    angle: number;
    blocked: number[] | null;
}

/** What res/shooter-map.txt holds (see Ship). */
export interface ShipMap {
    /** The cells, a character each, one string a row. */
    rows: string[];
    props: Prop[];
    playerStart: { x: number; y: number; angle: number };
    alienStarts: { x: number; y: number }[];
}

/**
 * Reads the map written by assets-scripts/blender/scripts/exportmap.py:
 * rows of cells, and lines with numbers for the player's start, the
 * aliens' starts and the props.
 */
export function parseMap(text: string): ShipMap {
    const map: ShipMap = {
        rows: [],
        props: [],
        playerStart: { x: 0, y: 0, angle: 0 },
        alienStarts: [],
    };
    for (const raw of text.split("\n")) {
        const line = raw.replace(/\r$/, "");
        if (line.length === 0) continue;
        if (!/[0-9]/.test(line)) {
            map.rows.push(line);
            continue;
        }
        const t = line.split(" ");
        const num = (i: number) => Number.parseFloat(t[i] ?? "0");
        switch (t[0]) {
            case "player":
                map.playerStart = { x: num(1), y: num(2), angle: num(3) };
                break;
            case "alien":
                map.alienStarts.push({ x: num(2), y: num(3) });
                break;
            default: {
                const cells = t[4];
                map.props.push({
                    name: t[0] ?? "",
                    x: num(1),
                    y: num(2),
                    angle: num(3),
                    blocked:
                        cells === undefined || cells === "-"
                            ? null
                            : cells
                                  .split(",")
                                  .map((v) => Number.parseInt(v, 10)),
                });
            }
        }
    }
    return map;
}
