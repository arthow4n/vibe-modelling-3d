"""Controls for the feature comparison. Keep the selected part in both full runs."""
from functools import partial


def rebuild(blank, finish, inspect, *, choices, selected):
    def make(value):
        base = blank()
        if not base.isValid():
            raise ValueError('Invalid stock')
        part = finish(base, value)
        if not part.isValid():
            raise ValueError('Invalid edit')
        return part

    result = make(choices[selected])

    def look(name, value):
        return inspect(result.copy() if name == selected else make(value), value)

    return result, {name: partial(look, name, value) for name, value in choices.items()}


def screen(blank, finish, inspect, *, choices, selected):
    """Only the two pads or the socket cutter. Never export this study."""
    tools = {name: finish(None, value) for name, value in choices.items()}
    return tools[selected], {name: partial(inspect, tools[name], value, local=True)
                             for name, value in choices.items()}
