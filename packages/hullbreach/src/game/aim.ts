import type * as THREE from "three";
import type { Alien } from "./alien";

/** Distance along a ray to where it enters the alien's cylinder, or -1. */
export function rayAlien(a: Alien, o: THREE.Vector3, d: THREE.Vector3): number {
    const fx = o.x - a.x;
    const fy = o.y - a.y;
    const r = a.hitRadius;
    let best = -1;
    const qa = d.x * d.x + d.y * d.y;
    if (qa > 1e-9) {
        const qb = 2 * (fx * d.x + fy * d.y);
        const qc = fx * fx + fy * fy - r * r;
        const disc = qb * qb - 4 * qa * qc;
        if (disc >= 0) {
            let t = (-qb - Math.sqrt(disc)) / (2 * qa);
            if (t < 0 && qc < 0) t = 0; // starting inside
            const z = o.z + d.z * t;
            if (t >= 0 && z >= 0 && z <= a.height) best = t;
        }
    }
    if (best < 0 && d.z !== 0) {
        const t = (a.height - o.z) / d.z;
        const px = fx + d.x * t;
        const py = fy + d.y * t;
        if (t > 0 && px * px + py * py <= r * r) best = t;
    }
    return best;
}

/** The nearest living alien along the ray within maxDist, and how far. */
export function alienOnRay(
    aliens: readonly Alien[],
    o: THREE.Vector3,
    d: THREE.Vector3,
    maxDist: number,
): { alien: Alien | null; dist: number } {
    let hit: Alien | null = null;
    let dist = maxDist;
    for (const a of aliens) {
        if (a.dead) continue;
        const t = rayAlien(a, o, d);
        if (t >= 0 && t < dist) {
            hit = a;
            dist = t;
        }
    }
    return { alien: hit, dist };
}

/** Every living alien along the ray within maxDist, nearest first. */
export function aliensOnRay(
    aliens: readonly Alien[],
    o: THREE.Vector3,
    d: THREE.Vector3,
    maxDist: number,
): { alien: Alien; dist: number }[] {
    const hits: { alien: Alien; dist: number }[] = [];
    for (const alien of aliens) {
        if (alien.dead) continue;
        const dist = rayAlien(alien, o, d);
        if (dist >= 0 && dist < maxDist) hits.push({ alien, dist });
    }
    return hits.sort((a, b) => a.dist - b.dist);
}
