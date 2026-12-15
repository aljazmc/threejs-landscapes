import * as THREE from "three";
import { fromThree, joint, jointRotation, toThree, vecToThree } from "../space";
import { alienOnRay, aliensOnRay } from "./aim";
import { RADIUS as ALIEN_RADIUS, Alien } from "./alien";
import { Audio } from "./audio";
import {
    type Commando,
    commandoOf,
    hitDamage,
    type Weapon,
    weaponBlast,
} from "./commando";
import { Flare, Fx } from "./fx";
import * as Gfx from "./gfx";
import { drawHud } from "./hud";
import { MOUSE_LEFT } from "./input";
import { hasNext, LEVELS, type Level, levelOf } from "./level";
import type { Main } from "./main";
import { alertAll, gatheredPacks } from "./plans";
import { LASER_RANGE, SPECIES, SPEED, startHealth } from "./rules";
import type { SaveData } from "./save";
import { Screen } from "./screen";
import type { Ship } from "./ship";
import {
    onFireButton,
    onPauseButton,
    STICK_DEAD_ZONE,
    STICK_RADIUS,
    TOUCH_LOOK_SPEED,
    weaponPanelAt,
} from "./touch";
import * as Ui from "./ui";

interface Grenade {
    obj: THREE.Object3D;
    x: number;
    y: number;
    z: number;
    vx: number;
    vy: number;
    vz: number;
    age: number;
}

// the health, the weapons and the aliens' plans are in rules.ts
export const PLAYER_RADIUS = 0.3;
const EYE = 1.65;
/** Seconds the HEADSHOT text shows. */
const HEADSHOT_TIME = 0.9;
const GRENADE_SPEED = 24;
const GRENADE_GRAVITY = 5;
/** The explosion's loudness right beside the commando (1: as recorded). */
const EXPLOSION_VOLUME = 0.4;
/** The death screech's loudness right beside the commando (1: as recorded). */
const SCREECH_VOLUME = 0.4;
/** Radians per pixel. */
const MOUSE_SPEED = 0.0025;
const MAX_PITCH = 1.45;
const PATH_TIME = 0.25;

const W = Ui.WIDTH;
const GRENADE_NOSE = new THREE.Vector3(0, -1, 0);

const basis = new THREE.Matrix4();
const drumTurnQ = new THREE.Quaternion();

/**
 * The space commando against the ten aliens on board, in first person.
 * Distances are in meters, in the game's coordinates (see space.ts). The
 * commando walks 4 m/s like the aliens, sees from 1.65 m and fires the
 * laser gun (hits the first thing in line) or the grenade launcher
 * (explodes where the grenade hits; the alien hit takes the full damage,
 * the others around it less with the distance, up to 5 commando heights
 * away). Killing all aliens wins the level, and the last of the three
 * levels the game. The commando chosen (commando.ts) brings other health,
 * pace and weapons; the level (level.ts) tougher aliens.
 */
export class Game extends Screen {
    readonly commandoId: number;
    readonly commando: Commando;
    readonly levelIndex: number;
    readonly level: Level;
    readonly speed: number;
    readonly playerRadius = PLAYER_RADIUS;

    playerX = 0;
    playerY = 0;
    /** The commando looks along (cos yaw, sin yaw). */
    yaw = 0;
    pitch = 0;
    health: number;
    /** 0: the beam (laser or rail gun), 1: the grenade launcher. */
    weapon = 0;
    readonly reload = [0, 0];

    private readonly ship: Ship;
    private readonly root = new THREE.Group();
    private readonly fx: Fx;
    readonly aliens: Alien[] = [];
    readonly grenades: Grenade[] = [];
    private toPlayer: number[];
    private pathTime = 0;
    private packs = 0;

    private readonly guns: THREE.Object3D[];
    private readonly drum: THREE.Object3D | null;
    private readonly drumRest = new THREE.Quaternion();
    private drumTurn = 0;
    private switchTime = 0;
    private recoil = 0;
    private stride = 0;
    private shake = 0;
    private time = 0;
    triggerBlocked = true;

