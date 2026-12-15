import * as THREE from "three";
import type { LightPool } from "../lights";
import { jointRotation, joints, nodeName, place, toThree } from "../space";
import { type Blocker, boxDistSq, rayBox } from "./boxes";
import * as Gfx from "./gfx";
import { buildHull } from "./hull";
import { Lang } from "./lang";
import * as Res from "./res";
import { placeShipLights } from "./shiplights";
import { type Prop, parseMap } from "./shipmap";

const NEIGHBORS = [
    [1, 0],
    [-1, 0],
    [0, 1],
    [0, -1],
    [1, 1],
    [1, -1],
    [-1, 1],
    [-1, -1],
] as const;

const turn = new THREE.Quaternion();

/** How near a prop may come to a cell's center before paths avoid the cell. */
const PATH_CLEARANCE = 0.3;

/**
 * The spaceship of res/shooter-map.txt (written by
 * assets-scripts/blender/scripts/exportmap.py): walls, floors and ceilings built
 * from the textures of res/shooter-tiles.png, the props (models) and the
 * lights.
 * Cell (x, y) is the 1x1 m square from world (x, y) to (x + 1, y + 1), Z up,
 * in the game's coordinates (see space.ts).
 *
 * It also answers where things can go: walkable cells, free circles, rays
 * stopped by walls and props, and paths.
 */
export class Ship {
    width = 0;
    height = 0;
    readonly props: Prop[] = [];
    playerStart = { x: 0, y: 0, angle: 0 };
    readonly alienStarts: { x: number; y: number }[] = [];
    readonly root = new THREE.Group();

    private readonly rows: string[] = [];
    /** Per cell, 0 where no prop stands (for paths, see free). */
    private propHeight: number[] = [];
    /** The boxes of the props that can't be walked through (for collisions and rays). */
    private readonly blockers: Blocker[] = [];
    /** The room of each cell (see area). */
    private areas: number[] = [];
    private readonly spinners: { obj: THREE.Object3D; speed: number }[] = [];
    private readonly pumps: {
        obj: THREE.Object3D;
        z: number;
        phase: number;
    }[] = [];
    private time = 0;

    constructor(scene: THREE.Scene, lights: LightPool) {
        this.parse(Res.text("map.txt"));
        this.labelAreas();
        scene.add(this.root);
        buildHull(this, this.root);
        this.placeProps();
        placeShipLights(lights);
    }

    private parse(text: string): void {
        const map = parseMap(text);
        this.rows.push(...map.rows);
        this.props.push(...map.props);
        this.playerStart = map.playerStart;
        this.alienStarts.push(...map.alienStarts);
        this.height = this.rows.length;
        this.width = this.rows[0]?.length ?? 0;
        this.propHeight = new Array<number>(this.width * this.height).fill(0);
    }

    // --- the map --------------------------------------------------------

    charAt(x: number, y: number): string {
        return x < 0 || y < 0 || x >= this.width || y >= this.height
            ? " "
            : (this.rows[y]![x] ?? " ");
    }

    isFloor(x: number, y: number): boolean {
        return "ehrcd".includes(this.charAt(x, y));
    }

    ceiling(x: number, y: number): number {
        switch (this.charAt(x, y)) {
            case "e":
                return 7.0;
            case "c":
                return 4.5;
            case "d":
                return 2.4;
            case "h":
            case "r":
                return 3.0;
            default:
                return 0.0;
        }
    }

    /** Engine room, hallway, cabins, control room: the row of the textures. */
    section(x: number, y: number): number {
        switch (this.charAt(x, y)) {
            case "e":
                return 0;
            case "r":
                return 2;
            case "c":
                return 3;
            default:
                return 1;
        }
    }

    sectionName(x: number, y: number): string {
        const names = [
            "ENGINE ROOM",
            "PERSONNEL DECK",
            "CREW CABIN",
            "CONTROL ROOM",
        ];
        return Lang.t(names[this.section(Math.floor(x), Math.floor(y))]!);
    }

