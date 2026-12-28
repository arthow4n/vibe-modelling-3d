"""Review Orca slice status, effective settings and artifact cleanup."""
from pathlib import Path
from types import SimpleNamespace
import json
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evaluate_model import _plate_estimate, _support_roles, emit_report, review


EFFECTIVE_SETTINGS = {
    "printer_model": "Qidi Q2C",
    "printer_variant": "0.4",
    "nozzle_diameter": ["0.4"],
    "printable_area": ["0x0", "270x0", "270x270", "0x270"],
    "printable_height": "256",
    "filament_type": ["PETG"],
    "enable_support": "0",
    "support_type": "tree(auto)",
    "bridge_no_support": "0",
    "max_bridge_length": "10",
    "support_threshold_angle": "30",
    "sparse_infill_density": "7%",
    "sparse_infill_pattern": "adaptivecubic",
}


def orca_footer(grams, duration):
    return ("; EXECUTABLE_BLOCK_END\n\n"
            "; filament used [g] = 2.71\n"
            f"; total filament used [g] = {grams}\n"
            f"; estimated printing time (normal mode) = {duration}\n"
            "; estimated first layer printing time (normal mode) = 10s\n\n"
            "; CONFIG_BLOCK_START\n")


def test_plate_estimates_are_scoped_and_survive_summary(tmp_path, capsys):
    # A primary multi-plate job. Ignore machine commands, tool-specific amounts
    # and lookalike metadata in custom G-code and the configuration.
    noise = "; total filament used [g] = 9\n; estimated printing time (normal mode) = 5s\n"
    (tmp_path / "plate_1.gcode").write_text(
        "G1 X1 E.1\n" * 20000 + noise + orca_footer("83.80", "2h 17m 40s") + noise)
    (tmp_path / "plate_2.gcode").write_bytes(
        orca_footer("2.72", "1d 3h").replace("\n", "\r\n").encode())
    estimates = [_plate_estimate(tmp_path, i) for i in [1, 2]]
    emit_report({"slice": {"plate_estimates": estimates}}, SimpleNamespace(summary=True, report=None))
    assert json.loads(capsys.readouterr().out)["slice"]["plate_estimates"] == [
        {"plate": 1, "filament_g": 83.8, "normal_time": "2h 17m 40s"},
        {"plate": 2, "filament_g": 2.72, "normal_time": "1d 3h"}]


def test_incomplete_or_ambiguous_plate_totals_stay_unknown(tmp_path):
    gcode = tmp_path / "plate_1.gcode"
    unknown = {"plate": 1, "filament_g": None, "normal_time": None}
    assert _plate_estimate(tmp_path, 1) == unknown
    valid = orca_footer("7", "30s")
    for data in [valid[:-10], valid + valid, orca_footer("-7", "garbage"),
                 orca_footer("1.2, 3.4", "30s 30s"), orca_footer("inf", ""),
                 valid + "X" * (128 * 1024)]:
        gcode.write_text(data)
        assert _plate_estimate(tmp_path, 1) == unknown
    gcode.write_text(orca_footer("0.00\n; total filament used [g] = 42", "30s"))
    assert _plate_estimate(tmp_path, 1) == {**unknown, "normal_time": "30s"}
    gcode.write_text(orca_footer("0.00", "n/a"))
    assert _plate_estimate(tmp_path, 1) == {**unknown, "filament_g": 0.0}