    private hurtTime = 0;
    private hitTime = 0;
    private headshotTime = 0;
    /** The joystick's tilt, up to 1 each way: x to the right, y down. */
    private stick = { x: 0, y: 0 };
    private touchFire = false;
    over = false;
    /** performance.now() when the game ended. */
    private overAt = 0;
    private victory = false;

    constructor(main: Main, state?: SaveData, commando = 0, level = 0) {
        super(main);
        this.commandoId = state?.commando ?? commando;
        this.commando = commandoOf(this.commandoId);
        this.levelIndex = Math.min(state?.level ?? level, LEVELS.length - 1);
        this.level = levelOf(this.levelIndex);
        this.speed = this.commando.speed;
        this.health = this.commando.health;
        this.ship = main.ship;
        main.scene.add(this.root);
        this.fx = new Fx(this.root, main.camera, main.lights);
        const ship = this.ship;

        if (!state) {
            const start = ship.playerStart;
            this.playerX = start.x;
            this.playerY = start.y;
            const a = (start.angle * Math.PI) / 180;
            this.yaw = Math.atan2(-Math.cos(a), Math.sin(a));
            ship.alienStarts.forEach((s, i) => {
                const species = i % SPECIES.length;
                const alien = new Alien(
                    species,
                    s.x,
                    s.y,
                    Math.random() * Math.PI * 2,
                    startHealth(species) * this.level.health,
                    this.root,
                );
                // if the start is in the way of a wall or prop, the nearest free cell
                if (!ship.circleFree(alien.x, alien.y, ALIEN_RADIUS)) {
                    const cell = ship.nearestFree(alien.x, alien.y);
                    alien.x = (cell % ship.width) + 0.5;
                    alien.y = Math.trunc(cell / ship.width) + 0.5;
                }
                this.aliens.push(alien);
            });
        } else this.setState(state);

        this.guns = this.commando.weapons.map((w) => Gfx.model(w.model));
        for (const gun of this.guns) this.root.add(gun);
        this.drum = joint(this.guns[1]!, "Drum");
        if (this.drum) this.drumRest.copy(this.drum.quaternion);
        this.toPlayer = ship.distances(
            Math.floor(this.playerX),
            Math.floor(this.playerY),
        );
        this.updateCamera(0);
    }

    override show(): void {
        this.triggerBlocked = true;
        if (!this.over) {
            if (!this.main.input.touchMode)
                this.main.lockMouse((dx, dy) => this.look(dx, dy));
            Audio.playMusic("combat");
        }
    }

    private look(relX: number, relY: number): void {
        if (this.over) return;
        this.yaw += relX * MOUSE_SPEED;
        this.pitch = THREE.MathUtils.clamp(
            this.pitch - relY * MOUSE_SPEED,
            -MAX_PITCH,
            MAX_PITCH,
        );
    }

    override dispose(): void {
        this.fx.dispose();
        this.root.removeFromParent();
    }

    /** Pauses to the main menu (Esc, or the browser let the mouse go). */
    pause(): void {
        this.main.freeMouse();
        this.main.showMenu("Paused. Play continues the mission.");
    }

    override update(dt: number): void {
        const input = this.main.input;
        this.time += dt;
        this.ship.update(dt);
        if (this.over) {
            for (const a of this.aliens) a.update(dt);
            this.fx.update(dt);
            this.fadeHud(dt);
            // or a tap, by a finger that came down after the end
            const tapped =
                input.touchMode &&
                input.clicks.some((c) => c.startedAt > this.overAt);
            const next = this.victory && hasNext(this.levelIndex);
            if (next && (input.isPressed("Enter") || tapped))
                this.main.newGame(this.commandoId, this.levelIndex + 1);
            else if (
                input.isPressed("Enter") ||
                input.isPressed("Escape") ||
                tapped
            )
                this.main.showMenu();
            return;
        }
        if (input.isPressed("Escape")) {
            this.pause();
            return;
        }
        // a click into the view takes the mouse again, without firing
        if (this.touchControls()) return;
        if (
            !input.touchMode &&
            !this.main.mouseLocked &&
            input.isPressed(MOUSE_LEFT)
        ) {
            this.main.lockMouse((dx, dy) => this.look(dx, dy));
            this.triggerBlocked = true;
        }

        this.movePlayer(dt);
        this.updateWeapons(dt);

        this.pathTime -= dt;
        if (this.pathTime <= 0) {
            this.pathTime = PATH_TIME;
            this.toPlayer = this.ship.distances(
                Math.floor(this.playerX),
                Math.floor(this.playerY),
            );
        }
        for (const a of this.aliens) {
            a.think(dt, this, this.ship, this.toPlayer);
            a.update(dt);
        }
        this.updatePacks();
        this.updateGrenades(dt);
        this.fx.update(dt);
        this.updateCamera(dt);
        this.fadeHud(dt);
        this.checkGoals();
    }

