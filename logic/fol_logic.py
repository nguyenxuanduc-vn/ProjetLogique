"""Syntaxe abstraite et sémantique compositionnelle du premier ordre fini."""
from dataclasses import dataclass, field
from typing import Any, Callable
from decimal import Decimal
import operator


@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Const:
    value: Any


@dataclass(frozen=True)
class Func:
    name: str
    args: tuple


@dataclass(frozen=True)
class Formula:
    op: str
    args: tuple


def Atom(name, *terms): return Formula('atom', (name, *terms))
def Not(f): return Formula('not', (f,))
def And(*fs): return Formula('and', fs)
def Or(*fs): return Formula('or', fs)
def Implies(a, b): return Formula('implies', (a, b))
def ForAll(v, f): return Formula('all', (v, f))
def Exists(v, f): return Formula('exists', (v, f))
def Compare(op, a, b): return Formula(op, (a, b))
def Eq(a, b): return Compare('=', a, b)


@dataclass
class Model:
    domain: tuple
    predicates: dict[str, Callable]
    functions: dict[str, Callable] = field(default_factory=dict)
    definitions: dict[str, tuple[tuple[str, ...], Formula]] = field(default_factory=dict)


def term_value(term, model: Model, assignment: dict):
    if isinstance(term, Var): return assignment[term.name]
    if isinstance(term, Const): return term.value
    if isinstance(term, Func):
        return model.functions[term.name](*(term_value(t, model, assignment) for t in term.args))
    raise TypeError(f'Terme inconnu : {term!r}')


def evaluate(formula: Formula, model: Model, assignment=None) -> bool:
    """Les quantificateurs parcourent le domaine entier ; les gardes typent les objets."""
    env = {} if assignment is None else assignment
    op, args = formula.op, formula.args
    if op == 'atom':
        name, *terms = args
        values = tuple(term_value(t, model, env) for t in terms)
        if name in model.definitions:
            names, body = model.definitions[name]
            if len(names) != len(values): raise ValueError('Arité incorrecte')
            return evaluate(body, model, dict(zip(names, values)))
        return bool(model.predicates[name](*values))
    if op == 'not': return not evaluate(args[0], model, env)
    if op == 'and': return all(evaluate(f, model, env) for f in args)
    if op == 'or': return any(evaluate(f, model, env) for f in args)
    if op == 'implies': return not evaluate(args[0], model, env) or evaluate(args[1], model, env)
    if op in ('all', 'exists'):
        var, body = args
        results = (evaluate(body, model, {**env, var.name: x}) for x in model.domain)
        return all(results) if op == 'all' else any(results)
    comparisons = {'=': operator.eq, '<': operator.lt, '>': operator.gt, '<=': operator.le, '>=': operator.ge}
    if op in comparisons:
        values = tuple(term_value(t, model, env) for t in args)
        # Les relations d'ordre numériques sont fausses sur les autres objets.
        if op != '=' and not all(type(v) in (int, float, Decimal) for v in values):
            return False
        return comparisons[op](*values)
    raise ValueError(f'Connecteur inconnu : {op}')


def render(f) -> str:
    if isinstance(f, Var): return f.name
    if isinstance(f, Const): return str(f.value)
    if isinstance(f, Func): return f.name + '(' + ','.join(map(render, f.args)) + ')'
    op, a = f.op, f.args
    if op == 'atom': return a[0] + '(' + ','.join(map(render, a[1:])) + ')'
    if op == 'not': return '¬' + render(a[0])
    if op in ('all', 'exists'): return ('∀' if op == 'all' else '∃') + render(a[0]) + ' (' + render(a[1]) + ')'
    return '(' + {'and': ' ∧ ', 'or': ' ∨ ', 'implies': ' → '}.get(op, ' ' + op + ' ').join(map(render, a)) + ')'
