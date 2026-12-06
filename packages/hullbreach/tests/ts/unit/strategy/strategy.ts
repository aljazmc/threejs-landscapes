/**
 * Ways to fight a level, for the balance and strategy tests: a fight of the
 * commando against the ship's ten aliens, played out in steps of game time
 * from the game's own rules, without three.js or the DOM.
 *
 * The aliens start where the ship's map puts them (res/shooter-map.txt)
 * and come as the game sends them (plan() of rules.ts): the first one
 * shot, the nearest, with every one that rushes at once, each from as far
 * as it walks through the ship, then each one lying in wait and each pack
 * where the commando walks into it, as near as they spring out. They charge at their pace and, in reach, strike at most
 * mostDamagePerSecond() (fight.ts), more than an alien can, so a fight won
 * here is won in the game. The commando fires at the nearest: a beam (every
 * one of a charging pack if it pierces, as they come at him in a line) or a
 * grenade (the others of the group take the blast a pace apart). No
 * headshots: the plans are for a beginner's aim.
 *
 * A plan says, by the size of the nearest alien, how many grenades to open
 * with and whether to back away while firing, as far as the ship's rooms
 * allow. Searching every plan finds the three optimal strategies.
 */
import { readFileSync } from "node:fs";
import { join } from "node:path";
import {
    COMMANDOS,
    type Commando,
    hitDamage,
    type Weapon,
    weaponBlast,
} from "../../../../src/game/commando";
import { LEVELS, type Level } from "../../../../src/game/level";
import {
    AMBUSH_SPOT,
    alienSpeed,
    PACK_SPOT,
    plan,
    type Size,
    SPECIES,
    SPEED,
    sizeOf,
    startHealth,
} from "../../../../src/game/rules";
import { mostDamagePerSecond, SIZES } from "../rules/fight";

/** A step of the fights (s), and the longest a fight may take before it counts as lost. */
export const STEP = 0.05;
export const LIMIT = 300;
/** How near an alien strikes from (m). */
export const REACH = 1;
/** Where the first alien is when the commando opens fire on it (m). */
export const OPENING = 15;
/** How far a pack's members walk apart (m). */
export const PACE = 1.5;
/** How far the commando may back away from a group, the room the ship's corridors give him (m). */
export const ROOM = 15;
/** How near an alien may come before a commando who backs away does (m). */
export const KEEP = 6;
/** Seconds of walking from one group to the next, counted in the time of a level. */
export const WALK = 6;
/** A weapon changed fires after this long (s), as in the game. */
export const SWITCH = 0.15;

export interface Plan {
    /** Grenades to open with on the nearest alien, by its size. */
    grenades: Record<Size, number>;
    /** Whether to back away from the nearest alien, by its size. */
    backAway: Record<Size, boolean>;
}

export interface Outcome {
    won: boolean;
    /** The commando's health left, as a share of what he started with. */
    health: number;
    /** Seconds the level took. */
    seconds: number;
    shots: number;
}

interface Foe {
    size: Size;
    health: number;
    /** Its distance from the commando (m). */
    distance: number;
    /** Grenades fired at it so far. */
    grenades: number;
}

/** The ship's map: its rows of cells, and the starts of the commando and the aliens. */
const MAP = readFileSync(
    join(import.meta.dirname, "../../../../src/res/shooter-map.txt"),
    "utf8",
).split("\n");
const ROWS = MAP.filter((line) => line.length > 0 && !/[0-9]/.test(line));
const STARTS = MAP.filter((line) => /^(player|alien) /.test(line)).map(
    (line) => {
        const [kind, ...numbers] = line.split(" ");
        const [x, y] = kind === "player" ? numbers : numbers.slice(1);
        return { x: Number(x), y: Number(y) };
    },
);

/**
 * The steps (m) from every floor cell to a cell, through the ship's floor
 * (anything but walls and space), the cells a row of the map after another.
 */
