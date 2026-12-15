import type { Alien } from "./alien";
import { POST_REACH, plan } from "./rules";
import type { Ship } from "./ship";

/**
 * An alien was hurt: the whole ship turns hostile. The small, fast ones
 * and the two nearest of the others rush the commando at once; the big
 * ones lie in wait around corners on his way; the rest gather in packs
 * of two or three at hidden spots and charge together, or lie in wait
 * too when none is near enough to gather with. far gives an alien's
 * distance from the commando at (px, py), newPack a new pack's number.
 */
export function alertAll(
    hit: Alien,
    aliens: readonly Alien[],
    ship: Ship,
    px: number,
    py: number,
    far: (a: Alien) => number,
    newPack: () => number,
): void {
    const calm = aliens
        .filter((a) => a !== hit && !a.dead && !a.angry)
        .sort((a, b) => far(a) - far(b));
    const taken = new Set<number>();
    const cover = (a: Alien) => ship.cover(a.x, a.y, px, py, taken, POST_REACH);
    for (const { role, aliens: members } of plan(calm)) {
        const first = members[0]!;
        if (role === "charge") first.alert("charge", -1, ship);
        else if (role === "ambush") first.alert("ambush", cover(first), ship);
        else {
            const id = newPack();
            const meet = cover(first);
            for (const a of members) a.alert("pack", meet, ship, id);
        }
    }
}

/** The packs all of whose living members have gathered, in turn. */
export function gatheredPacks(aliens: readonly Alien[], ship: Ship): number[] {
    const gathered = new Map<number, boolean>();
    for (const a of aliens) {
        if (a.dead || a.pack === 0) continue;
        gathered.set(a.pack, (gathered.get(a.pack) ?? true) && a.atPost(ship));
    }
    return [...gathered].filter(([, all]) => all).map(([pack]) => pack);
}
