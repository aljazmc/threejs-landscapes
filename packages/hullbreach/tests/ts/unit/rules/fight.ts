/**
 * The arithmetic of a fight, from the game's rules, for the balance tests:
 * how many hits and seconds it takes either side to kill the other.
 */
import { HEAVY_COOLDOWN } from "../../../../src/game/motion";
import {
    ATTACK_INTERVAL,
    blowDamage,
    HEALTH,
    HEAVY_BLOW,
    type Planned,
    SIZE_HEALTH,
    type Size,
} from "../../../../src/game/rules";

/** The sizes, smallest first. */
export const SIZES: Size[] = ["small", "player", "big"];

/** The health an alien of that size starts with. */
export function healthOf(size: Size): number {
    return HEALTH * SIZE_HEALTH[size];
}

/** Hits of that damage it takes to bring that health to nothing. */
export function hitsToKill(health: number, damage: number): number {
    return Math.ceil(health / damage);
}

/** Seconds to kill, the first hit at once and one every interval after. */
export function secondsToKill(
    health: number,
    damage: number,
    interval: number,
): number {
    return (hitsToKill(health, damage) - 1) * interval;
}

/**
 * At most the damage per second an alien of that size does in reach of the
 * commando: a quick blow every ATTACK_INTERVAL, and on top the extra of a
 * heavy one as often as its cooldown lets it, at its shortest. It is more
 * than an alien can do, as a heavy blow also takes longer, so a fight the
 * commando wins against it he wins against the alien.
 */
export function mostDamagePerSecond(size: Size): number {
    const quick = blowDamage(size);
    return (
        quick / ATTACK_INTERVAL +
        (quick * (HEAVY_BLOW - 1)) / HEAVY_COOLDOWN.min
    );
}

/** An alien for plan(), of that size, at (x, 0). */
export function alien(size: Size, x = 0, y = 0): Planned & { name: string } {
    return { size, x, y, name: `${size}@${x},${y}` };
}