    /** A cell that figures can stand in: a floor without a prop on it. */
    free(x: number, y: number): boolean {
        return this.isFloor(x, y) && this.propHeight[y * this.width + x] === 0;
    }

    /** True when a circle of radius r around (x, y) touches no wall and no prop. */
    circleFree(x: number, y: number, r: number): boolean {
        for (let cy = Math.floor(y - r); cy <= Math.floor(y + r); cy++)
            for (let cx = Math.floor(x - r); cx <= Math.floor(x + r); cx++) {
                if (this.isFloor(cx, cy)) continue;
                if (boxDistSq(x, y, cx, cy, cx + 1, cy + 1) < r * r)
                    return false;
            }
        for (const b of this.blockers)
            if (boxDistSq(x, y, b.x0, b.y0, b.x1, b.y1) < r * r) return false;
        return true;
    }

    /**
     * Distance along the ray from (ox, oy, oz) in the normalized direction
     * (dx, dy, dz) to the first wall, floor, ceiling or prop, or maxDist.
     */
    raycast(
        ox: number,
        oy: number,
        oz: number,
        dx: number,
        dy: number,
        dz: number,
        maxDist: number,
    ): number {
        let dist = this.hullRaycast(ox, oy, oz, dx, dy, dz, maxDist);
        for (const b of this.blockers) {
            const t = rayBox(ox, oy, oz, dx, dy, dz, b);
            if (t < dist) dist = t;
        }
        return dist;
    }

    /** Like raycast, but only walls, floors and ceilings stop the ray. */
    private hullRaycast(
        ox: number,
        oy: number,
        oz: number,
        dx: number,
        dy: number,
        dz: number,
        maxDist: number,
    ): number {
        let cx = Math.floor(ox);
        let cy = Math.floor(oy);
        const stepX = dx > 0 ? 1 : -1;
        const stepY = dy > 0 ? 1 : -1;
        const big = 1e9;
        const deltaX = dx === 0 ? big : 1 / Math.abs(dx);
        const deltaY = dy === 0 ? big : 1 / Math.abs(dy);
        let nextX = dx === 0 ? big : (dx > 0 ? cx + 1 - ox : ox - cx) * deltaX;
        let nextY = dy === 0 ? big : (dy > 0 ? cy + 1 - oy : oy - cy) * deltaY;
        let t = 0;
        while (true) {
            if (!this.isFloor(cx, cy)) return t;
            const exit = Math.min(Math.min(nextX, nextY), maxDist);
            const top = this.ceiling(cx, cy);
            const z = oz + dz * t;
            if (z > top || z < 0) return t; // a lintel or a step in the ceiling
            if (dz < 0 && oz + dz * exit < 0) return -oz / dz;
            if (dz > 0 && oz + dz * exit > top) return (top - oz) / dz;
            if (exit >= maxDist) return maxDist;
            if (nextX < nextY) {
                cx += stepX;
                t = nextX;
                nextX += deltaX;
            } else {
                cy += stepY;
                t = nextY;
                nextY += deltaY;
            }
        }
    }

    /** Whether the diagonal step n from (x, y) cuts no corner. */
    private passes(
        x: number,
        y: number,
        n: readonly [number, number],
    ): boolean {
        return (
            n[0] === 0 ||
            n[1] === 0 ||
            (this.free(x + n[0], y) && this.free(x, y + n[1]))
        );
    }

    /**
     * Steps (diagonals count as one, but not across corners) from the cell
     * (x, y) to every free cell, -1 where it can't be reached or is further
     * than limit steps.
     */
    distances(x: number, y: number, limit = 1000): number[] {
        const w = this.width;
        const dist = new Array<number>(w * this.height).fill(-1);
        if (!this.free(x, y)) return dist;
        const queue = [y * w + x];
        dist[queue[0]!] = 0;
        let head = 0;
        while (head < queue.length) {
            const cell = queue[head++]!;
            const cx = cell % w;
            const cy = Math.trunc(cell / w);
            if (dist[cell]! >= limit) continue;
            for (const n of NEIGHBORS) {
                const nx = cx + n[0];
                const ny = cy + n[1];
                if (!this.free(nx, ny) || dist[ny * w + nx]! >= 0) continue;
                if (!this.passes(cx, cy, n)) continue;
                dist[ny * w + nx] = dist[cell]! + 1;
                queue.push(ny * w + nx);
            }
        }
        return dist;
    }

