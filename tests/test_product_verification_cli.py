"""CLI outcomes carry their meaning in JSON, never distinct shell error codes."""
import json
from types import SimpleNamespace
import pytest
from product_verification import (Question, UserRequirement, UserSource, Evidence,
    Check, Plan, Status, cli)

REQ=UserRequirement('fixture.use','Usable product',UserSource('README.md','User asks usable product'))
QUESTIONS=(Question('geometry',REQ.id,'Geometry works', mode='CAD'),)
SCOPE={'design':'candidate'}
TARGET=(('fixture.use','geometry'),)
ARGS=['--variant','candidate']


def plan(status=Status.PASS):
    evidence=Evidence('fixture.check',TARGET,status,'Checked criterion','fixture.py',SCOPE)
    return Plan('candidate',(REQ,),SCOPE,(Check('fixture.check',TARGET,lambda:(evidence,)),), questions=QUESTIONS)


def read(capsys):
    captured=capsys.readouterr()
    payload=json.loads(captured.out)  # Rejects text prefixes or multiple documents.
    assert set(payload)=={'schema_version','variant','selected_checks','available_variants',
                          'available_checks','exit_reason','error','report','help'}
    assert payload['schema_version']==1 and payload['available_variants']==['candidate']
    return payload,captured.err


@pytest.mark.parametrize('status,reason,code',[
    (Status.PASS,'verification_complete',0),
    (Status.FAIL,'criterion_failed',0),
    (Status.UNKNOWN,'unresolved_evidence',0),
    (Status.INCONCLUSIVE,'unresolved_evidence',0)])
def test_completed_reports_exit_zero_and_preserve_engineering_outcomes(status,reason,code,capsys):
    assert cli(lambda variant:plan(status),('candidate',),argv=ARGS)==code
    result,stderr=read(capsys)
    assert result['variant']=='candidate'
    assert result['exit_reason']==reason and result['error'] is None
    assert result['report']['requirements'][0]['questions'][0]['status']==status
    assert result['available_checks']==['fixture.check']
    assert not stderr


def test_progress_never_pollutes_json_stdout(capsys):
    def factory(variant):
        print('planning progress')
        candidate=plan()
        def run():
            print('check progress')
            return candidate.checks[0].run()
        return Plan('candidate',(REQ,),SCOPE,(Check('fixture.check',TARGET,run),), questions=QUESTIONS)
    assert cli(factory,('candidate',),argv=ARGS)==0
    result,stderr=read(capsys)
    assert result['exit_reason']=='verification_complete'
    assert 'planning progress' in stderr and 'check progress' in stderr


def test_focused_selection_is_structured_and_uncovered_questions_stay_visible(capsys):
    candidate=plan()
    omitted=Check('fixture.omitted',((REQ.id,'other'),),
                  lambda:pytest.fail('Focused selection must not run omitted checks'))
    candidate=Plan('candidate',(REQ,),SCOPE,candidate.checks+(omitted,),
                   questions=QUESTIONS+(Question('other',REQ.id,'Other obligation','CAD'),))
    assert cli(lambda variant:candidate,('candidate',),argv=ARGS+['--check','fixture.check'])==0
    result,_=read(capsys)
    assert result['selected_checks']==['fixture.check'] and result['report']['focused']
    assert result['exit_reason']=='unresolved_evidence' and result['error'] is None
    assert [q['status'] for q in result['report']['requirements'][0]['questions']]==['PASS','UNKNOWN']


@pytest.mark.parametrize('argv',[[],['--bogus'],['--check'],['--variant','absent'],
    ARGS+['--json'],ARGS+['--human'],ARGS+['--output','summary.json']])
def test_argument_errors_are_json_with_choices_and_no_argparse_exit_two(argv,capsys):
    assert cli(lambda variant:pytest.fail('Must not run an invalid invocation'),('candidate',),argv=argv)==1
    result,_=read(capsys)
    assert result['exit_reason']=='argument_error'
    assert result['error']['stage']=='arguments' and result['report'] is None
    if 'absent' in argv:
        assert result['variant']=='absent'


def test_unknown_check_lists_valid_names_without_running_checks(capsys):
    assert cli(lambda variant:plan(),('candidate',),argv=ARGS+['--check','misspelled'])==1
    result,_=read(capsys)
    assert result['exit_reason']=='argument_error' and result['report'] is None
    assert result['error']['stage']=='selection'
    assert result['available_checks']==['fixture.check']