    /** The aliens' pace (m/s) for one of the commando's size, at this level. */
    get alienPace(): number {
        return SPEED * this.level.pace;
    }

    /** The weapon in hand. */
    get armed(): Weapon {
        return this.commando.weapons[this.weapon]!;
    }

    // --- the commando ---------------------------------------------------

    private movePlayer(dt: number): void {
        const input = this.main.input;
        let forward = 0;
        let side = 0;
        if (input.isDown("KeyW") || input.isDown("ArrowUp")) forward += 1;
        if (input.isDown("KeyS") || input.isDown("ArrowDown")) forward -= 1;
        if (input.isDown("KeyD") || input.isDown("ArrowRight")) side += 1;
        if (input.isDown("KeyA") || input.isDown("ArrowLeft")) side -= 1;
        let len = Math.sqrt(forward * forward + side * side);
        // the joystick walks slower when tilted less
        let pace = 1;
        if (len === 0) {
            const tilt = Math.hypot(this.stick.x, this.stick.y);
            if (tilt > STICK_DEAD_ZONE) {
                forward = -this.stick.y;
                side = this.stick.x;
                len = tilt;
                pace = Math.min(1, tilt);
            }
        }
        if (len === 0) {
            this.stride *= 0.9;
            return;
        }
        // right of the view is (-sin yaw, cos yaw), as the camera sees it
        const c = Math.cos(this.yaw);
        const s = Math.sin(this.yaw);
        const dx = ((c * forward - s * side) / len) * this.speed * pace * dt;
        const dy = ((s * forward + c * side) / len) * this.speed * pace * dt;
        if (
            this.placeFree(this.playerX + dx, this.playerY, PLAYER_RADIUS, null)
        )
            this.playerX += dx;
        if (
            this.placeFree(this.playerX, this.playerY + dy, PLAYER_RADIUS, null)
        )
            this.playerY += dy;
        // a footstep at the bottom of each bob of the view
        const step = Math.floor(this.stride / Math.PI);
        this.stride += dt * 10 * pace;
        if (Math.floor(this.stride / Math.PI) !== step)
            Audio.play("step", 0.35);
    }

    /** True when a figure of radius r at (x, y) overlaps no wall, prop, alien nor the player. */
    private placeFree(
        x: number,
        y: number,
        r: number,
        self: Alien | null,
    ): boolean {
        if (!this.ship.circleFree(x, y, r)) return false;
        const px = this.playerX;
        const py = this.playerY;
        if (self) {
            const d = PLAYER_RADIUS + r;
            if ((x - px) * (x - px) + (y - py) * (y - py) < d * d) return false;
        }
        for (const a of this.aliens) {
            if (a === self || a.dead) continue;
            const d = (self ? r : PLAYER_RADIUS) + ALIEN_RADIUS;
            const now = self
                ? (a.x - self.x) * (a.x - self.x) +
                  (a.y - self.y) * (a.y - self.y)
                : (a.x - px) * (a.x - px) + (a.y - py) * (a.y - py);
            const next = (a.x - x) * (a.x - x) + (a.y - y) * (a.y - y);
            // moving away from someone it already overlaps is allowed
            if (next < d * d && next < now) return false;
        }
        return true;
    }