function walk(x: number, y: number): number[] {
    const width = Math.max(...ROWS.map((row) => row.length));
    const floor = (cx: number, cy: number) => {
        const c = ROWS[cy]?.[cx];
        return c !== undefined && c !== "#" && c !== " ";
    };
    const steps = new Array<number>(width * ROWS.length).fill(Infinity);
    const start = Math.floor(y) * width + Math.floor(x);
    steps[start] = 0;
    const queue = [start];
    for (let i = 0; i < queue.length; i++) {
        const cell = queue[i]!;
        const cx = cell % width;
        const cy = Math.trunc(cell / width);
        for (const [dx, dy] of [
            [1, 0],
            [-1, 0],
            [0, 1],
            [0, -1],
        ] as const) {
            const next = (cy + dy) * width + cx + dx;
            if (floor(cx + dx, cy + dy) && steps[next] === Infinity) {
                steps[next] = steps[cell]! + 1;
                queue.push(next);
            }
        }
    }
    return steps.map((s, cell) =>
        s === Infinity && floor(cell % width, Math.trunc(cell / width))
            ? Infinity
            : s,
    );
}

/**
 * The ship's ten aliens where the map puts them, the species in turn as
 * the game gives them, each with the steps it walks to the commando's
 * start, nearest first.
 */
function ship(level: Level) {
    const [player, ...aliens] = STARTS;
    const width = Math.max(...ROWS.map((row) => row.length));
    const steps = walk(player!.x, player!.y);
    return aliens
        .map((a, i) => {
            const species = i % SPECIES.length;
            return {
                size: sizeOf(species),
                health: startHealth(species) * level.health,
                x: a.x - player!.x,
                y: a.y - player!.y,
                steps: steps[Math.floor(a.y) * width + Math.floor(a.x)]!,
            };
        })
        .sort((a, b) => Math.hypot(a.x, a.y) - Math.hypot(b.x, b.y));
}

/** How many aliens the ship's map starts. */
export function aliensAboard(): number {
    return STARTS.length - 1;
}

/**
 * The groups the aliens attack in, by plan(): the first one with every one
 * that rushes, then each ambush and pack at the distance it springs from.
 */
function groups(level: Level): Foe[][] {
    const [first, ...calm] = ship(level);
    const foe = (a: { size: Size; health: number }, distance: number) => ({
        size: a.size,
        health: a.health,
        distance,
        grenades: 0,
    });
    const rush: Foe[] = [foe(first!, OPENING)];
    const later: Foe[][] = [];
    for (const order of plan(calm)) {
        if (order.role === "charge")
            rush.push(foe(order.aliens[0]!, order.aliens[0]!.steps));
        else {
            const spot = order.role === "ambush" ? AMBUSH_SPOT : PACK_SPOT;
            later.push(order.aliens.map((a, i) => foe(a, spot + i * PACE)));
        }
    }
    return [rush, ...later];
}

/** A level played out with a plan, by a commando. */
export function fight(commando: Commando, level: Level, chosen: Plan): Outcome {
    let health = commando.health;
    let seconds = 0;
    let shots = 0;
    const reload = [0, 0];
    let hand = 0;
    let switching = 0;
    const [beam, launcher] = commando.weapons;
    const pace = (f: Foe) => alienSpeed(f.size, SPEED * level.pace);

    const fire = (weapon: Weapon, foes: Foe[]) => {
        const target = foes[0]!;
        shots++;
        reload[hand] = weapon.interval;
        if (weapon.kind === "beam") {
            for (const f of weapon.pierce ? foes : [target])
                f.health -= hitDamage(weapon, false);
            return;
        }
        target.grenades++;
        for (const f of foes)
            f.health -=
                f === target
                    ? hitDamage(weapon, false)
                    : weaponBlast(
                          weapon,
                          Math.abs(f.distance - target.distance),
                      );
    };

    for (const group of groups(level)) {
        let room = ROOM;
        let foes = group;
        while (foes.length > 0) {
            if (seconds > LIMIT || health <= 0)
                return { won: false, health: 0, seconds, shots };
            foes.sort((a, b) => a.distance - b.distance);
            const target = foes[0]!;
            // back away from it, while there is room
            let back = 0;
            if (
                chosen.backAway[target.size] &&
                target.distance < KEEP &&
                room > 0
            ) {
                back = commando.speed * STEP;
                room -= back;
            }
            for (const f of foes)
                f.distance = Math.max(
                    REACH,
                    f.distance + back - pace(f) * STEP,
                );
            // fire at it, with the weapon of the plan
            const wanted =
                target.grenades < chosen.grenades[target.size] ? 1 : 0;
            if (wanted !== hand) {
                hand = wanted;
                switching = SWITCH;
            }
            switching = Math.max(0, switching - STEP);
            if (switching <= 0 && reload[hand]! <= 0)
                fire(hand === 0 ? beam : launcher, foes);
            for (let i = 0; i < 2; i++)
                reload[i] = Math.max(0, reload[i]! - STEP);
            foes = foes.filter((f) => f.health > 0);
            // and every one in reach strikes
            for (const f of foes)
                if (f.distance <= REACH)
                    health -= mostDamagePerSecond(f.size) * level.blow * STEP;
            seconds += STEP;
        }
        seconds += WALK;
        reload[0] = reload[1] = 0;
    }
    const won = health > 0;
    return {
        won,
        health: won ? health / commando.health : 0,
        seconds,
        shots,
    };
}