    /** The free cell whose center is nearest to (x, y). */
    nearestFree(x: number, y: number): number {
        let best = -1;
        let bestDist = 1e9;
        for (let cy = 0; cy < this.height; cy++)
            for (let cx = 0; cx < this.width; cx++) {
                const d =
                    (cx + 0.5 - x) * (cx + 0.5 - x) +
                    (cy + 0.5 - y) * (cy + 0.5 - y);
                if (d < bestDist && this.free(cx, cy)) {
                    best = cy * this.width + cx;
                    bestDist = d;
                }
            }
        return best;
    }

    /** The neighbor cell of (x, y) that is nearer by the distances, or -1. */
    downhill(dist: number[], x: number, y: number): number {
        let best = -1;
        let bestDist = dist[y * this.width + x] ?? -1;
        if (bestDist < 0) bestDist = 1 << 30;
        for (const n of NEIGHBORS) {
            const nx = x + n[0];
            const ny = y + n[1];
            if (!this.free(nx, ny)) continue;
            if (!this.passes(x, y, n)) continue;
            const d = dist[ny * this.width + nx]!;
            if (d >= 0 && d < bestDist) {
                best = ny * this.width + nx;
                bestDist = d;
            }
        }
        return best;
    }

    // --- rooms and cover -----------------------------------------------

    /** The rooms: floor cells of the same section joined side by side share a number (-1 off the floor). */
    private labelAreas(): void {
        const w = this.width;
        this.areas = new Array<number>(w * this.height).fill(-1);
        let next = 0;
        for (let y = 0; y < this.height; y++)
            for (let x = 0; x < w; x++) {
                if (!this.isFloor(x, y) || this.areas[y * w + x] !== -1)
                    continue;
                const section = this.section(x, y);
                const id = next++;
                const stack = [y * w + x];
                this.areas[y * w + x] = id;
                while (stack.length > 0) {
                    const cell = stack.pop()!;
                    const cx = cell % w;
                    const cy = Math.trunc(cell / w);
                    for (const [dx, dy] of NEIGHBORS.slice(0, 4)) {
                        const nx = cx + dx;
                        const ny = cy + dy;
                        if (
                            !this.isFloor(nx, ny) ||
                            this.section(nx, ny) !== section
                        )
                            continue;
                        if (this.areas[ny * w + nx] !== -1) continue;
                        this.areas[ny * w + nx] = id;
                        stack.push(ny * w + nx);
                    }
                }
            }
    }

    /** The room of the cell (x, y), or -1 off the floor. */
    area(x: number, y: number): number {
        return x < 0 || y < 0 || x >= this.width || y >= this.height
            ? -1
            : this.areas[y * this.width + x]!;
    }

    /** Whether a figure at (ax, ay) sees one at (bx, by): no wall nor tall prop between them, at chest height. */
    sees(ax: number, ay: number, bx: number, by: number): boolean {
        const dist = Math.hypot(bx - ax, by - ay);
        if (dist < 0.01) return true;
        return (
            this.raycast(
                ax,
                ay,
                1.2,
                (bx - ax) / dist,
                (by - ay) / dist,
                0,
                dist,
            ) >=
            dist - 0.05
        );
    }

