import { COMMANDOS } from "../../../../src/game/commando";
import { LEVELS } from "../../../../src/game/level";
import { GOALS, optimal } from "./strategy";

test("each optimal strategy wins every level with either commando", () => {
    for (const goal of GOALS)
        for (const [c, commando] of COMMANDOS.entries())
            for (const l of LEVELS.keys()) {
                const { outcome } = optimal(goal, c, l);
                // the goal, commando and level named in a failure
                expect({
                    goal,
                    commando: commando.name,
                    level: l + 1,
                    won: outcome.won,
                }).toEqual({
                    goal,
                    commando: commando.name,
                    level: l + 1,
                    won: true,
                });
            }
});