class ReviewTests(unittest.TestCase):
    def test_reads_only_orca_support_line_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "plate_1.gcode").write_text(
                "; support material extrusion width = 0.42mm\n"
                ";TYPE:Inner wall\nG1 X1 E.1\n"
                ";TYPE:Support interface\nG1 X2 E.1\n")
            (root / "plate_2.gcode").write_text(";TYPE:Inner wall\nG1 X1 E.1\n")
            result = _support_roles(root, [{"id": 1}, {"id": 2}])
        self.assertEqual(result, [{"plate": 1, "roles": ["Support interface"]}])

    def test_zero_exit_without_completed_plate_is_failure_and_temp_is_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = self._inputs(root)
            run_dirs = []

            def fake(command, **kwargs):
                if command[-1] == "--help":
                    return SimpleNamespace(returncode=0, stdout="OrcaSlicer 2.x", stderr="")
                output = Path(command[command.index("--outputdir") + 1])
                run_dirs.append(output)
                (output / "result.json").write_text(json.dumps({"return_code": 0, "sliced_plates": []}))
                return SimpleNamespace(returncode=0)

            with patch("evaluate_model.slicer_prefix", return_value=["fake"]), \
                    patch("evaluate_model.run_command", side_effect=fake), \
                    self.assertRaisesRegex(RuntimeError, "completed plate"):
                self._review(files)
            self.assertFalse(run_dirs[0].exists())

    def test_default_run_is_removed_and_report_contains_orca_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = self._inputs(Path(tmp))
            run_dirs = []
            probe_commands = []

            def fake(command, **kwargs):
                if command[-1] == "--help":
                    return SimpleNamespace(returncode=0, stdout="OrcaSlicer 2.4.2", stderr="")
                self.assertIsNone(kwargs.get('timeout'))
                output = Path(command[command.index("--outputdir") + 1])
                run_dirs.append(output)
                is_probe = "--enable-support=1" in command
                if is_probe:
                    probe_commands.append(command)
                (output / "plate_1.gcode").write_text(
                    ";TYPE:Support\nG1 X1 E.1\n" + orca_footer("11.25", "2h 1s") if is_probe else
                    ";TYPE:Inner wall\nG1 X1 E.1\n" + orca_footer("10.12", "52m 2s"))
                (output / "result.json").write_text(json.dumps({
                    "error_string": "Success.", "return_code": 0,
                    "sliced_plates": [{"id": 1, "warning_message": "Long bridging extrusions"}],
                }))
                (output / "effective-settings.json").write_text(json.dumps({
                    **EFFECTIVE_SETTINGS, "enable_support": "1" if is_probe else "0",
                }))
                kwargs["stdout"].write("Detected print stability issue\n")
                return SimpleNamespace(returncode=0)

            with patch("evaluate_model.slicer_prefix", return_value=["fake"]), \
                    patch("evaluate_model.run_command", side_effect=fake):
                result = self._review(files)
            self.assertTrue(result["review_required"])
            self.assertEqual(result["effective_settings"]["filament_type"], ["PETG"])
            self.assertEqual(result["sliced_plates"], [1])
            self.assertEqual(result["plate_estimates"],
                             [{"plate": 1, "filament_g": 10.12, "normal_time": "52m 2s"}])
            self.assertTrue(result["support_probe"]["generated"])
            self.assertEqual(result["support_probe"]["supported_plates"],
                             [{"plate": 1, "roles": ["Support"]}])
            self.assertIn("--bridge-no-support=0", probe_commands[0])
            self.assertIn("--support-type=tree(auto)", probe_commands[0])
            self.assertFalse(run_dirs[0].exists())

    def test_keep_run_preserves_artifacts_and_records_location(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = self._inputs(Path(tmp))

            def fake(command, **kwargs):
                if command[-1] == "--help":
                    return SimpleNamespace(returncode=0, stdout="OrcaSlicer 2.4.2", stderr="")
                output = Path(command[command.index("--outputdir") + 1])
                self.assertEqual(command[command.index("--curr-bed-type")+1], "High Temp Plate")
                (output / "plate_1.gcode").write_text(
                    "; EXECUTABLE_BLOCK_START\nPRINT_START BED=80 HOTEND=245 EXTRUDER=0\n"
                    ";LAYER_CHANGE\n;TYPE:Inner wall\nG1 X1 E.1\n")
                (output / "result.json").write_text(json.dumps({
                    "return_code": 0, "sliced_plates": [{"id": 1, "warning_message": ""}],
                }))
                (output / "effective-settings.json").write_text(json.dumps({
                    **EFFECTIVE_SETTINGS, "curr_bed_type": "High Temp Plate",
                    "nozzle_temperature_initial_layer": ["245"], "hot_plate_temp_initial_layer": ["80"],
                    "enable_support": "1" if "--enable-support=1" in command else "0",
                }))
                return SimpleNamespace(returncode=0)

            with patch("evaluate_model.slicer_prefix", return_value=["fake"]), \
                    patch("evaluate_model.run_command", side_effect=fake):
                result = self._review(files, keep_run=True, bed="High Temp Plate")
            kept = Path(result["kept_run_directory"])
            try:
                self.assertTrue((kept / "plate_1.gcode").is_file())
                self.assertTrue((kept / "support_probe" / "plate_1.gcode").is_file())
                self.assertTrue((kept / "summary.json").is_file())
                self.assertEqual(json.loads((kept / "summary.json").read_text())["kept_run_directory"], str(kept))
                from execution.identity import digest
                self.assertEqual(result["primary_gcode_sha256"], {"plate_1.gcode": digest(kept / "plate_1.gcode")})
                self.assertFalse(result["support_probe"]["generated"])
                self.assertFalse(result["review_required"])
                self.assertTrue(result["temperatures"]["q2c_starts"][0]["verified"])
            finally:
                shutil.rmtree(kept)

    def test_reuses_primary_auto_support_slice(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = self._inputs(Path(tmp))
            slice_commands = []

            def fake(command, **kwargs):
                if command[-1] == "--help":
                    return SimpleNamespace(returncode=0, stdout="OrcaSlicer 2.4.2", stderr="")
                slice_commands.append(command)
                output = Path(command[command.index("--outputdir") + 1])
                (output / "plate_1.gcode").write_text(";TYPE:Support\nG1 X1 E.1\n")
                (output / "result.json").write_text(json.dumps({
                    "return_code": 0, "sliced_plates": [{"id": 1, "warning_message": ""}],
                }))
                (output / "effective-settings.json").write_text(json.dumps({
                    **EFFECTIVE_SETTINGS, "enable_support": "1",
                }))
                return SimpleNamespace(returncode=0)

            with patch("evaluate_model.slicer_prefix", return_value=["fake"]), \
                    patch("evaluate_model.run_command", side_effect=fake):
                result = self._review(files)
            self.assertEqual(len(slice_commands), 1)
            self.assertTrue(result["support_probe"]["generated"])

    def test_probe_failure_preserves_primary_slice_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = self._inputs(Path(tmp))

            def fake(command, **kwargs):
                if command[-1] == "--help":
                    return SimpleNamespace(returncode=0, stdout="OrcaSlicer 2.4.2", stderr="")
                if "--enable-support=1" in command:
                    return SimpleNamespace(returncode=1)
                output = Path(command[command.index("--outputdir") + 1])
                (output / "result.json").write_text(json.dumps({
                    "return_code": 0, "sliced_plates": [{"id": 1, "warning_message": ""}],
                }))
                (output / "effective-settings.json").write_text(json.dumps(EFFECTIVE_SETTINGS))
                return SimpleNamespace(returncode=0)

            with patch("evaluate_model.slicer_prefix", return_value=["fake"]), \
                    patch("evaluate_model.run_command", side_effect=fake):
                result = self._review(files)
            self.assertFalse(result["support_probe"]["ok"])
            self.assertTrue(result["review_required"])
            self.assertEqual(result["sliced_plates"], [1])

    @staticmethod
    def _inputs(path):
        files = {name: path / f"{name}.json" for name in ("printer", "process", "filament")}
        for item in files.values():
            item.write_text("{}")
        model = path / "model.stl"
        model.write_text("test input")
        files["model"] = model
        return files

    def _review(self, files, **kwargs):
        return review(files["model"], files["printer"], files["process"], files["filament"], placement='center', **kwargs)


if __name__ == "__main__":
    unittest.main()


def test_finds_local_install_without_login_shell(tmp_path, monkeypatch):
    from evaluate_model import slicer_prefix
    local = tmp_path / '.local/bin/orca-slicer'
    local.parent.mkdir(parents=True)
    local.touch(mode=0o700)
    monkeypatch.delenv('ORCASLICER_COMMAND', raising=False)
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('PATH', str(tmp_path))
    assert slicer_prefix() == [str(local)]
    host = tmp_path / 'orca-slicer'
    host.touch(mode=0o700)
    assert slicer_prefix() == [str(host)]
    monkeypatch.setenv('ORCASLICER_COMMAND', f'{local} --explicit')
    assert slicer_prefix() == [str(local), '--explicit']


def test_only_flatpak_needs_home_for_the_snapshot(tmp_path, monkeypatch):
    import evaluate_model
    files = ReviewTests._inputs(tmp_path)
    home = tmp_path / 'home'
    monkeypatch.setenv('HOME', str(home))
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path / 'records'))
    parents = []
    def inspect(model, profiles, run_dir, placement, threads, prefix, bed):
        parents.append(model.parent.parent)
        assert model.parent == run_dir and model.read_text() == 'test input'
        return {}
    monkeypatch.setattr(evaluate_model, '_review_in_directory', inspect)
    for prefix in (['/bin/orca-slicer'], ['/usr/bin/flatpak', 'run', 'com.orcaslicer.OrcaSlicer']):
        monkeypatch.setattr(evaluate_model, 'slicer_prefix', lambda: prefix)
        if 'flatpak' in prefix[0]:
            home.mkdir()
        ReviewTests()._review(files, reuse=False)
    assert parents == [Path(tempfile.gettempdir()), home]


