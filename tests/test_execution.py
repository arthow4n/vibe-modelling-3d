"""Execution contracts: scripts, streams, fresh imports, faults and resource ownership."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import pytest

ROOT=Path(__file__).resolve().parents[1]
CLI=ROOT/'execute.py'


def call(source,*options,input=None):
    return subprocess.run([sys.executable,str(CLI),*options,str(source),'arg'],
        capture_output=True,text=True,input=input,timeout=30)


@pytest.mark.parametrize('strategy',['isolated','preinitialized'])
def test_script_semantics_and_fresh_modules(tmp_path,strategy):
    sibling=tmp_path/'sibling.py';sibling.write_text('VALUE=42\n')
    source=tmp_path/'work.py';source.write_text(
        'import sys,os,sibling\nassert __name__=="__main__"\n'
        'print(sibling.VALUE,sys.argv[1],os.getcwd(),input())\nprint("stderr",file=sys.stderr)\n')
    first=call(source,'--strategy',strategy,'--cwd',str(tmp_path),input='hello\n')
    assert first.returncode==0,first.stderr
    assert first.stdout==f'42 arg {tmp_path} hello\n' and first.stderr=='stderr\n'
    sibling.write_text('VALUE=43\n')  # same size, potentially same second
    second=call(source,'--strategy',strategy,'--cwd',str(tmp_path),input='again\n')
    assert second.returncode==0 and second.stdout.startswith('43 arg ')


@pytest.mark.parametrize('strategy',['isolated','preinitialized'])
def test_state_is_not_shared(tmp_path,strategy):
    source=tmp_path/'work.py';source.write_text('import builtins\nassert not hasattr(builtins,"polluted")\nbuiltins.polluted=True\n')
    assert call(source,'--strategy',strategy).returncode==0
    assert call(source,'--strategy',strategy).returncode==0


@pytest.mark.parametrize('strategy',['isolated','preinitialized'])
def test_timeout_crash_and_recovery(tmp_path,strategy):
    source=tmp_path/'work.py';source.write_text('import time\ntime.sleep(30)\n')
    assert call(source,'--strategy',strategy,'--timeout','.3').returncode==124
    source.write_text('import os\nos._exit(7)\n')
    assert call(source,'--strategy',strategy).returncode==7
    source.write_text('print("recovered")\n')
    answer=call(source,'--strategy',strategy)
    assert answer.returncode==0 and answer.stdout=='recovered\n'


def test_fallback_and_profile(tmp_path):
    source=tmp_path/'work.py';source.write_text('print(sum(range(1000)))\n')
    assert call(source,'--isolated','--profile','cpu').stdout=='499500\n'
    assert list((ROOT/'.execution/profiles').glob('*.pstats'))


def test_native_cleanup_leaves_concurrent_work_in_the_same_run_alive(monkeypatch):
    """Orca's primary slice and support probe share a trace and finish independently."""
    from uuid import uuid4
    from execution.lifecycle import run

    monkeypatch.setenv('ENGINEERING_RUN_ID', uuid4().hex)
    # Keep one child alive until the other command has returned. Reaping
    # someone else's child can even turn a nonzero exit into apparent success.
    code = 'import sys; sys.stdin.read(); sys.exit(23)'
    with subprocess.Popen([sys.executable, '-c', code], stdin=subprocess.PIPE,
                          start_new_session=True) as other:
        assert run([sys.executable, '-c', 'pass'])[0] == 0
        other.stdin.close()
        assert other.wait() == 23


@pytest.mark.skipif(sys.platform != 'linux', reason='Linux child subreaper')
def test_native_cleanup_still_owns_its_detached_descendants(tmp_path):
    import psutil
    from execution.lifecycle import run

    # A new session escapes the process group. Hold its input open until
    # after the check so a missing cleanup cannot pass by ordinary EOF.
    code = ('import subprocess, sys\n'
            'p = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"], '
            'start_new_session=True)\n'
            'print(p.pid)\n')
    reader, writer = os.pipe()
    with os.fdopen(reader) as source, os.fdopen(writer, 'w'), (tmp_path/'pid').open('w+') as pid:
        assert run([sys.executable, '-c', code], stdin=source, stdout=pid)[0] == 0
        pid.seek(0)
        try:
            assert psutil.Process(int(pid.read())).status() == psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            pass