/** Every plan: 0 to 2 grenades and backing away or not, for each size. */
export function plans(): Plan[] {
    const choices: { grenades: number; backAway: boolean }[] = [];
    for (const grenades of [0, 1, 2])
        for (const backAway of [false, true])
            choices.push({ grenades, backAway });
    const all: Plan[] = [];
    for (const small of choices)
        for (const player of choices)
            for (const big of choices)
                all.push({
                    grenades: {
                        small: small.grenades,
                        player: player.grenades,
                        big: big.grenades,
                    },
                    backAway: {
                        small: small.backAway,
                        player: player.backAway,
                        big: big.backAway,
                    },
                });
    return all;
}

/**
 * The three optimal strategies: FASTEST clears the level soonest,
 * THRIFTIEST with the fewest shots, and STEADFAST keeps the most health
 * without ever backing away, the way of a beginner who stands and fires.
 * Ties go to the quicker plan, then to the one keeping more health.
 */
export type Goal = "FASTEST" | "THRIFTIEST" | "STEADFAST";
export const GOALS: Goal[] = ["FASTEST", "THRIFTIEST", "STEADFAST"];

/** Whether outcome a is better than b for the goal. */
function better(goal: Goal, a: Outcome, b: Outcome): boolean {
    if (a.won !== b.won) return a.won;
    const first =
        goal === "FASTEST"
            ? b.seconds - a.seconds
            : goal === "THRIFTIEST"
              ? b.shots - a.shots
              : a.health - b.health;
    if (Math.abs(first) > 1e-9) return first > 0;
    if (Math.abs(a.seconds - b.seconds) > 1e-9) return a.seconds < b.seconds;
    return a.health > b.health;
}

/** Whether a plan ever backs away. */
export function backsAway(p: Plan): boolean {
    return SIZES.some((size) => p.backAway[size]);
}

/** Whether a plan fires the launcher at all. */
export function usesLauncher(p: Plan): boolean {
    return SIZES.some((size) => p.grenades[size] > 0);
}

const found = new Map<string, { plan: Plan; outcome: Outcome }>();

/** The best plan for a goal, of a commando on a level, by searching them all. */
export function optimal(
    goal: Goal,
    commando: number,
    level: number,
): { plan: Plan; outcome: Outcome } {
    const key = `${goal} ${commando} ${level}`;
    let best = found.get(key);
    if (best) return best;
    for (const p of plans()) {
        if (goal === "STEADFAST" && backsAway(p)) continue;
        const outcome = fight(COMMANDOS[commando]!, LEVELS[level]!, p);
        if (!best || better(goal, outcome, best.outcome))
            best = { plan: p, outcome };
    }
    found.set(key, best!);
    return best!;
}

/** How long a commando who never fires lasts against a level's first group (s). */
export function idleSeconds(commando: Commando, level: Level): number {
    const foes = groups(level)[0]!;
    let health = commando.health;
    let seconds = 0;
    while (health > 0 && seconds < LIMIT) {
        for (const f of foes) {
            f.distance = Math.max(
                REACH,
                f.distance - alienSpeed(f.size, SPEED * level.pace) * STEP,
            );
            if (f.distance <= REACH)
                health -= mostDamagePerSecond(f.size) * level.blow * STEP;
        }
        seconds += STEP;
    }
    return seconds;
}