def test_version_discovery_is_content_bound(tmp_path,monkeypatch):
    from execution import tools
    monkeypatch.setenv('ENGINEERING_DATA',str(tmp_path))
    identity=['tool-one'];calls=[]
    monkeypatch.setattr(tools,'tool_identity',lambda prefix:identity[0])
    def discover():calls.append(True);return '2.4.2'
    assert tools.version(['slicer'],tmp_path,discover)=='2.4.2'
    assert tools.version(['slicer'],tmp_path,discover)=='2.4.2' and len(calls)==1
    identity[0]='tool-two'
    assert tools.version(['slicer'],tmp_path,discover)=='2.4.2' and len(calls)==2


def test_independent_probe_overlaps_primary_and_failure_preserves_primary(tmp_path,monkeypatch):
    # Fake commands synchronise on two events. Exercise partitioning under an
    # inherited two-thread budget even on single-core CI workers.
    monkeypatch.setenv('ENGINEERING_LEASE_THREADS', '2')
    import threading,time
    import evaluate_model
    files=ReviewTests._inputs(tmp_path)
    files['process'].write_text(json.dumps(EFFECTIVE_SETTINGS))
    primary=threading.Event();probe=threading.Event()
    def fake(command,**kwargs):
        if command[-1]=='--help':return SimpleNamespace(returncode=0,stdout='OrcaSlicer 2.4.2',stderr='')
        assert kwargs.get('timeout') is None
        is_probe='--enable-support=1' in command
        (probe if is_probe else primary).set()
        assert (primary if is_probe else probe).wait(2),'Slices did not overlap'
        if is_probe:return SimpleNamespace(returncode=1)
        folder=Path(command[command.index('--outputdir')+1])
        (folder/'result.json').write_text(json.dumps(dict(return_code=0,sliced_plates=[{'id':1}])))
        (folder/'effective-settings.json').write_text(json.dumps(EFFECTIVE_SETTINGS))
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr(evaluate_model,'slicer_prefix',lambda:['fake'])
    monkeypatch.setattr(evaluate_model,'run_command',fake)
    result=review(files['model'],files['printer'],files['process'],files['filament'],placement='center',threads=2)
    assert result['sliced_plates']==[1] and not result['support_probe']['ok'] and result['review_required']


