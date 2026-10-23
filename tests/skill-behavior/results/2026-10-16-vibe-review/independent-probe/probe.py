from pathlib import Path
from types import SimpleNamespace
import copy
import hashlib
import json
import tempfile

SOURCE = Path('/private/tmp/supercoder-vibe-20261016/package-v5/skills/superCoder/scripts/coder_state.py')
ns = {'__name__': 'readonly_probe', '__file__': str(SOURCE)}
exec(compile(SOURCE.read_text(), str(SOURCE), 'exec'), ns)
C = SimpleNamespace(**ns)
results = []

def note(name, **values):
    results.append({'case': name, **values})

def expect(code, fn):
    try:
        fn()
    except C.StateError as error:
        assert error.code == code, (code, error.code, str(error))
        return error.code
    raise AssertionError('expected ' + code)

def setup(root, name, risk='STANDARD'):
    repo = root / name
    repo.mkdir()
    project = repo / '.coder/probe'
    project.mkdir(parents=True)
    (repo / 'app.py').write_text('synthetic = 1\n')
    for relative in ['analysis/a.md', 'plans/a.md', 'mrs/next.md', 'handoff.md', 'context-summary.md', 'task-state.md', 'reviews/a.md', 'validation/a.md', 'requirement-delivery-summary.md']:
        p = project / relative
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('SYNTHETIC machine-branch probe, not actual review/validation.\n')
    state = dict(schema_version=C.SCHEMA, development_project_id='probe', mr_id='A', risk_mode=risk,
                 stage='RUNNING', stage_epoch=0, advancement_mode='GOAL_RESULT', confirmation_unit='mr',
                 execution_mode='continuous_project', execution_wait_state='NONE', authorization_ref='synthetic:scope',
                 goal_complete=False, allowed_paths=['*'], forbidden_paths=[], code_paths=['app.py'],
                 analysis_gate='PASSED', analysis_state='ANALYSIS_READY', blocking_question_count=0,
                 unresolved_semantic_decision_count=0, unsupported_negative_constraint_count=0,
                 source_chain={'analysis':'analysis/a.md','plan':'plans/a.md','mr':'plans/a.md'},
                 artifact_strategy='SINGLE_MR_PLAN', plan_confirmation='AUTO_CHECKED',
                 checkpoints={key:'PASS' for key in ('CP2','CP3','CP4','CP5')})
    return repo, project, state

def run(repo, command, state=None, **extra):
    args = dict(repo=str(repo), artifact_root=None, project_id='probe', command=command,
                evidence=[], delivery_path=[], path=[], action='read')
    args.update(extra)
    if state is not None:
        input_file = repo / 'synthetic-input.json'
        input_file.write_text(json.dumps(state))
        args['input'] = str(input_file)
    return C.execute(SimpleNamespace(**args))

def bind(repo, project, state, inline=False):
    code = C.code_digest(repo, project, state)
    for key, path, result in [('review','reviews/a.md','PASS'),('validation','validation/a.md','PASSED')]:
        path = 'light-task.md' if inline else path
        state[key] = dict(path=path,result=result,code_digest=code,evidence_digest=C.evidence_digest(project/path),command='synthetic:not-executed')
    isolation = dict(kind='subagent',agent_id='synthetic:reviewer',implementer_id='synthetic:implementer',context_mode='fork_none',dispatch_ref='synthetic:no-real-dispatch')
    state['review']['reviewer'] = isolation
    path = 'light-task.md' if inline else 'reviews/a.md'
    state['delivery_review'] = dict(profile='VIBE_CODING',scope='requirement',scope_paths=list(state['code_paths']),
                                  path=path,result='PASS',code_digest=C.delivery_code_digest(repo,project,state['code_paths']),
                                  evidence_digest=C.evidence_digest(project/path),reviewer=isolation,
                                  open_blocker_count=0,open_required_fix_count=0)

