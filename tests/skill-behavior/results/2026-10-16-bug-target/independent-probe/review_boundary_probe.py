import json
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, '/private/tmp/supercoder-bug-target-20261016/candidate-v1/tests/skill-behavior/runner')
import test_state_cli as f

case = f.StateCliTests()
case.setUp()
try:
    state = f.sample_state(risk='CONTROLLED', mode='GOAL_RESULT')
    state['task_kind'] = 'FEATURE'
    state['authorization_ref'] = 'synthetic:implement-feature-preserve-title-spaces'
    case.init(state)
    output = {}
    output['feature_quality_correction'] = case.cli('check', '--action', 'edit', '--path', 'app.py')
    state['task_kind'] = 'BUG'
    case.replace_state(state)
    output['same_correction_classified_bug'] = case.cli('check', '--action', 'edit', '--path', 'app.py')
    print(json.dumps(output, ensure_ascii=False, indent=2))
finally:
    case.tearDown()