def test_timeout_retains_sampled_resources_and_stops_process_tree():
    import psutil
    from execution.lifecycle import wait,terminate
    # The CLI exercises deadline propagation above. Start this clock only
    # once the detached descendant actually exists, even on a busy worker.
    spawn = ("import subprocess,sys,time\n"
             "p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'],"
             " start_new_session=True, stdout=subprocess.DEVNULL)\n"
             "print(p.pid, flush=True)\ntime.sleep(30)\n")
    process=subprocess.Popen([sys.executable,'-c',spawn],start_new_session=True,stdout=subprocess.PIPE)
    try:
        child=psutil.Process(int(process.stdout.readline()))
        with pytest.raises(subprocess.TimeoutExpired) as caught:
            wait(process,timeout=.15)
        resources=caught.value.execution_resources
        assert resources['elapsed_seconds']>=.15
        assert resources['peak_tree_rss_bytes']>0
        assert resources['sampled_tree_cpu_seconds']>=0
        assert resources['measurement']=='sampled process tree'
        assert process.poll() is not None
        try:assert child.status()==psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:pass
    finally:
        if process.poll() is None:terminate(process)
        process.stdout.close()


@pytest.mark.parametrize('scan_seconds, expected', [(0.0001, 3), (0.008, 1)])
def test_slow_resource_scans_do_not_delay_cancellation(monkeypatch, scan_seconds, expected):
    from types import SimpleNamespace
    import psutil
    from execution import lifecycle

    elapsed = 0.
    polls, scans, stopped = [], [], []

    def advance(seconds):
        nonlocal elapsed
        elapsed += seconds

    def children(recursive):
        scans.append(elapsed)
        advance(scan_seconds)
        return []

    def cancelled():
        polls.append(elapsed)
        return len(polls) >= 3

    root = SimpleNamespace(children=children, memory_info=lambda: SimpleNamespace(rss=1),
                           cpu_times=lambda: SimpleNamespace(user=0., system=0.))
    clock = SimpleNamespace(monotonic=lambda: elapsed, thread_time=lambda: elapsed, sleep=advance)
    monkeypatch.setattr(lifecycle, 'time', clock)
    monkeypatch.setattr(psutil, 'Process', lambda pid: root)
    monkeypatch.setattr(lifecycle, 'terminate', lambda proc, seen: stopped.append(proc))
    worker = SimpleNamespace(pid=123, poll=lambda: None)
    with pytest.raises(InterruptedError):
        lifecycle.wait(worker, cancelled=cancelled)
    assert len(scans) == expected
    assert len(polls) == 3 and stopped == [worker]
    assert polls[-1] < .05


def test_admission_and_release():
    from execution.resources import Admission
    from concurrent.futures import ThreadPoolExecutor
    gate=Admission(cpus=2,jobs=2)
    def task():
        with gate.acquire(1):
            time.sleep(.05)
            return gate.active
    with ThreadPoolExecutor(2) as pool:
        results=list(pool.map(lambda _:task(),range(2)))
    assert max(results)==2 and gate.active==0
    with pytest.raises(ValueError):
        with gate.acquire(3):pass


def test_percent_budgets_and_disjoint_affinity(monkeypatch):
    from execution.resources import cores,Admission,current_affinity
    from concurrent.futures import ThreadPoolExecutor
    import threading
    assert cores('50%',16)==8 and cores('50%',3)==1 and cores('3',8)==3
    # Test the allocator on four nonconsecutive IDs, even on a single-core host.
    ids = {1, 3, 5, 7}
    monkeypatch.setattr(os, 'sched_getaffinity', lambda pid: ids, raising=False)
    barrier=threading.Barrier(2);gate=Admission(cpus=4,jobs=2)
    def work():
        with gate.acquire(2):
            assigned=set(current_affinity().split(','));barrier.wait(2);return assigned
    with ThreadPoolExecutor(2) as pool:
        first=pool.submit(work);second=pool.submit(work)
        a, b = first.result(), second.result()
        assert len(a) == len(b) == 2 and a | b == set(map(str, ids))


