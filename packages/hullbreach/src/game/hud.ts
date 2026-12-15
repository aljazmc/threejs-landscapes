import type { Commando, Weapon } from "./commando";
import type { TouchPoint } from "./input";
import { Lang } from "./lang";
import { hasNext, LEVELS } from "./level";
import * as Res from "./res";
import { FIRE_BUTTON, PAUSE_BUTTON, STICK_HOME, STICK_RADIUS } from "./touch";
import * as Ui from "./ui";

const W = Ui.WIDTH;
const H = Ui.HEIGHT;
const SHADOW = { dx: 1, dy: 1, color: 0x000000, alpha: 0.8 };

/** What the HUD shows of a game, read from Game each frame. */
export interface HudState {
    over: boolean;
    victory: boolean;
    /** Seconds played, for the blinking of low health. */
    time: number;
    health: number;
    commando: Commando;
    /** The weapon in hand (0 or 1), the weapon itself, and both reloads. */
    weapon: number;
    armed: Weapon;
    reload: readonly number[];
    hurtTime: number;
    hitTime: number;
    headshotTime: number;
    aliens: readonly { dead: boolean }[];
    levelIndex: number;
    /** The name of the part of the ship the commando is in. */
    section: string;
    touch: boolean;
    touches: ReadonlyMap<number, TouchPoint>;
    stick: { x: number; y: number };
    touchFire: boolean;
}

/** Text centered across the whole screen (see Screen.centeredText). */
export type CenteredText = (
    value: string,
    scale: number,
    y: number,
    style?: Ui.TextStyle,
) => void;

/**
 * The game's 2D layer: the crosshair, the health, the weapons, the
 * hostiles left, the level and the place, the hits, the controls of
 * touchscreens, and the end of the game.
 */
export function drawHud(
    ctx: CanvasRenderingContext2D,
    h: HudState,
    centeredText: CenteredText,
): void {
    const label = (
        value: string,
        x: number,
        y: number,
        color: number,
        scale = 1,
        style: Ui.TextStyle = {},
    ) =>
        Ui.text(ctx, value, x, y, {
            ...style,
            scale,
            color,
            shadow: SHADOW,
        });

    if (!h.over) {
        const crosshair = Res.image("crosshair");
        Ui.tile(
            ctx,
            crosshair,
            h.armed.icon * 128,
            0,
            128,
            128,
            W / 2 - 64,
            H / 2 - 64,
            h.reload[h.weapon]! > 0 ? 0.5 : 1,
        );
    }
    Ui.scanlines(ctx);

    // clawed: the edges of the view flash red
    const low =
        h.health / h.commando.health < 0.25
            ? 0.12 + 0.08 * Math.sin(h.time * 6)
            : 0;
    const shade = Math.max(h.hurtTime, low);
    if (shade > 0) {
        const red = Ui.css(0xff1030, shade * 0.8);
        ctx.fillStyle = red;
        ctx.fillRect(0, 0, W, 24);
        ctx.fillRect(0, H - 24, W, 24);
        ctx.fillRect(0, 24, 24, H - 48);
        ctx.fillRect(W - 24, 24, 24, H - 48);
        Ui.fillRect(ctx, 0, 0, W, H, 0xff1030, shade * 0.25);
    }

    // health
    Ui.frame(ctx, 16, H - 92, 300, 66, 0x2af0ff);
    const share = h.health / h.commando.health;
    const color = share > 0.5 ? 0x3aff8a : share > 0.25 ? 0xffb020 : 0xff3a4a;
    Ui.fillRect(ctx, 28, H - 48, 276, 12, 0x10202a);
    Ui.fillRect(ctx, 28, H - 48, 276 * share, 12, color);

    // weapons with their reload bars
    const icons = Res.image("icons");
    for (let i = 0; i < 2; i++) {
        const x = W - 280 + i * 136;
        const current = i === h.weapon;
        Ui.frame(
            ctx,
            x,
            H - 102,
            124,
            76,
            current ? 0xff3ae0 : 0x2a6a80,
            current ? 1 : 0.7,
        );
        const ready = 1 - h.reload[i]! / h.commando.weapons[i]!.interval;
        Ui.fillRect(ctx, x + 66, H - 34, 50, 5, 0x10202a);
        Ui.fillRect(
            ctx,
            x + 66,
            H - 34,
            50 * ready,
            5,
            ready >= 1 ? 0x3aff8a : 0xffb020,
        );
    }

    const living = h.aliens.filter((a) => !a.dead).length;
    Ui.frame(ctx, 12, 8, 250, 36, 0xff3ae0, 0.8);
    Ui.frame(ctx, W - 262, 8, 250, 36, 0x2af0ff, 0.8);

    // a hit: four ticks around the crosshair
    if (h.hitTime > 0) {
        const cx = W / 2;
        const cy = H / 2;
        ctx.strokeStyle = Ui.css(0xffffff, h.hitTime / 0.15);
        ctx.lineWidth = 2;
        ctx.beginPath();
        for (const sx of [-1, 1])
            for (const sy of [-1, 1]) {
                ctx.moveTo(cx + sx * 10, cy + sy * 10);
                ctx.lineTo(cx + sx * 18, cy + sy * 18);
            }
        ctx.stroke();
    }
    // a hit in the head: HEADSHOT under the crosshair, fading out
    if (h.headshotTime > 0)
        Ui.text(ctx, Lang.t("HEADSHOT"), W / 2, H / 2 + 34, {
            scale: 2,
            color: 0xffd23a,
            align: "center",
            shadow: SHADOW,
            alpha: Math.min(1, h.headshotTime / 0.3),
        });

    label(Lang.t("HEALTH {0}", [Math.ceil(h.health)]), 28, H - 78, 0x9ff4ff, 2);
    label(
        Lang.t("HOSTILES {0}/{1}", [living, h.aliens.length]),
        24,
        14,
        0xff9af0,
        2,
    );
    label(
        Lang.t("LEVEL {0}/{1}", [h.levelIndex + 1, LEVELS.length]),
        W / 2,
        54,
        0x9ff4ff,
        2,
        { align: "center" },
    );
    label(h.section, W - 256, 14, 0x9ff4ff, 2, {
        align: "right",
        maxWidth: 119,
    });
    const touch = h.touch;
    const [first, second] = h.commando.weapons;
    label(
        Lang.t(
            touch
                ? "Left thumb: move   Right thumb: aim   FIRE: shoot   Tap a weapon to choose it   II: menu"
                : "WASD / arrows: move   Mouse: aim   Space / left click: fire   1: {0}   2: {1}   Esc: menu",
            [Lang.t(first.name), Lang.t(second.name)],
        ),
        0,
        H - 18,
        0x7a9ab8,
        1,
        { align: "center", maxWidth: W },
    );
    for (let i = 0; i < 2; i++) {
        const x = W - 280 + i * 136;
        const current = i === h.weapon;
        const weapon = h.commando.weapons[i]!;
        Ui.tile(
            ctx,
            icons,
            weapon.icon * 112,
            0,
            112,
            56,
            x + 6,
            H - 96,
            current ? 1 : 0.45,
        );
        label(
            Lang.t(weapon.label),
            x + 6,
            H - 38,
            current ? 0xffd8fa : 0x6a9ab0,
        );
    }

    if (touch && !h.over) drawTouchControls(ctx, h);

    if (h.over) {
        Ui.fillRect(ctx, 0, 0, W, H, 0x000000, 0.6);
        const v = h.victory;
        const next = v && hasNext(h.levelIndex);
        centeredText(
            next
                ? Lang.t("LEVEL {0} CLEARED", [h.levelIndex + 1])
                : Lang.t(v ? "SHIP CLEARED" : "KILLED IN ACTION"),
            5,
            170,
            {
                color: v ? 0x3af6ff : 0xff3a5a,
                shadow: {
                    dx: 1,
                    dy: 1,
                    color: v ? 0x0a3a5a : 0x5a0a1a,
                    alpha: 1,
                },
            },
        );
        centeredText(
            next
                ? `${Lang.t(
                      "A new wave of boarders is coming aboard, tougher than the last.",
                  )}\n${Lang.t(
                      touch
                          ? "Tap for the next level"
                          : "Press Enter for the next level",
                  )}`
                : `${Lang.t(
                      v
                          ? "All ten alien boarders are dead. The ship is yours again."
                          : "The aliens' claws got the better of you.",
                  )}\n${Lang.t(
                      touch
                          ? "Tap to return to the main menu"
                          : "Press Enter to return to the main menu",
                  )}`,
            2,
            300,
        );
    }
}