    /** Moves an alien by (dx, dy), sliding along what is in the way; returns the distance moved. */
    moveCircle(alien: Alien, dx: number, dy: number): number {
        const x0 = alien.x;
        const y0 = alien.y;
        if (this.placeFree(alien.x + dx, alien.y, ALIEN_RADIUS, alien))
            alien.x += dx;
        if (this.placeFree(alien.x, alien.y + dy, ALIEN_RADIUS, alien))
            alien.y += dy;
        return Math.sqrt(
            (alien.x - x0) * (alien.x - x0) + (alien.y - y0) * (alien.y - y0),
        );
    }

    /** How far (m) a point on the floor plan is from the commando. */
    distanceTo(x: number, y: number): number {
        return Math.sqrt(
            (x - this.playerX) * (x - this.playerX) +
                (y - this.playerY) * (y - this.playerY),
        );
    }

    /** An alien hit: it splats, or screeches as it dies. */
    private hurtAlien(a: Alien, damage: number): void {
        const pack = a.pack;
        a.hurt(damage);
        if (pack) this.packCharge(pack);
        this.alertAll(a);
        Audio.playAt(
            a.dead ? "screech" : "splat",
            this.distanceTo(a.x, a.y),
            a.dead ? SCREECH_VOLUME : 0.6,
        );
    }

    // --- the aliens' plans (see plans.ts) --------------------------------

    /** An alien was hurt: the whole ship turns hostile. */
    private alertAll(hit: Alien): void {
        alertAll(
            hit,
            this.aliens,
            this.ship,
            this.playerX,
            this.playerY,
            (a) => this.distanceTo(a.x, a.y),
            () => ++this.packs,
        );
    }

    /** The pack charges together. */
    packCharge(pack: number): void {
        for (const a of this.aliens) if (a.pack === pack) a.charge();
    }

    /** A pack charges once all of it has gathered. */
    private updatePacks(): void {
        for (const pack of gatheredPacks(this.aliens, this.ship))
            this.packCharge(pack);
    }

    hurtPlayer(damage: number): void {
        if (this.over) return;
        Audio.play("hurt");
        this.health = Math.max(0, this.health - damage);
        this.hurtTime = 0.5;
        this.shake = Math.max(this.shake, 0.12);
        if (this.health <= 0) this.finish(false);
    }

    private forward(): THREE.Vector3 {
        const cp = Math.cos(this.pitch);
        return new THREE.Vector3(
            Math.cos(this.yaw) * cp,
            Math.sin(this.yaw) * cp,
            Math.sin(this.pitch),
        );
    }

    private eye(): THREE.Vector3 {
        const bob = Math.sin(this.stride) * 0.04 * Math.min(1, this.stride);
        return new THREE.Vector3(this.playerX, this.playerY, EYE + bob);
    }

    private updateCamera(dt: number): void {
        const cam = this.main.camera;
        const e = this.eye();
        const f = this.forward();
        this.shake = Math.max(0, this.shake - dt);
        const jitter = this.shake * this.shake * 2;
        e.x += (Math.random() - 0.5) * jitter;
        e.y += (Math.random() - 0.5) * jitter;
        e.z += (Math.random() - 0.5) * jitter;
        toThree(e.x, e.y, e.z, cam.position);
        cam.up.set(0, 0, 1);
        cam.lookAt(toThree(e.x + f.x, e.y + f.y, e.z + f.z));

        // the gun in the right hand, lowered while switching, kicked back by shots
        const r = new THREE.Vector3(0, 0, 1).cross(f).normalize();
        const u = f.clone().cross(r);
        this.recoil = Math.max(0, this.recoil - dt * 1.5);
        this.switchTime = Math.max(0, this.switchTime - dt);
        const lower =
            this.switchTime > 0
                ? Math.sin((this.switchTime / 0.3) * Math.PI) * 0.25
                : 0;
        const sway = Math.sin(this.stride * 0.5) * 0.012;
        const p = e
            .clone()
            .addScaledVector(f, 0.42 - this.recoil)
            .addScaledVector(r, 0.2 + sway)
            .addScaledVector(u, -0.24 - lower + Math.abs(sway));
        // the game's gun matrix takes the model's X to r, Y to -f and Z to
        // u in its mirrored model axes; in three.js and the model's own axes:
        basis.makeBasis(
            new THREE.Vector3(-r.x, r.y, -r.z),
            new THREE.Vector3(-f.x, f.y, -f.z),
            new THREE.Vector3(u.x, -u.y, u.z),
        );
        this.guns.forEach((gun, i) => {
            gun.visible = i === this.weapon;
            gun.quaternion.setFromRotationMatrix(basis);
            toThree(p.x, p.y, p.z, gun.position);
        });
        this.drumTurn = Math.max(0, this.drumTurn - dt * 4);
        if (this.drum)
            this.drum.quaternion
                .copy(this.drumRest)
                .multiply(
                    jointRotation(
                        0,
                        0,
                        ((1 - this.drumTurn) * Math.PI) / 3,
                        drumTurnQ,
                    ),
                );
    }