@pytest.mark.parametrize('stage',['planning','verification'])
@pytest.mark.parametrize('error',[KeyError('program bug'),SystemExit(7),KeyboardInterrupt()])
def test_runtime_errors_interrupts_and_unexpected_exits_emit_json(stage,error,capsys):
    def broken(*args):
        print('before error')
        raise error
    factory=broken if stage=='planning' else lambda variant:SimpleNamespace(checks=(),evaluate=broken)
    assert cli(factory,('candidate',),argv=ARGS)==1
    result,stderr=read(capsys)
    assert result['exit_reason']==('interrupted' if isinstance(error,KeyboardInterrupt) else 'execution_error')
    assert result['error']['stage']==stage and result['error']['type']==type(error).__name__
    assert result['report'] is None and 'before error' in stderr


@pytest.mark.parametrize('value',[float('nan'),object()])
def test_invalid_json_evidence_cannot_emit_nonstandard_json_or_claim_a_result(value,capsys):
    report=plan().evaluate()
    report['bad_quantity']=value
    assert cli(lambda variant:SimpleNamespace(checks=(),evaluate=lambda selected:report),
               ('candidate',),argv=ARGS)==1
    result,_=read(capsys)
    assert result['exit_reason']=='report_error' and result['report'] is None
    assert result['error']['stage']=='serialization'


def test_excessively_nested_report_still_emits_a_json_error(capsys):
    nested={}
    for _ in range(60):
        nested={'child':nested}
    report=plan().evaluate()
    report['invalid_detail']=nested
    assert cli(lambda variant:SimpleNamespace(checks=(),evaluate=lambda selected:report),
               ('candidate',),argv=ARGS)==1
    result,_=read(capsys)
    assert result['exit_reason']=='report_error' and result['report'] is None
    assert result['error']['type']=='RecursionError'


@pytest.mark.parametrize('extra',[[],['--help']])
def test_invalid_check_metadata_cannot_poison_the_error_envelope(extra,capsys):
    candidate=Plan('candidate',(REQ,),SCOPE,(Check(object(),TARGET,lambda:()),), questions=QUESTIONS)
    assert cli(lambda variant:candidate,('candidate',),argv=ARGS+extra)==1
    result,_=read(capsys)
    assert result['exit_reason']=='execution_error' and result['report'] is None
    assert result['available_checks'] is None
    assert result['error']['message']=='Declared check IDs must be nonempty strings'


def test_invalid_variant_configuration_is_a_json_error_not_a_poisoned_envelope(capsys):
    assert cli(lambda variant:plan(),(object(),),argv=['--help'])==1
    captured=capsys.readouterr()
    result=json.loads(captured.out)
    assert result['exit_reason']=='execution_error' and result['report'] is None
    assert result['available_variants']==[]


def test_help_is_a_successful_json_response_without_running_verification(capsys):
    assert cli(lambda variant:pytest.fail('Generic help must not build a plan'),
               ('candidate',),argv=['--help'])==0
    result,_=read(capsys)
    assert result['exit_reason']=='help_requested' and '--variant' in result['help']
    assert result['variant'] is None and result['available_checks'] is None
    assert result['report'] is None and result['error'] is None


def test_variant_help_lists_actual_checks_without_computation(capsys):
    candidate=Plan('candidate',(REQ,),SCOPE,(Check('named.check',TARGET,
        lambda:pytest.fail('Help must not execute checks')),), questions=QUESTIONS)
    assert cli(lambda variant:candidate,('candidate',),argv=ARGS+['--help'])==0
    result,_=read(capsys)
    assert result['variant']=='candidate' and result['available_checks']==['named.check']
    assert result['exit_reason']=='help_requested' and result['report'] is None


def test_variant_help_still_exposes_programming_configuration_errors(capsys):
    candidate=Plan('candidate',(REQ,),SCOPE,(Check('bad.check',(('absent','id'),),lambda:()),), questions=QUESTIONS)
    assert cli(lambda variant:candidate,('candidate',),argv=ARGS+['--help'])==1
    result,_=read(capsys)
    assert result['exit_reason']=='execution_error' and result['error']['type']=='ValueError'
    assert result['report'] is None