    /**
     * A cell to lie in wait in for someone at (fromX, fromY): one the
     * commando at (px, py) can't see, close to his way (3 to 14 steps from
     * him) and at most reach steps for the one hiding; none of the taken
     * cells nor their neighbors. -1 when there is none.
     */
    cover(
        fromX: number,
        fromY: number,
        px: number,
        py: number,
        taken: Set<number>,
        reach = 25,
    ): number {
        const toPlayer = this.distances(Math.floor(px), Math.floor(py), 14);
        const fromMe = this.distances(
            Math.floor(fromX),
            Math.floor(fromY),
            reach,
        );
        let best = -1;
        let bestScore = Number.MAX_VALUE;
        for (let i = 0; i < fromMe.length; i++) {
            const mine = fromMe[i]!;
            const theirs = toPlayer[i]!;
            if (mine < 0 || theirs < 3 || taken.has(i)) continue;
            const x = i % this.width;
            const y = Math.trunc(i / this.width);
            if (this.sees(px, py, x + 0.5, y + 0.5)) continue;
            const score = theirs + 0.5 * mine;
            if (score < bestScore) {
                best = i;
                bestScore = score;
            }
        }
        if (best >= 0)
            for (let dy = -1; dy <= 1; dy++)
                for (let dx = -1; dx <= 1; dx++)
                    taken.add(best + dy * this.width + dx);
        return best;
    }

    // --- building -------------------------------------------------------

    private placeProps(): void {
        for (const p of this.props) {
            const obj = Gfx.model(p.name);
            place(obj, p.x, p.y, 0, (p.angle * Math.PI) / 180);
            if (p.blocked) this.block(Gfx.bounds(obj));
            this.root.add(obj);
            for (const o of joints(obj)) {
                const name = nodeName(o);
                if (name.startsWith("Spin"))
                    this.spinners.push({
                        obj: o,
                        speed:
                            (name.charAt(4) === "-" ? -1 : 1) *
                            (0.8 + 0.4 * Math.random()),
                    });
                if (name.startsWith("Pump"))
                    this.pumps.push({
                        obj: o,
                        z: o.position.z,
                        phase: Number.parseInt(name.substring(5), 10) * Math.PI,
                    });
            }
        }
    }

    /**
     * Makes the box of a placed prop (three.js coordinates) solid: exactly
     * for collisions and rays, and for paths every cell whose center it
     * comes near. The map's blocked cells only say that the prop is solid,
     * the model itself says how much room it takes.
     */
    private block(box: THREE.Box3): void {
        const b: Blocker = {
            x0: box.min.x,
            y0: -box.max.y,
            x1: box.max.x,
            y1: -box.min.y,
            top: Math.max(box.max.z, 0.1),
        };
        this.blockers.push(b);
        const m = PATH_CLEARANCE;
        for (let y = Math.floor(b.y0 - m); y <= Math.floor(b.y1 + m); y++)
            for (let x = Math.floor(b.x0 - m); x <= Math.floor(b.x1 + m); x++) {
                if (x < 0 || y < 0 || x >= this.width || y >= this.height)
                    continue;
                if (
                    boxDistSq(x + 0.5, y + 0.5, b.x0, b.y0, b.x1, b.y1) >=
                    m * m
                )
                    continue;
                const i = y * this.width + x;
                this.propHeight[i] = Math.max(this.propHeight[i]!, b.top);
            }
    }

    update(dt: number): void {
        this.time += dt;
        for (const s of this.spinners)
            s.obj.quaternion.multiply(jointRotation(0, 0, s.speed * dt, turn));
        for (const p of this.pumps)
            p.obj.position.z = p.z + 0.22 * Math.sin(this.time * 3 + p.phase);
    }

    /** The menu's camera, slowly circling the star map of the control room. */
    flyby(camera: THREE.PerspectiveCamera, t: number): void {
        const a = t * 0.08 + 2.2;
        toThree(
            71 + 5.2 * Math.cos(a),
            10.5 + 5.2 * Math.sin(a),
            2.4 + 0.3 * Math.sin(t * 0.3),
            camera.position,
        );
        camera.up.set(0, 0, 1);
        camera.lookAt(
            toThree(
                71 + 1.5 * Math.cos(a + 1.2),
                10.5 + 1.5 * Math.sin(a + 1.2),
                1.6,
            ),
        );
    }
}