    // --- weapons --------------------------------------------------------

    private updateWeapons(dt: number): void {
        const input = this.main.input;
        for (let i = 0; i < 2; i++)
            this.reload[i] = Math.max(0, this.reload[i]! - dt);
        if (input.isPressed("Digit1") || input.isPressed("Numpad1"))
            this.select(0);
        if (input.isPressed("Digit2") || input.isPressed("Numpad2"))
            this.select(1);
        const trigger =
            input.isDown("Space") || input.isDown(MOUSE_LEFT) || this.touchFire;
        if (!trigger) this.triggerBlocked = false;
        if (
            !trigger ||
            this.triggerBlocked ||
            this.switchTime > 0.15 ||
            this.reload[this.weapon]! > 0
        )
            return;
        if (this.armed.kind === "beam") this.fireBeam(this.armed);
        else this.fireGrenade(this.armed);
    }

    private select(w: number): void {
        if (w === this.weapon) return;
        this.weapon = w;
        this.switchTime = 0.3;
    }

    /** Where the shots leave the gun, in the game. */
    private muzzle(): THREE.Vector3 {
        const gun = this.guns[this.weapon]!;
        const m = joint(gun, "Muzzle") ?? gun;
        gun.updateMatrixWorld(true);
        return fromThree(m.getWorldPosition(new THREE.Vector3()));
    }

    /**
     * A beam: the first alien in the line of fire is hit, or every one up
     * to the wall if it pierces.
     */
    private fireBeam(weapon: Weapon): void {
        this.reload[this.weapon] = weapon.interval;
        this.recoil = weapon.pierce ? 0.1 : 0.05;
        const o = this.eye();
        const d = this.forward();
        const wall = this.ship.raycast(
            o.x,
            o.y,
            o.z,
            d.x,
            d.y,
            d.z,
            LASER_RANGE,
        );
        const hits = weapon.pierce
            ? aliensOnRay(this.aliens, o, d, wall)
            : [alienOnRay(this.aliens, o, d, wall)];
        const end = weapon.pierce ? wall : hits[0]!.dist;
        this.fx.beam(
            this.muzzle(),
            o.clone().addScaledVector(d, end),
            weapon.color,
        );
        Audio.play(weapon.sound, 0.7);
        for (const hit of hits) {
            if (!hit.alien) continue;
            const p = o.clone().addScaledVector(d, hit.dist);
            const headshot = hit.alien.headOnRay(o, d);
            if (headshot) this.headshot();
            this.hurtAlien(hit.alien, hitDamage(weapon, headshot));
            this.fx.splash(p.x, p.y, p.z, 5);
            this.hitTime = 0.15;
        }
    }

