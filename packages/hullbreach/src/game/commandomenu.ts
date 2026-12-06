import * as THREE from "three";
import { Audio } from "./audio";
import { COMMANDOS, type Commando, type Weapon } from "./commando";
import * as Gfx from "./gfx";
import { Lang } from "./lang";
import type { Main } from "./main";
import { Screen } from "./screen";
import * as Ui from "./ui";

/** The two cards, side by side under the guns. */
export const CARD_W = 340;
export const CARD_H = 196;
export const CARD_TOP = 286;
const GAP = 40;
/** The heights on the screen of the middles of the beam and of the launcher. */
const GUN_ROWS = [136, 218];
/** How far in front of the camera the guns float (m), and how long they are shown. */
const GUN_DEPTH = 1.4;
const GUN_LENGTH = 0.85;
/** How far the chosen pair rocks (radians), how fast, and how much bigger it is shown. */
const ROCK = 0.45;
const ROCK_SPEED = 1.3;
const CHOSEN_SCALE = 1.12;

const SHADOW = { dx: 1, dy: 1, color: 0x000000, alpha: 0.9 };

const right = new THREE.Vector3();
const up = new THREE.Vector3();
const back = new THREE.Vector3();
const turnedRight = new THREE.Vector3();
const turnedBack = new THREE.Vector3();
const basis = new THREE.Matrix4();
const centre = new THREE.Vector3();

/** A card on the screen, in the 960x540 coordinates of the HUD. */
export interface Card {
    x: number;
    y: number;
    w: number;
    h: number;
}

/**
 * Before a new game, the choice of the commando: the two side by side over
 * the ship's slow flight, each card with what the commando brings, under
 * its two guns, which float in the view and rock slowly for the one picked
 * out. Left and right (or Tab, or the mouse) pick one, Enter, Space or a
 * click starts the game with it; Escape goes back to the main menu.
 */
export class CommandoMenu extends Screen {
    /** The commando picked out, by id. */
    chosen = 0;
    readonly cards: Card[] = COMMANDOS.map((_, i) => ({
        x: Ui.WIDTH / 2 + (i === 0 ? -CARD_W - GAP / 2 : GAP / 2),
        y: CARD_TOP,
        w: CARD_W,
        h: CARD_H,
    }));
    /** The guns of each commando, the beam first. */
    readonly models: THREE.Object3D[][];
    private readonly root = new THREE.Group();
    /** The middle of each gun's box in its own axes, and its scale. */
    private readonly middles: THREE.Vector3[][];
    private readonly scales: number[][];
    private hovered = -1;
    private time = 0;

    constructor(main: Main) {
        super(main);
        main.scene.add(this.root);
        // a light from over the shoulder, so the guns show their shapes
        const light = new THREE.DirectionalLight(0xffffff, 2.4);
        this.root.add(light, light.target);
        this.models = COMMANDOS.map((c) =>
            c.weapons.map((w) => {
                const model = Gfx.model(w.model);
                this.root.add(model);
                return model;
            }),
        );
        this.middles = this.models.map((guns) =>
            guns.map((gun) =>
                new THREE.Box3()
                    .setFromObject(gun)
                    .getCenter(new THREE.Vector3()),
            ),
        );
        this.scales = this.models.map((guns) =>
            guns.map((gun) => {
                const size = new THREE.Box3()
                    .setFromObject(gun)
                    .getSize(new THREE.Vector3());
                return GUN_LENGTH / Math.max(size.x, size.y, size.z);
            }),
        );
    }

    override show(): void {
        this.main.freeMouse();
        Audio.playMusic("theme");
        this.place();
    }

    override dispose(): void {
        this.root.removeFromParent();
    }

    /** The card under a point of the HUD, or -1. */
    cardAt(x: number, y: number): number {
        return this.cards.findIndex(
            (c) => x >= c.x && x < c.x + c.w && y >= c.y && y < c.y + c.h,
        );
    }

    /** Picks out a commando, with a blip, without starting yet. */
    pick(id: number): void {
        const n = COMMANDOS.length;
        const next = ((id % n) + n) % n;
        if (next === this.chosen) return;
        Audio.play("click", 0.6);
        this.chosen = next;
    }

    /** Starts a new game with a commando. */
    start(id: number): void {
        this.chosen = id;
        Audio.play("pick");
        this.main.newGame(id);
    }

    override update(dt: number): void {
        this.time += dt;
        const main = this.main;
        main.ship.update(dt);
        main.ship.flyby(main.camera, this.time);
        this.place();

        const input = main.input;
        const over = this.cardAt(input.mouse.x, input.mouse.y);
        if (over !== this.hovered) {
            this.hovered = over;
            if (over >= 0) this.pick(over);
        }
        if (input.isPressed("Escape")) {
            main.showMenu();
            return;
        }
        if (input.isPressed("ArrowLeft")) this.pick(this.chosen - 1);
        if (input.isPressed("ArrowRight") || input.isPressed("Tab"))
            this.pick(this.chosen + 1);
        if (input.isPressed("Enter") || input.isPressed("Space")) {
            this.start(this.chosen);
            return;
        }
        for (const click of input.clicks) {
            const i = this.cardAt(click.x, click.y);
            if (i >= 0) {
                this.start(i);
                return;
            }
        }
    }

