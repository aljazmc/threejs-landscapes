import * as THREE from "three";
import {
    fromThree,
    joint,
    jointRotation,
    joints,
    nodeName,
    place,
} from "../space";
import * as Gfx from "./gfx";
import { bendAxis, bendJoint, bendScale, motion } from "./motion";

/** Seconds an alien takes to fall when it dies. */
export const DEATH_TIME = 1.1;

const delta = new THREE.Quaternion();

/** A knee or an elbow, bent along the axis of its natural bend (see motion.ts). */
interface Bend {
    joint: THREE.Object3D;
    rest: THREE.Quaternion;
    axis: THREE.Vector3;
    /** See bendScale. */
    scale: number;
}
const scratch = new THREE.Vector3();
/** The smallest and the largest ball around a head, for headshots. */
const HEAD_RADIUS = { min: 0.2, max: 0.4 };

/** Where an alien is and how far its moves are, for posing it. */
export interface PoseState {
    x: number;
    y: number;
    angle: number;
    time: number;
    walk: number;
    gait: number;
    attackTime: number;
    heavy: boolean;
    deathTime: number;
    flash: number;
}

/**
 * The joints of an alien's model (see assets-scripts/blender/scripts/
 * exportglb.py for their names) and its materials: poses them for its
 * walk, its blows, its fall and the flash of a hit.
 */
export class AlienRig {
    private readonly obj: THREE.Object3D;
    private readonly body: THREE.Object3D;
    private readonly bodyZ: number;
    private readonly head: THREE.Object3D | null;
    /** The ball around its head for headshots: its centre on the head joint. */
    private readonly headCentre = new THREE.Vector3();
    private readonly headRadius: number = HEAD_RADIUS.max;
    private readonly claws: THREE.Object3D[] = [];
    /** The elbow of each claw (null for a claw without one). */
    private readonly elbows: (Bend | null)[] = [];
    private readonly legsA: THREE.Object3D[] = [];
    private readonly legsB: THREE.Object3D[] = [];
    /** The knees of the LegA and of the LegB legs. */
    private readonly kneesA: Bend[] = [];
    private readonly kneesB: Bend[] = [];
    private readonly tails: THREE.Object3D[] = [];
    private hover = false;
    private readonly rest = new Map<THREE.Object3D, THREE.Quaternion>();
    private readonly materials: (
        | THREE.MeshBasicMaterial
        | THREE.MeshLambertMaterial
    )[];

    /** obj: the model, already in the scene; name: its species, for errors. */
    constructor(
        obj: THREE.Object3D,
        materials: (THREE.MeshBasicMaterial | THREE.MeshLambertMaterial)[],
        name: string,
    ) {
        this.obj = obj;
        this.materials = materials;
        const body = joint(obj, "Body");
        if (!body) throw new Error(`hullbreach: ${name} has no Body`);
        this.body = body;
        this.bodyZ = body.position.z;
        this.head = joint(obj, "Head");
        if (this.head) {
            const box = Gfx.bounds(this.head);
            const size = box.getSize(new THREE.Vector3());
            this.head.worldToLocal(box.getCenter(this.headCentre));
            this.headRadius = THREE.MathUtils.clamp(
                Math.max(size.x, size.y, size.z) / 2,
                HEAD_RADIUS.min,
                HEAD_RADIUS.max,
            );
        }
        const bend = (name: string): Bend | null => {
            const o = joint(obj, name);
            const axis = o && bendAxis(o.quaternion);
            return o && axis
                ? {
                      joint: o,
                      rest: o.quaternion.clone(),
                      axis,
                      scale: bendScale(name),
                  }
                : null;
        };
        for (const name of ["ClawR", "ClawL"]) {
            const claw = joint(obj, name);
            if (!claw) continue;
            this.claws.push(claw);
            this.elbows.push(bend(`${name} Elbow`));
        }
        for (const o of joints(obj)) {
            const name = nodeName(o);
            // the hips; an insect's leg bends below its knee
            const leg = /^Leg([AB]) \d+$/.exec(name);
            if (leg) {
                (leg[1] === "A" ? this.legsA : this.legsB).push(o);
                const knee = bend(`${name} Down`) ?? bend(`${name} Knee`);
                if (knee)
                    (leg[1] === "A" ? this.kneesA : this.kneesB).push(knee);
            }
            if (name.startsWith("Tail ")) this.tails.push(o);
            if (name === "Hover") this.hover = true;
        }
        for (const o of [
            this.body,
            this.head,
            ...this.claws,
            ...this.legsA,
            ...this.legsB,
            ...this.tails,
        ])
            if (o) this.rest.set(o, o.quaternion.clone());
    }

    /** Whether the ray from o along d (a unit vector) goes through the head. */
    headOnRay(o: THREE.Vector3, d: THREE.Vector3): boolean {
        if (!this.head) return false;
        const head = this.head.localToWorld(scratch.copy(this.headCentre));
        const c = fromThree(head);
        const v = c.sub(o);
        const t = v.dot(d);
        if (t < 0) return false;
        return v.lengthSq() - t * t <= this.headRadius * this.headRadius;
    }

    /** Poses the joint turned by the angles (the game's) from its rest. */
    private turn(
        o: THREE.Object3D | null | undefined,
        ax: number,
        ay: number,
        az: number,
    ): void {
        if (!o) return;
        const rest = this.rest.get(o);
        if (!rest) return;
        o.quaternion.copy(rest).multiply(jointRotation(ax, ay, az, delta));
    }

    /** Bends a knee or an elbow beyond its rest. */
    private bend(b: Bend | null | undefined, angle: number): void {
        if (b) bendJoint(b.joint, b.rest, b.axis, angle * b.scale);
    }

    pose(s: PoseState): void {
        place(this.obj, s.x, s.y, 0, s.angle);
        const m = motion({
            time: s.time,
            walk: s.walk,
            gait: s.gait,
            attackTime: s.attackTime,
            heavy: s.heavy,
            arms: this.claws.length,
            hover: this.hover,
        });

        for (const l of this.legsA) this.turn(l, m.hips, 0, 0);
        for (const l of this.legsB) this.turn(l, -m.hips, 0, 0);
        for (const k of this.kneesA) this.bend(k, m.kneeA);
        for (const k of this.kneesB) this.bend(k, m.kneeB);
        this.tails.forEach((t, k) => {
            this.turn(t, 0, 0, m.tail(k));
        });
        this.claws.forEach((claw, i) => {
            const arm = m.arms[i]!;
            this.turn(claw, arm.swing, 0, 0);
            this.bend(this.elbows[i], arm.bend);
        });
        this.turn(this.head, m.nod, 0, m.look);
        this.turn(this.body, m.lean, m.roll, 0);
        this.body.position.z = this.bodyZ + m.rise;

        if (s.deathTime > 0) {
            // keels over to its side and sinks, limbs going slack
            const u = s.deathTime / DEATH_TIME;
            const fall = Math.min(1, u * 1.6);
            this.turn(this.body, 0, (fall * fall * Math.PI) / 2, 0);
            this.body.position.z = this.bodyZ * (1 - 0.55 * fall) - 0.15 * u;
            this.claws.forEach((c, i) => {
                this.turn(c, -0.8 * fall, 0, 0);
                this.bend(this.elbows[i], 0.4 * fall);
            });
        }

        const f = s.flash > 0 ? 2.6 : 1.0;
        for (const mat of this.materials) mat.color.setScalar(f);
    }
}
