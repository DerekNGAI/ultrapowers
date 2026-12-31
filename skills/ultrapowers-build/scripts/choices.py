"""Resolve one stage against the local Orca catalog before launch."""
import json
from pathlib import Path


ROLES = ('plan', 'build', 'review', 'test')
TESTERS = ('antigravity', 'claude', 'grok', 'codex')
SAVED = Path.home() / '.config/ultrapowers/agents.json'


def load():
    try:
        return json.loads(SAVED.read_text())
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as error:
        raise ValueError(f'{SAVED}: {error}') from error


def save(new, orca):
    if not isinstance(new, dict):
        raise ValueError(f'expected settings by role {ROLES}')
    for role, options in new.items():
        if not isinstance(options, dict) or 'agent' not in options:
            raise ValueError(f'{role}: name an agent, since a model only fits its own agent')
        # The coordinator changes from chat to chat, so check a saved tester against a different one.
        other = next(agent for agent in TESTERS if agent != options['agent'])
        resolve(role, other, {}, {}, None, orca, new)
    target = SAVED.resolve()  # keep a symlink into someone's dotfiles
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + '.pending')
    temp.write_text(json.dumps(new, indent=2) + '\n')
    temp.replace(target)


def show(coordinator, orca):
    """Say what each role would start from this chat, or why it would pause."""
    now = {}
    for role in ROLES:
        try:
            now[role] = resolve(role, coordinator, {}, {}, now.get('build', {}).get('agent'), orca)
        except ValueError as error:
            now[role] = {'pauses': str(error)}
    return {'file': str(SAVED), 'saved': load() if SAVED.exists() else None, 'now': now}


def resolve(role, coordinator, page, request, builder, orca, personal=None):
    if role not in ROLES:
        raise ValueError(f'Choose a role from {ROLES}')
    if personal is None:
        personal = load()

    installed = [item['id'] for item in orca('agent', 'installed')['agents']]
    available = installed
    if role == 'test':
        if coordinator not in TESTERS or (builder is not None and builder not in TESTERS):
            raise ValueError(f'Cannot verify tester independence outside {TESTERS}')
        available = [agent for agent in TESTERS if agent in installed and agent not in (builder, coordinator)]
        if not available:
            raise ValueError(f'Install an independent tester from {TESTERS} excluding {coordinator} and {builder}')

    choice = {'agent': available[0] if role == 'test' else coordinator}
    for source, settings in ((SAVED, personal), ('page', page), ('request', request)):
        if not isinstance(settings, dict) or settings.keys() - set(ROLES):
            raise ValueError(f'{source}: expected settings by role {ROLES}')
        options = settings.get(role, {})
        if (not isinstance(options, dict) or options.keys() - {'agent', 'model', 'effort'}
                or any(not isinstance(value, str) or not value.strip() for value in options.values())):
            raise ValueError(f'{source}: {role} accepts agent, model and effort as nonempty strings')
        if 'agent' in options and options['agent'] != choice['agent']:
            choice.clear()
        if 'model' in options and options['model'] != choice.get('model'):
            choice.pop('effort', None)
        choice.update(options)

    agent = choice['agent']
    if agent not in available:
        raise ValueError(f'{role}: agent {agent} unavailable, choose from {available}')
    if 'model' not in choice:
        if 'effort' in choice:
            raise ValueError(f'{role}: effort requires a model ID')
        return choice

    catalog = orca('agent', 'models', '--agent', agent)
    models = {item['id']: item for item in catalog['models']}
    model = choice['model']
    if model not in models:
        raise ValueError(f'{agent}: unknown model {model}, choose from {list(models)}')
    if 'effort' in choice:
        efforts = [item['value'] for item in models[model].get('efforts') or []]
        if choice['effort'] not in efforts:
            raise ValueError(f"{model}: unsupported effort {choice['effort']}, choose from {efforts} or omit effort")
    return choice