    /**
     * Floats the guns in front of the camera, each over its card, barrels
     * to the right, the chosen pair bigger and rocking.
     */
    private place(): void {
        const camera = this.main.camera;
        camera.updateMatrixWorld();
        right.setFromMatrixColumn(camera.matrixWorld, 0);
        up.setFromMatrixColumn(camera.matrixWorld, 1);
        back.setFromMatrixColumn(camera.matrixWorld, 2);
        const halfHeight =
            GUN_DEPTH * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
        const halfWidth = halfHeight * camera.aspect;
        this.models.forEach((guns, i) => {
            const card = this.cards[i]!;
            const chosen = i === this.chosen;
            const rock = chosen ? Math.sin(this.time * ROCK_SPEED) * ROCK : 0;
            const c = Math.cos(rock);
            const s = Math.sin(rock);
            turnedRight.copy(right).multiplyScalar(c).addScaledVector(back, s);
            turnedBack.copy(back).multiplyScalar(c).addScaledVector(right, -s);
            // the model's barrel (-Y) to the right, its top (Z) up; its X is
            // mirrored (see Game.updateCamera)
            basis.makeBasis(
                turnedBack.clone().negate(),
                turnedRight.clone().negate(),
                up,
            );
            guns.forEach((gun, j) => {
                const scale = this.scales[i]![j]! * (chosen ? CHOSEN_SCALE : 1);
                gun.quaternion.setFromRotationMatrix(basis);
                gun.scale.setScalar(scale);
                const sx = ((card.x + card.w / 2) / Ui.WIDTH) * 2 - 1;
                const sy = 1 - (GUN_ROWS[j]! / Ui.HEIGHT) * 2;
                const target = camera.localToWorld(
                    new THREE.Vector3(
                        sx * halfWidth,
                        sy * halfHeight,
                        -GUN_DEPTH,
                    ),
                );
                centre
                    .copy(this.middles[i]![j]!)
                    .applyQuaternion(gun.quaternion)
                    .multiplyScalar(scale);
                gun.position.copy(target).sub(centre);
            });
        });
        const light = this.root.children[0] as THREE.DirectionalLight;
        light.position
            .copy(camera.position)
            .addScaledVector(up, 2)
            .addScaledVector(back, 1)
            .addScaledVector(right, -1);
        light.target.position.copy(camera.position).addScaledVector(back, -2);
    }

    override draw(ctx: CanvasRenderingContext2D): void {
        Ui.fillRect(ctx, 0, 0, Ui.WIDTH, Ui.HEIGHT, 0x05060c, 0.25);
        Ui.scanlines(ctx);
        this.centeredText(ctx, Lang.t("Choose your commando"), 3, 22, {
            color: 0xff9af0,
            shadow: SHADOW,
        });
        for (const [i, commando] of COMMANDOS.entries())
            this.drawCard(ctx, commando, this.cards[i]!, i === this.chosen);
        const touch = this.main.input.touchMode;
        this.centeredText(
            ctx,
            Lang.t(
                touch ? "Tap to choose" : "Arrows + Enter or mouse to choose",
            ) + (touch ? "" : `   ${Lang.t("Esc: back")}`),
            2,
            496,
            { color: 0x9ff4ff, shadow: SHADOW },
        );
    }

    private drawCard(
        ctx: CanvasRenderingContext2D,
        commando: Commando,
        card: Card,
        chosen: boolean,
    ): void {
        Ui.frame(
            ctx,
            card.x,
            card.y,
            card.w,
            card.h,
            chosen ? 0xff3ae0 : 0x2a6a80,
            chosen ? 1 : 0.75,
        );
        const color = chosen ? 0xffe0fa : 0x9ff4ff;
        const line = (value: string, y: number, scale = 1, tint = color) =>
            Ui.text(ctx, value, card.x, card.y + y, {
                scale,
                color: tint,
                align: "center",
                maxWidth: card.w / scale,
                shadow: SHADOW,
            });
        line(Lang.t(commando.name), 10, 3, chosen ? 0xffd23a : 0x9ff4ff);
        line(
            `${Lang.t("HEALTH {0}", [commando.health])}   ${Lang.t(
                "SPEED {0} M/S",
                [commando.speed],
            )}`,
            56,
            2,
        );
        commando.weapons.forEach((weapon, j) => {
            const y = 92 + j * 50;
            line(Lang.t(weapon.name).toUpperCase(), y, 2, 0xffb020);
            line(this.weaponLine(weapon), y + 24, 1);
        });
    }

    /** What a weapon does, in a line. */
    private weaponLine(weapon: Weapon): string {
        const parts = [
            Lang.t("DAMAGE {0}  EVERY {1} S", [weapon.damage, weapon.interval]),
        ];
        if (weapon.pierce) parts.push(Lang.t("PIERCES EVERY ALIEN IN LINE"));
        if (weapon.blast > 0)
            parts.push(Lang.t("BLAST {0} M", [Math.round(weapon.blast)]));
        return parts.join("   ");
    }
}
