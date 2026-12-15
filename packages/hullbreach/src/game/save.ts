import type { AlienData } from "./alien";

/** A game as saved between visits (see Game.getState). */
export interface SaveData {
    player: {
        x: number;
        y: number;
        yaw: number;
        pitch: number;
        health: number;
        weapon: number;
    };
    aliens: AlienData[];
    /** The commando's id and the level's index; 0 in saves from before. */
    commando?: number;
    level?: number;
}
