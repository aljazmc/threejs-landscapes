/**
 * The three levels: the ship boarded three times, each wave of ten aliens
 * tougher, harder-hitting and quicker than the one before. Plain numbers,
 * DOM- and three-free, for the unit tests; game.ts and alien.ts play by
 * them.
 */

export interface Level {
    /** The aliens' health, blows and pace, times those of rules.ts. */
    health: number;
    blow: number;
    pace: number;
}

export const LEVELS: readonly Level[] = [
    // the boarding as it always was
    { health: 1, blow: 1, pace: 1 },
    { health: 1.2, blow: 1.1, pace: 1.05 },
    { health: 1.4, blow: 1.2, pace: 1.1 },
];

/** The level of an index, the first for one out of range (an old save). */
export function levelOf(index: number): Level {
    return LEVELS[index] ?? LEVELS[0]!;
}

/** Whether a level is followed by another. */
export function hasNext(index: number): boolean {
    return index + 1 < LEVELS.length;
}