    private fireGrenade(weapon: Weapon): void {
        this.reload[this.weapon] = weapon.interval;
        this.recoil = 0.14;
        this.drumTurn = 1;
        this.shake = Math.max(this.shake, 0.08);
        const m = this.muzzle();
        const d = this.forward();
        // aim the shell so it flies along the line of sight to what the crosshair is on
        const o = this.eye();
        const target = o
            .clone()
            .addScaledVector(
                d,
                this.ship.raycast(o.x, o.y, o.z, d.x, d.y, d.z, 40),
            );
        const dir = target.sub(m).normalize();
        const obj = new THREE.Group();
        obj.add(Gfx.model("grenade"));
        toThree(m.x, m.y, m.z, obj.position);
        obj.quaternion.setFromUnitVectors(GRENADE_NOSE, vecToThree(dir));
        this.root.add(obj);
        this.grenades.push({
            obj,
            x: m.x,
            y: m.y,
            z: m.z,
            vx: dir.x * GRENADE_SPEED,
            vy: dir.y * GRENADE_SPEED,
            vz: dir.z * GRENADE_SPEED + 0.8,
            age: 0,
        });
        this.fx.flare(Flare.LauncherFlash, m.x, m.y, m.z, 0.6, 0.1);
        this.fx.light(m.x, m.y, m.z, 0xff8040, 2, 0.12);
        Audio.play(weapon.sound, 0.7);
    }

    private updateGrenades(dt: number): void {
        let i = 0;
        while (i < this.grenades.length) {
            const g = this.grenades[i]!;
            g.age += dt;
            g.vz -= GRENADE_GRAVITY * dt;
            const v = new THREE.Vector3(g.vx, g.vy, g.vz);
            const step = v.length() * dt;
            const d = v.normalize();
            const o = new THREE.Vector3(g.x, g.y, g.z);
            const wall = this.ship.raycast(g.x, g.y, g.z, d.x, d.y, d.z, step);
            const hit = alienOnRay(this.aliens, o, d, wall);
            if (hit.alien || wall < step || g.age > 6) {
                const headshot = hit.alien?.headOnRay(o, d) ?? false;
                const p = o.addScaledVector(d, Math.max(0, hit.dist - 0.1));
                this.explode(p, hit.alien, headshot);
                g.obj.removeFromParent();
                this.grenades.splice(i, 1);
                continue;
            }
            g.x += d.x * step;
            g.y += d.y * step;
            g.z += d.z * step;
            toThree(g.x, g.y, g.z, g.obj.position);
            g.obj.quaternion.setFromUnitVectors(GRENADE_NOSE, vecToThree(d));
            this.fx.flare(Flare.LauncherFlash, g.x, g.y, g.z, 0.25, 0.12);
            i++;
        }
    }

    /**
     * The target (the alien hit, if any) takes the launcher's full damage,
     * three times that in the head; every other alien within its blast
     * radius the more, the nearer it is.
     */
    private explode(
        p: THREE.Vector3,
        target: Alien | null,
        headshot = false,
    ): void {
        this.fx.explode(p.x, p.y, Math.max(0, p.z - 0.4));
        Audio.playAt(
            "explosion",
            this.distanceTo(p.x, p.y) * 0.5,
            EXPLOSION_VOLUME,
        );
        const launcher = this.commando.weapons[1];
        for (const a of this.aliens) {
            if (a.dead) continue;
            let damage = 0;
            if (a === target) {
                damage = hitDamage(launcher, headshot);
                if (headshot) this.headshot();
            } else {
                const horizontal = Math.max(
                    0,
                    Math.sqrt(
                        (a.x - p.x) * (a.x - p.x) + (a.y - p.y) * (a.y - p.y),
                    ) - a.hitRadius,
                );
                const vertical = p.z - THREE.MathUtils.clamp(p.z, 0, a.height);
                const d = Math.sqrt(
                    horizontal * horizontal + vertical * vertical,
                );
                damage = weaponBlast(launcher, d);
            }
            if (damage > 0) {
                this.hurtAlien(a, damage);
                this.fx.splash(a.x, a.y, a.height * 0.6, 4);
                this.hitTime = 0.15;
            }
        }
        const near = this.distanceTo(p.x, p.y);
        this.shake = Math.max(
            this.shake,
            0.45 * THREE.MathUtils.clamp(1 - near / 25, 0.15, 1),
        );
    }

    // --- touchscreens ---------------------------------------------------

