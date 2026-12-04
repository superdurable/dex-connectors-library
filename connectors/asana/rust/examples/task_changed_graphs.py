# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Generate the Asana task change Flow graph and its released project picker for Dex Web."""

import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def generate_graphs(output: Path) -> None:
    # Java and Rust distribute this script beside their runnable examples.
    package = Path(__file__).absolute().parents[1]
    descriptor = package / "dex-connector.json"
    if descriptor.is_file():
        language = "rust"
        flow = "examples/task_changed.rs"
    else:
        language = "java"
        flow = "examples/io/superdurable/dexconnectors/asana/TaskChangedFlow.java"
        descriptor = package / "src/main/resources/META-INF/dex-connectors/asana/dex-connector.json"
    module_path, version = json.loads(descriptor.read_text())["releaseTag"].rsplit("/", 1)
    if module_path != "connectors/asana/go":
        raise ValueError("expected an Asana Go UI release")
    module = f"github.com/superdurable/dex-connectors-library/{module_path}"
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    flags = ["--schema-version", "2.0", "--lint", "app", "--open=false", "--json", "--out"]
    with TemporaryDirectory() as directory:
        work = Path(directory)
        go = {"cwd": work, "env": {**os.environ, "GOWORK": "off"}, "check": True}
        subprocess.run(["go", "mod", "init", "example.com/asana-task-binding"], **go)
        subprocess.run(["go", "mod", "edit", "-require", f"{module}@{version}"], **go)
        package_info = subprocess.run(
            ["go", "mod", "download", "-json", f"{module}@{version}"], **go, stdout=subprocess.PIPE
        )
        source = Path(json.loads(package_info.stdout)["Dir"]) / "examples/task-changed/flow/workflow.go"
        (work / "workflow.go").write_bytes(source.read_bytes())
        subprocess.run(["go", "mod", "tidy"], **go)
        subprocess.run(["dexcli", "visualize", "workflow.go", *flags, work / "asana-setup"], **go)
        subprocess.run(
            ["dexcli", "visualize", flow, "--language", language, *flags, work / f"asana-{language}"],
            cwd=package, check=True,
        )
        setup = json.loads((work / "asana-setup.json").read_text())
        binding, = setup["v2"]["connectorTriggerBindings"]
        unit, = binding["configurationUI"]["units"]
        ports = {entry["port"]: entry["jsonPointer"] for entry in unit["bindings"]}
        expected = {
            "configurationEnabled": True,
            "modulePath": module,
            "moduleVersion": version,
            "connectorId": "asana",
            "triggerName": "taskChanged",
            "bindingName": "project-task-changes",
            "connectionName": "asana-task-watcher",
        }
        if (any(binding.get(key) != value for key, value in expected.items())
                or not unit["required"] or unit["unitId"] != "projectPicker"
                or ports != {key: "/" + key for key in ("workspaceId", "projectId", "projectName")}):
            raise ValueError("released graph did not declare the expected project picker")
        for name in (f"asana-{language}.json", "asana-setup.json"):
            (output / name).write_bytes((work / name).read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory to pass to dexcli dev -flow-rendering-dir")
    generate_graphs(parser.parse_args().output)
