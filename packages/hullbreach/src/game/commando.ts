/**
 * The two space commandos to choose from before a new game, and their
 * weapons: what each brings to the fight, as plain numbers without three.js
 * or the DOM, so that the unit tests can weigh them; game.ts fights with
 * them and commandomenu.ts shows them.
 */
import {
    BLAST_RADIUS,
    GRENADE_DAMAGE,
    GRENADE_INTERVAL,
    HEADSHOT,
    LASER_DAMAGE,
    LASER_INTERVAL,
    PLAYER_HEALTH,
    PLAYER_HEIGHT,
    SPEED,
} from "./rules";

/**
 * A weapon: a beam that hits at once along the line of sight (the first
 * alien in it, or every one if it pierces), or a launcher whose grenade
 * explodes where it hits, the others around it taking less with the
 * distance up to its blast radius.
 */
export interface Weapon {
    /** Its name in the HUD's help line and on the commando's card. */
    name: string;
    /** Its short label on its HUD panel, with its key. */
    label: string;
    kind: "beam" | "grenade";
    /** Its model, res/shooter-<model>.glb. */
    model: string;
    damage: number;
    /** Seconds between shots. */
    interval: number;
    /** A beam through every alien in its line, up to the first wall. */
    pierce: boolean;
    /** A grenade's blast radius (m), 0 for a beam. */
    blast: number;
    /** Its cell in res/shooter-icons.png and in res/shooter-crosshair.png. */
    icon: number;
    /** The color of its beam. */
    color: number;
    /** The sound of a shot, res/shooter-<sound>.wav. */
    sound: string;
}

/** A commando: health, walking pace and the two weapons on keys 1 and 2. */
export interface Commando {
    name: string;
    health: number;
    /** m/s */
    speed: number;
    weapons: readonly [Weapon, Weapon];
}

export const LASER: Weapon = {
    name: "laser gun",
    label: "1 LASER",
    kind: "beam",
    model: "laser",
    damage: LASER_DAMAGE,
    interval: LASER_INTERVAL,
    pierce: false,
    blast: 0,
    icon: 0,
    color: 0x30f0ff,
    sound: "laser",
};

export const LAUNCHER: Weapon = {
    name: "grenade launcher",
    label: "2 LAUNCHER",
    kind: "grenade",
    model: "launcher",
    damage: GRENADE_DAMAGE,
    interval: GRENADE_INTERVAL,
    pierce: false,
    blast: BLAST_RADIUS,
    icon: 1,
    color: 0xff8040,
    sound: "launch",
};

/** A slow, heavy beam through every alien in its line. */
export const RAIL: Weapon = {
    name: "rail gun",
    label: "1 RAIL",
    kind: "beam",
    model: "railgun",
    damage: 60,
    interval: 1,
    pierce: true,
    blast: 0,
    icon: 2,
    color: 0xff3ae0,
    sound: "rail",
};

/** The launcher loaded with lighter grenades: quicker, a smaller blast. */
export const SHOCK_LAUNCHER: Weapon = {
    ...LAUNCHER,
    damage: 400,
    interval: 2,
    blast: 3.5 * PLAYER_HEIGHT,
};

/** The commando of the rules: quick, with the laser gun and the launcher. */
export const RANGER: Commando = {
    name: "RANGER",
    health: PLAYER_HEALTH,
    speed: SPEED,
    weapons: [LASER, LAUNCHER],
};

/** Sturdier and slower, with the rail gun and the lighter launcher. */
export const BREACHER: Commando = {
    name: "BREACHER",
    health: 650,
    speed: 3.4,
    weapons: [RAIL, SHOCK_LAUNCHER],
};

/** The commandos, by id. */
export const COMMANDOS: readonly Commando[] = [RANGER, BREACHER];

/** The commando of an id, the first for one out of range (an old save). */
export function commandoOf(id: number): Commando {
    return COMMANDOS[id] ?? RANGER;
}

/** The damage of a weapon's hit on the alien it hits, HEADSHOT times in the head. */
export function hitDamage(weapon: Weapon, headshot: boolean): number {
    return weapon.damage * (headshot ? HEADSHOT : 1);
}

/** The damage of a grenade's blast to an alien this far (m) from it. */
export function weaponBlast(weapon: Weapon, distance: number): number {
    return distance < weapon.blast
        ? weapon.damage * (1 - distance / weapon.blast)
        : 0;
}