def test_batch_dependencies_and_failed_dependency(tmp_path):
    from execution.batch import ScriptTask,run
    source=tmp_path/'work.py';source.write_text('import sys\nraise SystemExit(int(sys.argv[1]))\n')
    results=run([ScriptTask('good',source,('0',),threads=1),ScriptTask('bad',source,('3',),threads=1),
                 ScriptTask('after',source,('0',),depends_on=('good',),threads=1),
                 ScriptTask('skip',source,('0',),depends_on=('bad',),threads=1)])
    assert results['good']['exit_code']==results['after']['exit_code']==0
    assert results['bad']['exit_code']==3 and results['skip']['status']=='dependency_failed'


@pytest.mark.parametrize('strategy',['isolated','preinitialized'])
@pytest.mark.parametrize('native_child',[False,True])
def test_dead_coordinator_restarts_without_replaying_script(tmp_path,monkeypatch,strategy,native_child):
    from execution import client,protocol
    import signal,psutil,uuid
    monkeypatch.setenv('ENGINEERING_INSTANCE',uuid.uuid4().hex)
    monkeypatch.setenv('ENGINEERING_DATA',str(tmp_path/'records'))
    source=tmp_path/'long.py';started=tmp_path/'started'
    native=f'import os,ctypes\nopen({str(started)!r},"w").write(str(os.getpid()))\nctypes.PyDLL("libc.so.6").sleep(60)\n'
    source.write_text(f'import sys\nfrom execution.lifecycle import run\nrun([sys.executable,"-c",{native!r}])\n' if native_child else native)
    command=[sys.executable,str(CLI),'--strategy',strategy,str(source)]
    proc=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    deadline=time.monotonic()+15
    while not started.exists() and time.monotonic()<deadline:time.sleep(.02)
    assert started.exists()
    connection=client.connect();protocol.send(connection,{'kind':'status'});status=protocol.receive(connection);connection.close()
    os.kill(status['pid'],signal.SIGKILL)
    out,err=proc.communicate(timeout=10)
    assert proc.returncode==1 and 'not replayed' in err
    child_pid=int(started.read_text());deadline=time.monotonic()+5
    def alive():
        try:return psutil.Process(child_pid).status()!=psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:return False
    while alive() and time.monotonic()<deadline:time.sleep(.05)
    assert not alive()
    source.write_text('print("new service")\n')
    restarted=call(source)
    assert restarted.returncode==0 and restarted.stdout=='new service\n'
    journal=list((tmp_path/'records/jobs').glob('*.json'))
    assert any(json.loads(p.read_text())['status']=='running' for p in journal)
    connection=client.connect();protocol.send(connection,{'kind':'stop'});protocol.receive(connection);connection.close()


def test_process_birth_identity_ignores_wall_clock(monkeypatch):
    from execution.lifecycle import process_identity
    import psutil
    identity=process_identity()
    monkeypatch.setattr(psutil.Process,'create_time',lambda _:0.)
    assert process_identity()==identity and identity.startswith('ticks:')


