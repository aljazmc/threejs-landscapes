/**
 * The rules of the fight: the commando's health and weapons, the aliens'
 * sizes, health, blows and pace, and how they plan their attack once the
 * ship is alerted. Plain numbers and functions, without three.js or the
 * DOM, so that the unit tests can check the game's balance with them;
 * game.ts and alien.ts play by them.
 */

/** The commando. */
export const PLAYER_HEALTH = 500;
/** Walking pace, m/s. */
export const SPEED = 4;
export const PLAYER_HEIGHT = 1.8;

/** The laser: damage of a shot, seconds between shots, reach (m). */
export const LASER_DAMAGE = 30;
export const LASER_INTERVAL = 0.5;
export const LASER_RANGE = 80;
/** The grenade: damage to the alien it hits, seconds between throws. */
export const GRENADE_DAMAGE = 500;
export const GRENADE_INTERVAL = 3;
/** Others within this distance of the explosion (m) take a share of it. */
export const BLAST_RADIUS = 5 * PLAYER_HEIGHT;
/** A hit in the head does this many times the damage. */
export const HEADSHOT = 3;

/** The ten alien boarders, by the name of their model. */
export const SPECIES = [
    "stalker",
    "brute",
    "crawler",
    "mantis",
    "arachnid",
    "raptor",
    "squid",
    "scorpion",
    "ghoul",
    "cyclops",
];

/**
 * How big an alien is next to the commando: a small one strikes for a
 * quarter of the laser's damage and moves twice as fast as the commando, one
 * of the commando's size strikes as hard as the laser and moves as fast, and
 * a big one strikes twice as hard at half the pace.
 */
export type Size = "small" | "player" | "big";
export const SIZE_DAMAGE: Record<Size, number> = {
    small: 0.25,
    player: 1,
    big: 2,
};
export const SIZE_SPEED: Record<Size, number> = {
    small: 2,
    player: 1,
    big: 0.5,
};
/** A small one starts with half the health, a big one with double. */
export const SIZE_HEALTH: Record<Size, number> = {
    small: 0.5,
    player: 1,
    big: 2,
};
/** The size of each species, measured against the commando's 1.8 m. */
export const SIZES: Record<string, Size> = {
    // small
    crawler: "small",
    raptor: "small",
    // about the size of the player
    stalker: "player",
    squid: "player",
    ghoul: "player",
    arachnid: "player",
    cyclops: "player",
    // big
    brute: "big",
    mantis: "big",
    scorpion: "big",
};
/** The starting health of one the size of the player (see startHealth). */
export const HEALTH = 300;
/** A heavy blow does this many times the damage of a quick one. */
export const HEAVY_BLOW = 2;
/** Seconds after a blow before the next. */
export const ATTACK_INTERVAL = 1.2;

/** The size of a species. */
export function sizeOf(species: number): Size {
    return SIZES[SPECIES[species]!] ?? "player";
}

/** The health a species starts with, by its size. */
export function startHealth(species: number): number {
    return HEALTH * SIZE_HEALTH[sizeOf(species)];
}

/** The damage of a quick blow, by the size of the alien striking. */
export function blowDamage(size: Size): number {
    return Math.round(LASER_DAMAGE * SIZE_DAMAGE[size]);
}

/** An alien's pace (m/s), by its size, next to the commando's. */
export function alienSpeed(size: Size, playerSpeed = SPEED): number {
    return playerSpeed * SIZE_SPEED[size];
}

/** The damage of a laser shot. */
export function laserDamage(headshot: boolean): number {
    return LASER_DAMAGE * (headshot ? HEADSHOT : 1);
}

/** The damage of a grenade to the alien it hits. */
export function grenadeDamage(headshot: boolean): number {
    return GRENADE_DAMAGE * (headshot ? HEADSHOT : 1);
}

/** The damage of a grenade to an alien this far (m) from the explosion. */
export function blastDamage(distance: number): number {
    return distance < BLAST_RADIUS
        ? GRENADE_DAMAGE * (1 - distance / BLAST_RADIUS)
        : 0;
}

/** Lying in wait, it springs out when the commando comes this near in sight. */
export const AMBUSH_SPOT = 5;
/** Gathering, the pack charges when the commando comes this near in sight. */
export const PACK_SPOT = 7;
/** Steps an ambusher or a pack member may go to its post, across the ship. */
export const POST_REACH = 100;
/** Seconds (counted from the alert, the way there included) before an ambusher or a pack attacks anyway. */
export const AMBUSH_TIME = 30;
export const PACK_TIME = 20;
/** Aliens that are neither small nor big rush at once, this many of them. */
export const RUSHERS = 2;
/** Pack members gather from within this distance (m) of their leader. */
export const PACK_AREA = 10;
/** A pack is its leader and at most this many more. */
export const PACK_FOLLOWERS = 2;

/**
 * What a hostile alien does: attack at once, lie in wait in a cover the
 * commando can't see, or gather with its pack at a hidden spot and charge
 * together.
 */
export type Role = "charge" | "ambush" | "pack";

/** What plan() needs to know of an alien. */
export interface Planned {
    size: Size;
    x: number;
    y: number;
}

/** An order of plan(): the aliens it is for, a pack's leader first. */
export interface Order<T extends Planned> {
    role: Role;
    aliens: T[];
}

/**
 * The attack, once an alien was hurt and the whole ship turns hostile, of
 * the calm aliens, nearest to the commando first: the small, fast ones and
 * the RUSHERS nearest of the others rush the commando at once; the big ones
 * lie in wait around corners on his way; the rest gather in packs of two or
 * three at hidden spots and charge together, or lie in wait too when none
 * is near enough to gather with. The orders come in the order the aliens
 * take their posts.
 */
export function plan<T extends Planned>(calm: readonly T[]): Order<T>[] {
    const orders: Order<T>[] = [];
    const gatherers: T[] = [];
    let rushers = 0;
    for (const a of calm) {
        if (a.size === "small" || rushers < RUSHERS) {
            if (a.size !== "small") rushers++;
            orders.push({ role: "charge", aliens: [a] });
        } else if (a.size === "big")
            orders.push({ role: "ambush", aliens: [a] });
        else gatherers.push(a);
    }
    while (gatherers.length > 0) {
        const leader = gatherers.shift()!;
        const near = gatherers
            .filter(
                (a) => Math.hypot(a.x - leader.x, a.y - leader.y) < PACK_AREA,
            )
            .slice(0, PACK_FOLLOWERS);
        if (near.length === 0) {
            orders.push({ role: "ambush", aliens: [leader] });
            continue;
        }
        for (const a of near) gatherers.splice(gatherers.indexOf(a), 1);
        orders.push({ role: "pack", aliens: [leader, ...near] });
    }
    return orders;
}