/** The joystick, the fire button and the pause button of touchscreens. */
function drawTouchControls(ctx: CanvasRenderingContext2D, h: HudState): void {
    const circle = (
        x: number,
        y: number,
        r: number,
        fill: number,
        fillAlpha: number,
        line: number,
        lineAlpha: number,
    ) => {
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fillStyle = Ui.css(fill, fillAlpha);
        ctx.fill();
        ctx.strokeStyle = Ui.css(line, lineAlpha);
        ctx.lineWidth = 2;
        ctx.stroke();
    };

    // the joystick, where the thumb landed, or waiting at home
    const thumb = [...h.touches.values()].find((t) => t.role === "move");
    const base = thumb ? { x: thumb.startX, y: thumb.startY } : STICK_HOME;
    const alpha = thumb ? 1 : 0.45;
    circle(
        base.x,
        base.y,
        STICK_RADIUS,
        0x060a14,
        0.35 * alpha,
        0x2af0ff,
        0.6 * alpha,
    );
    circle(
        base.x + h.stick.x * STICK_RADIUS,
        base.y + h.stick.y * STICK_RADIUS,
        28,
        0x2af0ff,
        0.35 * alpha,
        0x9ff4ff,
        0.9 * alpha,
    );

    // the fire button
    const f = FIRE_BUTTON;
    const ready = h.reload[h.weapon]! <= 0;
    circle(
        f.x,
        f.y,
        f.r,
        0xff3ae0,
        h.touchFire ? 0.45 : 0.18,
        0xff3ae0,
        ready ? 0.9 : 0.45,
    );
    Ui.text(ctx, Lang.t("FIRE"), f.x, f.y - Ui.lineHeight(), {
        scale: 2,
        align: "center",
        color: ready ? 0xffd8fa : 0x9a6a90,
        shadow: SHADOW,
    });

    // the pause button: two bars in a frame
    const p = PAUSE_BUTTON;
    Ui.frame(ctx, p.x, p.y, p.w, p.h, 0x2af0ff, 0.8);
    Ui.fillRect(ctx, p.x + 18, p.y + 9, 5, 18, 0x9ff4ff);
    Ui.fillRect(ctx, p.x + 29, p.y + 9, 5, 18, 0x9ff4ff);
}