def test_replacement_reaps_detached_arbitrary_script_children(tmp_path,monkeypatch):
    from execution import client,protocol
    import signal,psutil,uuid
    monkeypatch.setenv('ENGINEERING_INSTANCE',uuid.uuid4().hex)
    monkeypatch.setenv('ENGINEERING_DATA',str(tmp_path/'records'))
    source=tmp_path/'spawn.py';pidfile=tmp_path/'child'
    source.write_text(f'import subprocess,sys,ctypes\np=subprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"],start_new_session=True)\nopen({str(pidfile)!r},"w").write(str(p.pid))\nctypes.PyDLL("libc.so.6").sleep(60)\n')
    proc=subprocess.Popen([sys.executable,str(CLI),str(source)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    deadline=time.monotonic()+10
    while not pidfile.exists() and time.monotonic()<deadline:time.sleep(.02)
    assert pidfile.exists()
    c=client.connect();protocol.send(c,{'kind':'status'});status=protocol.receive(c);c.close()
    os.kill(status['pid'],signal.SIGKILL);proc.wait(timeout=10)
    pid=int(pidfile.read_text())
    source.write_text('print("replacement")\n')
    assert call(source).stdout=='replacement\n'
    try:assert psutil.Process(pid).status()==psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:pass
    c=client.connect();protocol.send(c,{'kind':'stop'});protocol.receive(c);c.close()


def test_invalid_cpu_resource_request(tmp_path):
    source=tmp_path/'work.py'
    source.write_text('print(42)\n')
    assert call(source,'--threads','0').returncode==2


@pytest.mark.parametrize('strategy',['isolated','preinitialized'])
def test_immediate_exit_does_not_abandon_detached_child(tmp_path,strategy):
    import psutil
    source=tmp_path/'spawn.py';pidfile=tmp_path/'child'
    source.write_text(f'import subprocess,sys\np=subprocess.Popen([sys.executable,"-c","import time;time.sleep(30)"],start_new_session=True)\nopen({str(pidfile)!r},"w").write(str(p.pid))\n')
    assert call(source,'--strategy',strategy).returncode==0
    pid=int(pidfile.read_text())
    try:assert psutil.Process(pid).status()==psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:pass


def test_unavailable_trace_storage_preserves_execution(tmp_path,monkeypatch):
    target=tmp_path/'not_directory';target.write_text('occupied')
    monkeypatch.setenv('ENGINEERING_DATA',str(target))
    source=tmp_path/'ok.py';source.write_text('print("calculated")\n')
    assert call(source).stdout=='calculated\n'


def test_incompatible_preload_selects_clean_spawn(monkeypatch):
    from execution import coordinator,qualification
    monkeypatch.setenv('ENGINEERING_OWNER_PID',str(os.getpid()))
    monkeypatch.setenv('ENGINEERING_OWNER_ID','')
    service=coordinator.Coordinator()
    service.preload_ready.set()  # Native qualification is mocked; no server loop.
    monkeypatch.setattr(qualification,'qualify',lambda *args:False)
    service.initialize({},lambda:False,None)
    assert service.qualified and service.ctx.get_start_method()=='spawn'


def test_coordinator_exited_before_dispatch(tmp_path,monkeypatch):
    """A denied bind must not cost a full startup allowance on every job."""
    from execution import client
    from types import SimpleNamespace

    path=tmp_path/'coordinator.sock'
    monkeypatch.setattr(client.protocol,'socket_path',lambda:path)
    monkeypatch.setattr(client,'ROOT',tmp_path)
    monkeypatch.setattr(client.subprocess,'Popen',lambda *a,**kw:SimpleNamespace(poll=lambda:1))
    monkeypatch.setattr(client.time,'sleep',lambda _:pytest.fail('waiting for a dead worker'))
    with pytest.raises(client.CoordinatorUnavailable,match='exited during startup'):
        client.connect()


@pytest.mark.parametrize('replacement',[False,True])
def test_coordinator_allows_slow_startup_and_replacement(tmp_path,monkeypatch,replacement):
    from execution import client
    from types import SimpleNamespace
    path=tmp_path/'coordinator.sock'
    if replacement:path.write_text('old coordinator')
    state={'time':0.,'spawned':False,'ready_at':None,'remove_at':None}
    class Connection:
        command=None
        timeout=None
        def settimeout(self,value):self.timeout=value
        def connect(self,address):
            # An eight-second handshake must fit the new allowance.
            if self.timeout<8:raise TimeoutError('slow handshake')
            if path.exists():return
            if not state['spawned'] or state['time']<state['ready_at']:
                raise ConnectionRefusedError
        def close(self):pass
    def receive(connection):
        if connection.command=='stop':
            assert state['time']>=4, 'automatic replacement interrupted a running or queued request'
            state['remove_at']=state['time']+15
            return {'stopping':True}
        return {'runtime':'old' if path.exists() else 'current',
                'active':int(state['time']<2), 'busy':state['time']<4}
    def sleep(_):
        state['time']+=1
        if state['remove_at'] is not None and state['time']>=state['remove_at']:
            path.unlink(missing_ok=True)
    def start(*args,**kwargs):
        assert not path.exists(),'replacement abandoned the old service too early'
        state.update(spawned=True,ready_at=state['time']+20)
        return SimpleNamespace(poll=lambda:None)
    monkeypatch.setattr(client.protocol,'socket_path',lambda:path)
    monkeypatch.setattr(client.protocol,'send',lambda connection,message,*args:setattr(connection,'command',message['kind']))
    monkeypatch.setattr(client.protocol,'receive',receive)
    monkeypatch.setattr(client,'runtime_identity',lambda:'current')
    monkeypatch.setattr(client,'ROOT',tmp_path)
    monkeypatch.setattr(client.socket,'socket',lambda *args:Connection())
    monkeypatch.setattr(client.subprocess,'Popen',start)
    monkeypatch.setattr(client.time,'monotonic',lambda:state['time'])
    monkeypatch.setattr(client.time,'sleep',sleep)
    connection=client.connect()
    assert connection.timeout==60
    assert state['time']>=(39 if replacement else 20)


def test_native_qualification_accepts_slow_success_without_deadline(monkeypatch):
    from execution import qualification
    from types import SimpleNamespace
    clock=[0.]
    class Connection:
        polls=0
        def poll(self,_):
            self.polls+=1
            if self.polls==1:clock[0]+=25;return False
            return True
        def recv(self):return True
        def close(self):pass
    class Process:
        pid=123
        exitcode=0
        def start(self):pass
        def is_alive(self):return True
        def join(self,_):pass
    context=SimpleNamespace(Pipe=lambda:(Connection(),Connection()),Process=lambda **kwargs:Process())
    monkeypatch.setattr(qualification.time,'monotonic',lambda:clock[0])
    monkeypatch.setattr(qualification,'terminate',lambda process:None)
    assert qualification.qualify(context)


def test_native_and_watchdog_threads_use_allocated_cpu_set(tmp_path):
    from execution.resources import cpu_capacity
    source=tmp_path/'affinity.py'
    source.write_text('import os,psutil,numpy as np\na=np.ones((256,256));a@a\nexpected={int(v) for v in os.environ["ENGINEERING_AFFINITY"].split(",")}\nassert all(os.sched_getaffinity(t.id)==expected for t in psutil.Process().threads())\n')
    result = call(source, '--strategy', 'preinitialized', '--threads', str(min(2, cpu_capacity())))
    assert result.returncode == 0, result.stderr


def test_external_editable_imports_are_fresh_and_trace_disable_is_per_request(tmp_path,monkeypatch):
    from execution import client,protocol
    import uuid
    monkeypatch.setenv('ENGINEERING_INSTANCE',uuid.uuid4().hex)
    monkeypatch.setenv('ENGINEERING_DATA',str(tmp_path/'records'))
    external=tmp_path/'external';external.mkdir()
    module=external/'outside.py';module.write_text('VALUE=31\n')
    folder=tmp_path/'scripts';folder.mkdir()
    source=folder/'work.py';source.write_text(f'import sys\nsys.path.insert(0,{str(external)!r})\nimport outside\nprint(outside.VALUE)\n')
    assert call(source).stdout=='31\n'
    module.write_text('VALUE=32\n')
    monkeypatch.setenv('ENGINEERING_TRACE','0')
    assert call(source).stdout=='32\n'
    records=sorted((tmp_path/'records/runs').glob('*.json'),key=lambda p:p.stat().st_mtime)
    last=json.loads(records[-1].read_text())
    assert not list((tmp_path/'records/traces').glob(last['run_id']+'*'))
    c=client.connect();protocol.send(c,{'kind':'stop'});protocol.receive(c);c.close()


@pytest.mark.parametrize('expired',[True,False])
def test_admission_does_not_dispatch_expired_or_cancelled_ready_request(expired):
    from execution.resources import Admission
    gate=Admission(cpus=1,jobs=1);observed={}
    with pytest.raises(TimeoutError if expired else InterruptedError):
        with gate.acquire(1,cancelled=lambda:not expired,deadline=time.monotonic()-1 if expired else None,observation=observed):
            pytest.fail('Request must not dispatch')
    assert observed['status']=='not_acquired' and not gate.active
    with gate.acquire(1):pass


def test_execution_comparison_identity_covers_options_without_ephemeral_ids():
    from execution.identity import execution_inputs_identity
    request=dict(kind='cad',source_sha256='source',runtime='runtime',strategy='persistent',threads=2,
        environment={'ENGINEERING_RUN_ID':'a','OMP_NUM_THREADS':'2'},cad=dict(run_id='a',views=['front'],exports=[],fresh=False))
    original=execution_inputs_identity(request)
    changed={**request,'cad':{**request['cad'],'run_id':'b'},
             'environment':{**request['environment'],'ENGINEERING_RUN_ID':'b','ENGINEERING_EXEC_TREE':'one two'}}
    assert original==execution_inputs_identity(changed)
    assert original!=execution_inputs_identity({**request,'threads':1})
    assert original!=execution_inputs_identity({**request,'cad':{**request['cad'],'views':['top']}})


def test_coordinator_does_not_expire_while_handlers_are_queued():
    from execution.coordinator import Coordinator
    service=Coordinator();service.last_request=0
    class Handler:
        def is_alive(self):return True
    service.jobs={Handler()}
    assert not service.idle_expired(now=1000)
    service.jobs.clear()
    assert service.idle_expired(now=1000)
    service.last_request=950
    assert not service.idle_expired(now=1000)


def test_status_counts_accepted_work_but_excludes_the_current_probe(monkeypatch):
    from execution import coordinator
    from threading import current_thread
    from types import SimpleNamespace
    service=coordinator.Coordinator()
    reports=[]
    monkeypatch.setattr(coordinator.protocol,'receive',lambda *a,**k:({'kind':'status'},[]))
    monkeypatch.setattr(coordinator.protocol,'send',lambda conn,reply:reports.append(reply))
    connection=SimpleNamespace(close=lambda:None)
    service.jobs.add(current_thread())
    service.handle(connection)
    with service.admission.acquire(1):
        service.handle(connection)
    class Waiting:
        def is_alive(self):return True
    service.jobs.add(Waiting())
    service.handle(connection)
    assert [(r['active'],r['busy']) for r in reports]==[(0,False),(1,True),(0,True)]


def test_completed_lease_starts_idle_timeout_at_completion(monkeypatch):
    from execution import coordinator
    from contextlib import contextmanager
    service=coordinator.Coordinator();service.last_request=0;service.stopping.set()
    class Connection:
        def close(self):pass
    @contextmanager
    def acquired(*args,**kwargs):yield 0.
    monkeypatch.setattr(service.admission,'acquire',acquired)
    monkeypatch.setattr(coordinator.protocol,'receive',lambda *a,**k:({'kind':'lease','threads':1},[]))
    monkeypatch.setattr(coordinator.protocol,'send',lambda *a,**k:None)
    monkeypatch.setattr(coordinator.time,'monotonic',lambda:1000.)
    service.handle(Connection())
    assert service.last_request==1000.
    assert not service.idle_expired(now=1119.)
    assert service.idle_expired(now=1121.)


@pytest.mark.skipif(not hasattr(os, 'waitid') or not hasattr(os, 'WNOWAIT'),
                    reason='This platform uses the regular child scan')
def test_owner_thread_can_see_a_child_without_consuming_its_status():
    from concurrent.futures import ThreadPoolExecutor
    from execution.lifecycle import _own_children

    with ThreadPoolExecutor(max_workers=1) as pool:
        def watched():
            return {p.pid for p in pool.submit(_own_children, recursive=True).result()}

        script = 'import sys; sys.stdin.read(); sys.exit(34)'
        with subprocess.Popen([sys.executable, '-c', script], stdin=subprocess.PIPE) as child:
            try:
                assert child.pid in watched()
            finally:
                child.stdin.close()
            os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOWAIT)
            assert child.pid in watched()
            assert child.wait() == 34
        assert child.pid not in watched()
