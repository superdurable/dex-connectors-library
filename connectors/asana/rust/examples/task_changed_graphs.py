# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Generate the Rust Flow graph and the released Asana setup graph for Dex Web."""

import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def generate_graphs(output: Path) -> None:
    rust = Path(__file__).resolve().parents[1]
    descriptor = json.loads((rust / "dex-connector.json").read_text())
    module_path, version = descriptor["releaseTag"].rsplit("/", 1)
    if module_path != "connectors/asana/go":
        raise ValueError("expected an Asana Go UI release")
    module = f"github.com/superdurable/dex-connectors-library/{module_path}"
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    flags = ["--schema-version", "2.0", "--lint", "app", "--open=false", "--json", "--out"]
    go_environment = {**os.environ, "GOWORK": "off"}
    with TemporaryDirectory() as directory:
        work = Path(directory)
        subprocess.run(["go", "mod", "init", "example.com/asana-task-binding"], cwd=work, env=go_environment, check=True)
        subprocess.run(["go", "mod", "edit", "-require", f"{module}@{version}"], cwd=work, env=go_environment, check=True)
        metadata = subprocess.check_output(["go", "mod", "download", "-json", f"{module}@{version}"], cwd=work, env=go_environment)
        source = Path(json.loads(metadata)["Dir"]) / "examples/task-changed/flow/workflow.go"
        (work / "workflow.go").write_bytes(source.read_bytes())
        subprocess.run(["go", "mod", "tidy"], cwd=work, env=go_environment, check=True)
        subprocess.run(["dexcli", "visualize", "workflow.go", *flags, str(work / "asana-setup")], cwd=work, env=go_environment, check=True)
        subprocess.run(["dexcli", "visualize", "examples/task_changed.rs", "--language", "rust", *flags, str(work / "asana-rust")], cwd=rust, check=True)
        setup = json.loads((work / "asana-setup.json").read_text())
        binding, = setup["v2"]["connectorTriggerBindings"]
        unit, = binding["configurationUI"]["units"]
        ports = {entry["port"]: entry["jsonPointer"] for entry in unit["bindings"]}
        if not (binding["configurationEnabled"] and binding["modulePath"] == module and binding["moduleVersion"] == version
                and binding["connectorId"] == "asana" and binding["triggerName"] == "taskChanged"
                and binding["bindingName"] == "project-task-changes" and binding["connectionName"] == "asana-task-watcher"
                and unit["required"] and unit["unitId"] == "projectPicker" and ports == {
                    "workspaceId": "/workspaceId", "projectId": "/projectId", "projectName": "/projectName"}):
            raise ValueError("released graph did not declare the expected project picker")
        for name in ("asana-rust.json", "asana-setup.json"):
            (output / name).write_bytes((work / name).read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory to pass to dexcli dev -flow-rendering-dir")
    generate_graphs(parser.parse_args().output)
