import * as THREE from "three";
import { toThree } from "../space";
import * as Gfx from "./gfx";
import * as Res from "./res";

const TILE = 256;
/** Cells per side of the meshes the hull is cut into. */
const CHUNK = 4;
/** Base, panel, top, floor, ceiling. */
const KINDS = 5;
/** The tile of the bow window. */
const WINDOW = 4 * 5;

interface Group {
    tile: number;
    cx: number;
    cy: number;
    points: number[];
    uvs: number[];
    idx: number[];
}

/** What the hull is built from: the cells of the map (see Ship). */
export interface HullMap {
    readonly width: number;
    readonly height: number;
    charAt(x: number, y: number): string;
    isFloor(x: number, y: number): boolean;
    ceiling(x: number, y: number): number;
    section(x: number, y: number): number;
}

/**
 * The walls, floors and ceilings of the ship, built from the textures of
 * res/shooter-tiles.png and grouped by texture into chunks of cells, added
 * to root.
 */
export function buildHull(map: HullMap, root: THREE.Object3D): void {
    const all = Gfx.pixels(Res.image("tiles"));
    const lastRow = Math.trunc(all.height / TILE / 2);
    const groups = new Map<number, Group>();

    const quad = (
        tile: number,
        cellX: number,
        cellY: number,
        corners: number[][],
        uvs: number[][],
    ) => {
        const chunkX = Math.trunc(cellX / CHUNK);
        const chunkY = Math.trunc(cellY / CHUNK);
        const key = (tile * 100 + chunkY) * 100 + chunkX;
        let g = groups.get(key);
        if (!g) {
            g = {
                tile,
                cx: (chunkX + 0.5) * CHUNK,
                cy: (chunkY + 0.5) * CHUNK,
                points: [],
                uvs: [],
                idx: [],
            };
            groups.set(key, g);
        }
        const base = g.points.length / 3;
        for (let i = 0; i < 4; i++) {
            const [x = 0, y = 0, z = 0] = corners[i]!;
            // in three.js, around the chunk's center (see space.ts)
            g.points.push(x - g.cx, -(y - g.cy), z);
            g.uvs.push(uvs[i]![0]!, uvs[i]![1]!);
        }
        // y is mirrored, so the corners turn the other way
        for (const i of [0, 2, 1, 0, 3, 2]) g.idx.push(base + i);
    };

    /** Wall face on the edge from (x0, y0) to (x1, y1), between heights lo and hi. */
    const wall = (
        x: number,
        y: number,
        x0: number,
        y0: number,
        x1: number,
        y1: number,
        lo: number,
        hi: number,
        top: number,
        window: boolean,
    ) => {
        const row = map.section(x, y);
        const topStart = top - 1;
        const baseEnd = Math.min(1, topStart);
        const u0 = x0 + y0;
        const u1 = x1 + y1;
        // base: the lowest meter, top: the meter under the ceiling, panels between
        const bands = [
            { from: 0, to: baseEnd, tile: row * KINDS, v: 1 },
            {
                from: baseEnd,
                to: topStart,
                tile: window ? WINDOW : row * KINDS + 1,
                v: 1,
            },
            { from: topStart, to: top, tile: row * KINDS + 2, v: top },
        ];
        for (const b of bands) {
            const from = Math.max(b.from, lo);
            const to = Math.min(b.to, hi);
            if (to - from < 0.001) continue;
            quad(
                b.tile,
                x,
                y,
                [
                    [x0, y0, from],
                    [x1, y1, from],
                    [x1, y1, to],
                    [x0, y0, to],
                ],
                [
                    [u0, b.v - from],
                    [u1, b.v - from],
                    [u1, b.v - to],
                    [u0, b.v - to],
                ],
            );
        }
    };

    for (let y = 0; y < map.height; y++)
        for (let x = 0; x < map.width; x++) {
            if (!map.isFloor(x, y)) continue;
            const row = map.section(x, y);
            const top = map.ceiling(x, y);
            quad(
                row * KINDS + 3,
                x,
                y,
                [
                    [x, y, 0],
                    [x + 1, y, 0],
                    [x + 1, y + 1, 0],
                    [x, y + 1, 0],
                ],
                [
                    [x, y],
                    [x + 1, y],
                    [x + 1, y + 1],
                    [x, y + 1],
                ],
            );
            quad(
                row * KINDS + 4,
                x,
                y,
                [
                    [x, y, top],
                    [x, y + 1, top],
                    [x + 1, y + 1, top],
                    [x + 1, y, top],
                ],
                [
                    [x, y],
                    [x, y + 1],
                    [x + 1, y + 1],
                    [x + 1, y],
                ],
            );
            // each edge towards a wall, or towards a lower ceiling
            for (const [dx, dy] of [
                [1, 0],
                [-1, 0],
                [0, 1],
                [0, -1],
            ] as const) {
                const nx = x + dx;
                const ny = y + dy;
                const lo = map.isFloor(nx, ny) ? map.ceiling(nx, ny) : 0;
                if (lo >= top) continue;
                const window = map.charAt(nx, ny) === "W";
                if (dx === 1)
                    wall(x, y, x + 1, y + 1, x + 1, y, lo, top, top, window);
                else if (dx === -1)
                    wall(x, y, x, y, x, y + 1, lo, top, top, window);
                else if (dy === 1)
                    wall(x, y, x, y + 1, x + 1, y + 1, lo, top, top, window);
                else wall(x, y, x + 1, y, x, y, lo, top, top, window);
            }
        }

    const materials = new Map<
        number,
        {
            color: THREE.MeshLambertMaterial;
            glow: THREE.MeshBasicMaterial | null;
        }
    >();
    for (const g of groups.values()) {
        let mat = materials.get(g.tile);
        if (!mat) {
            const col = g.tile % KINDS;
            const row = Math.trunc(g.tile / KINDS);
            const glow = Gfx.sub(
                all,
                col * TILE,
                (row + lastRow) * TILE,
                TILE,
                TILE,
            );
            const color = Gfx.sub(all, col * TILE, row * TILE, TILE, TILE);
            let glowMat: THREE.MeshBasicMaterial | null = null;
            if (Gfx.lit(glow)) {
                glowMat = Gfx.glowMaterial(Gfx.texture(glow, true));
                glowMat.depthFunc = THREE.LessEqualDepth;
            }
            mat = {
                color: new THREE.MeshLambertMaterial({
                    map: Gfx.texture(color, true),
                    side: THREE.DoubleSide,
                }),
                glow: glowMat,
            };
            materials.set(g.tile, mat);
        }
        const geometry = new THREE.BufferGeometry();
        geometry.setAttribute(
            "position",
            new THREE.Float32BufferAttribute(g.points, 3),
        );
        geometry.setAttribute("uv", new THREE.Float32BufferAttribute(g.uvs, 2));
        geometry.setIndex(g.idx);
        geometry.computeVertexNormals();
        const mesh = new THREE.Mesh(geometry, mat.color);
        toThree(g.cx, g.cy, 0, mesh.position);
        root.add(mesh);
        if (mat.glow) {
            const glow = new THREE.Mesh(geometry, mat.glow);
            glow.position.copy(mesh.position);
            root.add(glow);
        }
    }
}