def test_mixed_evidence_survives_the_command_reason(capsys):
    questions=(Question('geometry',REQ.id,'Geometry works', mode='CAD'),Question('use',REQ.id,'User accepts use','physical'),
               Question('life',REQ.id,'Durability is known','physical'))
    requirement=UserRequirement(REQ.id,REQ.text,REQ.source)
    retained=(Evidence('physical',((REQ.id,'use'),),Status.FAIL,'User rejected use','README.md',SCOPE),)
    candidate=Plan('candidate',(requirement,),SCOPE,plan().checks,retained,questions=questions)
    assert cli(lambda variant:candidate,('candidate',),argv=ARGS)==0
    result,_=read(capsys)
    assert result['exit_reason']=='criterion_failed'
    assert [q['status'] for q in result['report']['requirements'][0]['questions']]==['PASS','FAIL','UNKNOWN']


def test_no_questions_is_unresolved_json_even_when_other_checks_pass(capsys):
    uncovered=UserRequirement('fixture.retention','Cover remains retained',
        UserSource('user instruction','User requires retained cover'))
    candidate=plan()
    from dataclasses import replace
    candidate=replace(candidate,requirements=candidate.requirements+(uncovered,))
    assert cli(lambda variant:candidate,('candidate',),argv=ARGS)==0
    result,_=read(capsys)
    assert result['exit_reason']=='unresolved_evidence'
    assert result['report']['requirements'][1]['coverage']=='uncovered'
    assert result['report']['requirements'][1]['questions']==[]


def test_unknown_physical_question_is_successful_execution(capsys):
    candidate=Plan('candidate',(REQ,),SCOPE,(), questions=(
        Question('use',REQ.id,'User accepts operation','physical'),))
    assert cli(lambda variant:candidate,('candidate',),argv=ARGS)==0
    result,stderr=read(capsys)
    assert result['exit_reason']=='unresolved_evidence' and result['error'] is None
    question=result['report']['requirements'][0]['questions'][0]
    assert question['mode']=='physical' and question['status']=='UNKNOWN'
    assert not stderr


def test_fatal_checker_error_remains_a_command_failure_with_traceback(capsys):
    def broken():
        raise RuntimeError('checker bug')
    candidate=Plan('candidate',(REQ,),SCOPE,(Check('fixture.check',TARGET,broken),),
                   questions=QUESTIONS)
    assert cli(lambda variant:candidate,('candidate',),argv=ARGS)==1
    result,stderr=read(capsys)
    assert result['exit_reason']=='execution_error' and result['report'] is None
    assert result['error']['stage']=='verification'
    assert 'Traceback' in stderr and 'RuntimeError: checker bug' in stderr


def test_malformed_report_remains_a_command_failure(capsys):
    assert cli(lambda variant:SimpleNamespace(checks=(),evaluate=lambda selected:{}),
               ('candidate',),argv=ARGS)==1
    result,stderr=read(capsys)
    assert result['exit_reason']=='execution_error' and result['report'] is None
    assert result['error']['type']=='KeyError' and 'Traceback' in stderr


def test_empty_plan_cannot_complete_vacuously(capsys):
    assert cli(lambda v: Plan(v, (), SCOPE), ('candidate',), argv=ARGS) == 0
    assert read(capsys)[0]['exit_reason'] == 'unresolved_evidence'


def test_factory_cannot_silently_substitute_a_variant(capsys):
    from dataclasses import replace
    assert cli(lambda v: replace(plan(), variant='other'), ('candidate',), argv=ARGS) == 1
    result, _ = read(capsys)
    assert result['report'] is None and 'other' in result['error']['message']


@pytest.mark.parametrize('value', [False, True, 0, 'PASS', object(), (None, False), {'status': 'failed'}])
def test_predicate_is_not_an_assertion_group(value, capsys):
    from product_verification import assertion_check
    check = assertion_check('accidental', TARGET, lambda: value, 'fixture.py', SCOPE)
    candidate = Plan('candidate', (REQ,), SCOPE, (check,), questions=QUESTIONS)
    assert cli(lambda _: candidate, ('candidate',), argv=ARGS) == 1
    result, _ = read(capsys)
    assert result['report'] is None and result['exit_reason'] == 'execution_error'
    assert 'accidental' in result['error']['message']


@pytest.mark.parametrize('value', [None, {}, [{'status': 'passed'}], (None, None), (3.4, 0.6)])
def test_legacy_measurements_remain_valid_assertion_groups(value):
    from product_verification import assertion_check
    check = assertion_check('group', TARGET, lambda: value, 'fixture.py', SCOPE)
    assert check.run()[0].status == Status.PASS
