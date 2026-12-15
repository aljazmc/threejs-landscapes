import * as THREE from "three";

/** The space a prop fills: a box standing on the floor, in game coordinates. */
export interface Blocker {
    x0: number;
    y0: number;
    x1: number;
    y1: number;
    top: number;
}

/** The squared distance from (x, y) to the rectangle (x0, y0)-(x1, y1). */
export function boxDistSq(
    x: number,
    y: number,
    x0: number,
    y0: number,
    x1: number,
    y1: number,
): number {
    const dx = x - THREE.MathUtils.clamp(x, x0, x1);
    const dy = y - THREE.MathUtils.clamp(y, y0, y1);
    return dx * dx + dy * dy;
}

/**
 * Distance along the ray from (ox, oy, oz) in the direction (dx, dy, dz) to
 * the box of a prop, 0 from inside it, Infinity when it misses.
 */
export function rayBox(
    ox: number,
    oy: number,
    oz: number,
    dx: number,
    dy: number,
    dz: number,
    b: Blocker,
): number {
    let near = 0;
    let far = Infinity;
    const slab = (
        from: number,
        dir: number,
        lo: number,
        hi: number,
    ): boolean => {
        if (dir === 0) return from >= lo && from <= hi;
        let t0 = (lo - from) / dir;
        let t1 = (hi - from) / dir;
        if (t0 > t1) [t0, t1] = [t1, t0];
        if (t0 > near) near = t0;
        if (t1 < far) far = t1;
        return near <= far;
    };
    return slab(ox, dx, b.x0, b.x1) &&
        slab(oy, dy, b.y0, b.y1) &&
        slab(oz, dz, 0, b.top)
        ? near
        : Infinity;
}
