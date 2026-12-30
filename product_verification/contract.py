"""Opt-in completeness check for products with a reviewed release inventory.

Iteration still uses Plan.evaluate and the shared CLI. Only the product supplies
the independent inventory, stages, fresh scope and release decision.
"""
from dataclasses import dataclass

from product_verification import Plan, Question, Status, UserRequirement


@dataclass(frozen=True)
class Contract:
    requirements: tuple[UserRequirement, ...]
    questions: tuple[Question, ...]

    def assess(self, plan: Plan, *, variant: str, scope: dict[str, str]):
        """Run *all* checks. Return a normal report and reasons to deny each target.

        Require exact evidence scope, even when an otherwise applicable source
        omits a key. Reject contradictory or stale companions of a good answer.
        Invalid plans still raise. Never consume a saved report or focused run.
        """
        if not self.requirements or not self.questions:
            raise ValueError('Empty release inventory')
        expected = {(q.requirement_id, q.id): q for q in self.questions}
        if (len(expected) != len(self.questions) or
                {r.id for r in self.requirements} != {q.requirement_id for q in self.questions}):
            raise ValueError('Incomplete release inventory')
        if plan.variant != variant or plan.scope != scope or not scope:
            raise ValueError('Wrong variant or stale plan scope')
        if plan.requirements != self.requirements or plan.non_applicable:
            raise ValueError('Changed requirement inventory or attempted exclusion')
        given = {(q.requirement_id, q.id): q for q in plan.questions}
        if given != expected:
            changed = sorted(k for k in expected.keys() | given.keys()
                             if expected.get(k) != given.get(k))
            raise ValueError(f'Changed or omitted obligations: {changed}')
        report = plan.evaluate()
        evidence = {e['id']: e for e in report['evidence']}
        denied = {}
        for row in report['requirements']:
            for q in row['questions']:
                target = (row['id'], q['id'])
                if q['status'] != Status.PASS or q['coverage'] != 'evidence' or not q['evidence']:
                    denied[target] = q['status'] or 'uncovered'
                elif q['out_of_scope'] or any(evidence[e]['scope'] != scope for e in q['evidence']):
                    denied[target] = 'stale or partial evidence scope'
        return report, denied