    /**
     * Gives each finger that touched down its job: the pause button, a
     * weapon panel, the fire button, the joystick (the first finger on the
     * left half, where it lands) or looking around (any other). Returns
     * true when the game was paused.
     */
    private touchControls(): boolean {
        const input = this.main.input;
        for (const t of input.began) {
            if (onPauseButton(t.x, t.y)) {
                this.pause();
                return true;
            }
            const panel = weaponPanelAt(t.x, t.y);
            if (panel >= 0) {
                t.role = "weapon";
                this.select(panel);
                continue;
            }
            if (onFireButton(t.x, t.y)) {
                t.role = "fire";
                continue;
            }
            const steering = [...input.touches.values()].some(
                (o) => o.role === "move",
            );
            t.role = t.x < W / 2 && !steering ? "move" : "look";
        }
        this.stick = { x: 0, y: 0 };
        this.touchFire = false;
        for (const t of input.touches.values()) {
            if (t.role === "fire") this.touchFire = true;
            else if (t.role === "look") {
                this.yaw += (t.x - t.prevX) * TOUCH_LOOK_SPEED;
                this.pitch = THREE.MathUtils.clamp(
                    this.pitch - (t.y - t.prevY) * TOUCH_LOOK_SPEED,
                    -MAX_PITCH,
                    MAX_PITCH,
                );
            } else if (t.role === "move") {
                const x = (t.x - t.startX) / STICK_RADIUS;
                const y = (t.y - t.startY) / STICK_RADIUS;
                const tilt = Math.hypot(x, y);
                const k = tilt > 1 ? 1 / tilt : 1;
                this.stick = { x: x * k, y: y * k };
            }
        }
        return false;
    }

    // --- HUD ------------------------------------------------------------

    private fadeHud(dt: number): void {
        this.hurtTime = Math.max(0, this.hurtTime - dt);
        this.hitTime = Math.max(0, this.hitTime - dt);
        this.headshotTime = Math.max(0, this.headshotTime - dt);
    }

    /** A hit in the head: its sound and the HEADSHOT text. */
    private headshot(): void {
        Audio.play("headshot", 0.8);
        this.headshotTime = HEADSHOT_TIME;
    }

    override draw(ctx: CanvasRenderingContext2D): void {
        const input = this.main.input;
        drawHud(
            ctx,
            {
                over: this.over,
                victory: this.victory,
                time: this.time,
                health: this.health,
                commando: this.commando,
                weapon: this.weapon,
                armed: this.armed,
                reload: this.reload,
                hurtTime: this.hurtTime,
                hitTime: this.hitTime,
                headshotTime: this.headshotTime,
                aliens: this.aliens,
                levelIndex: this.levelIndex,
                section: this.ship.sectionName(this.playerX, this.playerY),
                touch: input.touchMode,
                touches: input.touches,
                stick: this.stick,
                touchFire: this.touchFire,
            },
            (value, scale, y, style) =>
                this.centeredText(ctx, value, scale, y, style),
        );
    }

    // --- victory and defeat ---------------------------------------------

    private checkGoals(): void {
        if (!this.over && !this.aliens.some((a) => !a.dead)) this.finish(true);
    }

    private finish(victory: boolean): void {
        this.over = true;
        this.overAt = performance.now();
        this.victory = victory;
        if (victory && hasNext(this.levelIndex)) {
            // a level cleared: a fanfare, and quiet until the next wave
            Audio.playMusic(null);
            Audio.play("levelup");
        } else Audio.playMusic(victory ? "victory" : "defeat", true);
        this.main.game = null;
        this.main.freeMouse();
    }

    // --- saving ---------------------------------------------------------

    getState(): SaveData {
        return {
            player: {
                x: this.playerX,
                y: this.playerY,
                yaw: this.yaw,
                pitch: this.pitch,
                health: this.health,
                weapon: this.weapon,
            },
            aliens: this.aliens.map((a) => a.getState()),
            commando: this.commandoId,
            level: this.levelIndex,
        };
    }

    private setState(s: SaveData): void {
        this.playerX = s.player.x;
        this.playerY = s.player.y;
        this.yaw = s.player.yaw;
        this.pitch = s.player.pitch;
        this.health = s.player.health;
        this.weapon = s.player.weapon;
        for (const d of s.aliens) {
            const a = new Alien(
                d.species,
                d.x,
                d.y,
                d.angle,
                d.health,
                this.root,
            );
            a.angry = d.angry;
            this.aliens.push(a);
        }
    }
}