def disk(project):
    return {name:(project/name).read_bytes() for name in (*C.FILES,'light-task.md') if (project/name).exists()}

with tempfile.TemporaryDirectory(prefix='isolated-v5-', dir='/private/tmp') as tmp:
    root = Path(tmp)
    for kind in ('same-byte-retarget','same-final-multihop','directory-component','link-to-regular'):
        repo, project, state = setup(root,kind)
        (repo/'target-a.py').write_text('same bytes\n')
        (repo/'target-b.py').write_text('same bytes\n')
        alias = repo/'alias.py'
        if kind == 'same-final-multihop':
            (repo/'hop-a.py').symlink_to('target-a.py')
            (repo/'hop-b.py').symlink_to('target-a.py')
            alias.symlink_to('hop-a.py')
            state['code_paths'] = ['alias.py','hop-a.py','hop-b.py','target-a.py']
            def mutate():
                alias.unlink(); alias.symlink_to('hop-b.py')
        elif kind == 'directory-component':
            for name in ('a','b'):
                (repo/name).mkdir(); (repo/name/'app.py').write_text('same bytes\n')
            link = repo/'dir'
            link.symlink_to('a', target_is_directory=True)
            state['code_paths'] = ['dir/app.py']
            def mutate():
                link.unlink(); link.symlink_to('b', target_is_directory=True)
        else:
            alias.symlink_to('target-a.py')
            state['code_paths'] = ['alias.py','target-a.py','target-b.py']
            def mutate():
                alias.unlink()
                if kind == 'link-to-regular': alias.write_text('same bytes\n')
                else: alias.symlink_to('target-b.py')
        run(repo,'init',state)
        bind(repo,project,state)
        old_unit, old_delivery = state['review']['code_digest'], state['delivery_review']['code_digest']
        state.update(stage='VERIFYING',stage_epoch=1)
        run(repo,'transition',state,expected_epoch=0)
        mutate()
        snap = run(repo,'snapshot',delivery_path=state['code_paths'],evidence=['reviews/a.md'])
        assert snap['code_digest'] != old_unit
        assert snap['delivery_code_digest'] != old_delivery
        assert snap['code_digest'] == snap['delivery_code_digest']
        original = disk(project)
        candidate = copy.deepcopy(state)
        candidate.update(stage='ACCEPTED',stage_epoch=2)
        stale_review = expect('VERIFICATION_STALE',lambda: run(repo,'transition',candidate,expected_epoch=1))
        assert disk(project) == original
        candidate['review']['code_digest'] = snap['code_digest']
        stale_validation = expect('VERIFICATION_STALE',lambda: run(repo,'transition',candidate,expected_epoch=1))
        assert disk(project) == original
        bind(repo,project,candidate)
        candidate['next_unit'] = dict(unit_id='B',contract_revision=1,contract_path='mrs/next.md',cp4='PASS',dependency_evidence=[])
        run(repo,'transition',candidate,expected_epoch=1)
        assert run(repo,'check',action='complete')['allowed_actions'] == ['ACCEPT_CURRENT_UNIT']
        assert run(repo,'check',action='start-next')['allowed_actions'] == ['START_NEXT_UNIT']
        if kind == 'directory-component':
            link.unlink(); link.symlink_to('./b',target_is_directory=True)
        else:
            alias.unlink()
            alias.symlink_to('./hop-b.py' if kind == 'same-final-multihop' else './target-b.py' if kind == 'same-byte-retarget' else 'target-a.py')
        accepted_disk = disk(project)
        expect('VERIFICATION_STALE',lambda: run(repo,'check',action='start-next'))
        next_candidate = {**candidate,'mr_id':'B','stage':'RUNNING','stage_epoch':3,'next_unit':None}
        expect('VERIFICATION_STALE',lambda: run(repo,'transition',next_candidate,expected_epoch=2))
        assert disk(project) == accepted_disk
        note(kind,unit_changed=True,delivery_changed=True,same_algorithm=True,stale_review=stale_review,
             stale_validation=stale_validation,ledger_unchanged_on_failure=True,fresh_rebound_accepted=True,
             stale_start_next_and_next_transition_rejected=True)

    repo,project,state = setup(root,'shape')
    run(repo,'init',state)
    original = disk(project)
    for stage in ('RUNNING','VERIFYING','READY'):
        candidate = {**state,'stage':stage,'stage_epoch':1,'goal_complete':True}
        expect('STATE_TRANSITION_INVALID',lambda: run(repo,'transition',candidate,expected_epoch=0))
        assert disk(project) == original
    note('F1-nonaccepted-goal',rejected=3,ledger_unchanged=True)

    for risk in ('STANDARD','LIGHT'):
        for missing,code in [('review','COMPLETION_EVIDENCE_FAIL'),('reviewer','DELIVERY_REVIEW_ISOLATION_REQUIRED'),('validation','COMPLETION_EVIDENCE_FAIL')]:
            repo,project,state = setup(root,'init-'+risk+'-'+missing,risk)
            bind(repo,project,state)
            state['stage'] = 'ACCEPTED'
            if missing == 'reviewer': del state['review']['reviewer']
            else: del state[missing]
            expect(code,lambda: run(repo,'init',state))
            assert not disk(project)
        note('F4-init-'+risk,missing_review_reviewer_validation_rejected=True,no_machine_files=True)
    repo,project,state = setup(root,'valid-accepted-init')
    bind(repo,project,state)
    state['stage'] = 'ACCEPTED'
    run(repo,'init',state)
    assert run(repo,'check',action='complete')['allowed_actions'] == ['ACCEPT_CURRENT_UNIT']
    note('accepted-init-positive',accepted=True)

    for risk in ('STANDARD','LIGHT'):
        repo,project,state = setup(root,'final-'+risk,risk)
        run(repo,'init',state)
        bind(repo,project,state,inline=(risk=='LIGHT'))
        state.update(stage='ACCEPTED',stage_epoch=1,goal_complete=True)
        original = disk(project)
        bad = copy.deepcopy(state)
        del bad['delivery_review']
        expect('DELIVERY_REVIEW_REQUIRED',lambda: run(repo,'transition',bad,expected_epoch=0))
        assert disk(project) == original
        if risk == 'STANDARD':
            for path in ('reviews/../validation/a.md','reviews/alias.md'):
                if path.endswith('alias.md'): (project/path).symlink_to('../validation/a.md')
                bad = copy.deepcopy(state)
                bad['delivery_review'].update(path=path,evidence_digest=C.evidence_digest(project/'validation/a.md'))
                expect('DELIVERY_REVIEW_REQUIRED',lambda: run(repo,'transition',bad,expected_epoch=0))
                assert disk(project) == original
        run(repo,'transition',state,expected_epoch=0)
        assert run(repo,'check',action='complete')['allowed_actions'] == ['ACCEPT_CURRENT_UNIT']
        note('final-'+risk,missing_delivery_rejected=True,valid_final_accepted=True,formal_path_negatives=(risk=='STANDARD'))

    repo,project,state = setup(root,'plain-compat')
    expected = C.digest(json.dumps([['app.py',C.digest((repo/'app.py').read_bytes())]],ensure_ascii=False,separators=(',',':')).encode())
    assert C.code_digest(repo,project,state) == expected
    assert C.delivery_code_digest(repo,project,state['code_paths']) == expected
    run(repo,'init',state)
    candidate = {**state,'stage':'ACCEPTED','stage_epoch':1}
    for name in C.FILES:
        path=project/name
        path.write_text(C.render(path.read_text(),candidate))
    assert run(repo,'check',action='read')['allowed_actions']==['READ_CONTEXT']
    note('ordinary-hash-and-old-read',ordinary_hash_unchanged=True,legacy_missing_evidence_readable=True)

print(json.dumps({'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'results':results},ensure_ascii=False,indent=2))