def test_temperatures_check_the_selected_table_and_each_primary_plate(tmp_path, capsys):
    from evaluate_model import _temperatures, _settings_summary

    # Both presets are present in Q2C PETG, even when the CLI chose Cool Plate.
    settings = dict(EFFECTIVE_SETTINGS, curr_bed_type="Cool Plate",
                    cool_plate_temp_initial_layer=["60"], cool_plate_temp=["60"],
                    hot_plate_temp_initial_layer=["80"], hot_plate_temp=["80"],
                    nozzle_temperature_initial_layer=["245"], nozzle_temperature=["250"])
    assert _settings_summary(settings)["cool_plate_temp"] == ["60"]
    command = "PRINT_START BED=60 HOTEND=245 EXTRUDER=0\n"
    for index, macro in enumerate((command, command.replace("60", "80"), command*2, ""), 1):
        (tmp_path / f"plate_{index}.gcode").write_text(
            command + "; EXECUTABLE_BLOCK_START\n;" + command + macro + ";LAYER_CHANGE\n" + command)
    data, notices = _temperatures(settings, tmp_path, [1, 2, 3, 4, 5], "High Temp Plate")
    assert data["bed_type"] == "Cool Plate" and data["bed_initial_c"] == ["60"]
    assert data["nozzle_c"] == ["250"] and data["nozzle_initial_c"] == ["245"]
    assert [s["verified"] for s in data["q2c_starts"]] == [True, False, False, False, False]
    assert len(notices) == 5 and "Requested" in notices[0]
    emit_report({"slice": {"temperatures": data}}, SimpleNamespace(summary=True, report=None))
    assert json.loads(capsys.readouterr().out)["slice"]["temperatures"] == data


def test_unknown_bed_is_never_the_hot_plate(tmp_path):
    from evaluate_model import _temperatures

    settings = dict(printer_model="Other", curr_bed_type="Other", hot_plate_temp=["80"])
    data, notices = _temperatures(settings, tmp_path, [1], None)
    assert data["bed_c"] is None and data["bed_type"] == "Other"
    assert "q2c_starts" not in data and not notices
