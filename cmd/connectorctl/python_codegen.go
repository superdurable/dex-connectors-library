// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package main

import (
	"bytes"
	_ "embed"
	"encoding/json"
	"fmt"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"slices"
	"strings"

	"github.com/superdurable/dex-connectors-library/internal/codegen"
	"github.com/superdurable/dex-connectors-library/internal/codegen/gomodel"
	"github.com/superdurable/dex-connectors-library/schema"
)

//go:embed python_codegen.py
var pythonCodegenSource string

//go:embed python_timestamp.py.txt
var pythonTimestampSource string

type pythonCodegenInput struct {
	Manifest               schema.Manifest        `json:"manifest"`
	Models                 []gomodel.Model        `json:"models"`
	PackageName            string                 `json:"packageName"`
	MockPackageName        string                 `json:"mockPackageName"`
	ModelAliases           map[string]string      `json:"modelAliases"`
	CompatibilityModels    []string               `json:"compatibilityModels,omitempty"`
	SharedRequiredFields   map[string][]string    `json:"sharedRequiredFields"`
	HasDeclaredTokenGrants bool                   `json:"hasDeclaredTokenGrants"`
	TimestampSource        string                 `json:"timestampSource"`
	Triggers               []pythonCodegenTrigger `json:"triggers"`
	// RepeatOnUnknownTiers holds each Mutation's resolved tier, keyed by operation name, only for a package
	// whose dex-connectors-sdk floor carries the fields; nil keeps the earlier output.
	RepeatOnUnknownTiers map[string]pythonRepeatOnUnknownTier `json:"repeatOnUnknownTiers,omitempty"`
}

type pythonRepeatOnUnknownTier struct {
	RepeatOnUnknown string `json:"repeatOnUnknown"`
	MaxSends        int32  `json:"maxSends"`
}

// pythonRepeatOnUnknownTiers resolves every Mutation's tier so the script never re-derives manifest defaults.
func pythonRepeatOnUnknownTiers(manifest schema.Manifest) map[string]pythonRepeatOnUnknownTier {
	tiers := make(map[string]pythonRepeatOnUnknownTier)
	for _, operation := range manifest.Spec.Operations {
		if operation.Kind == "mutation" {
			tiers[operation.Name] = pythonRepeatOnUnknownTier{RepeatOnUnknown: operation.ResolvedRepeatOnUnknown(), MaxSends: operation.ResolvedMaxSends()}
		}
	}
	return tiers
}

// pythonCodegenTrigger carries Go-derived names, so generated code matches dex-connector.json factories.
type pythonCodegenTrigger struct {
	Name              string `json:"name"`
	ConstantName      string `json:"constantName"`
	FactoryName       string `json:"factoryName"`
	Description       string `json:"description"`
	EventType         string `json:"eventType"`
	ConfigurationType string `json:"configurationType"`
}

var pythonModelAliasPattern = regexp.MustCompile(`(?m)^# connectorctl: model-alias ([A-Za-z_][A-Za-z_0-9]*)=([A-Za-z_][A-Za-z_0-9]*)$`)
var pythonPublishedModelPattern = regexp.MustCompile(`(?m)^class ([A-Za-z][A-Za-z_0-9]*):$`)

func generatedPythonFiles(manifestPath string, manifest schema.Manifest, goPackage *connectorGoPackage) (map[string][]byte, error) {
	files := make(map[string][]byte)
	if manifest.Spec.Languages == nil || manifest.Spec.Languages.Python == nil {
		return files, nil
	}
	connectorDirectory, err := connectorDirectoryInCatalog(manifestPath)
	if err != nil {
		return nil, err
	}
	packageName := pythonImportPackageName(connectorDirectory)
	packageDirectory := filepath.Join(filepath.Dir(manifestPath), "python", "src", "dex_connectors", packageName)
	if _, err := os.Stat(filepath.Join(packageDirectory, "__init__.py")); os.IsNotExist(err) {
		return files, nil
	} else if err != nil {
		return nil, err
	}
	rootNames := make([]string, 0, len(manifest.Spec.Languages.Python.Operations)*2)
	for _, operationName := range manifest.Spec.Languages.Python.Operations {
		for _, operation := range manifest.Spec.Operations {
			if operation.Name == operationName {
				rootNames = append(rootNames, operation.InputType, operation.OutputType)
				break
			}
		}
	}
	for _, trigger := range declaredTriggers(manifest, manifest.Spec.Languages.Python.Triggers) {
		rootNames = append(rootNames, trigger.EventType, trigger.ConfigurationType)
	}
	publishedNames, err := publishedPythonModelNames(filepath.Join(packageDirectory, "_generated", "models.py"))
	if err != nil {
		return nil, err
	}
	models, err := goPackage.graph(rootNames, publishedNames...)
	if err != nil {
		return nil, err
	}
	publicModels, err := os.ReadFile(filepath.Join(packageDirectory, "models.py"))
	if err != nil && !os.IsNotExist(err) {
		return nil, fmt.Errorf("read Python model facade: %w", err)
	}
	modelAliases := make(map[string]string)
	for _, match := range pythonModelAliasPattern.FindAllStringSubmatch(string(publicModels), -1) {
		modelAliases[match[1]] = match[2]
	}
	mockFacades, err := filepath.Glob(filepath.Join(packageDirectory, "*mock", "__init__.py"))
	if err != nil {
		return nil, fmt.Errorf("find Python mock facade: %w", err)
	}
	if len(mockFacades) > 1 {
		return nil, fmt.Errorf("multiple Python mock facades in %s", packageDirectory)
	}
	mockPackageName := manifest.Spec.Codegen.Go.Package + "mock"
	if len(mockFacades) == 1 {
		mockPackageName = filepath.Base(filepath.Dir(mockFacades[0]))
	}
	compatibilityModels, err := publishedPythonModelNames(filepath.Join(packageDirectory, "_compatibility_models.py"))
	if err != nil {
		return nil, err
	}
	input := pythonCodegenInput{CompatibilityModels: compatibilityModels, Manifest: manifest, Models: models.Models, PackageName: packageName, MockPackageName: mockPackageName, ModelAliases: modelAliases, HasDeclaredTokenGrants: codegen.HasDeclaredTokenGrants(manifest)}
	hasSendCaps, err := hasPythonRepeatOnUnknownSendCaps(manifestPath)
	if err != nil {
		return nil, err
	}
	if hasSendCaps {
		input.RepeatOnUnknownTiers = pythonRepeatOnUnknownTiers(manifest)
	}
	generated, err := renderPythonCodegen(input)
	if err != nil {
		return nil, err
	}
	manualFiles := map[string]string{
		"connection.py": filepath.Join(packageDirectory, "connection.py"),
		"steps.py":      filepath.Join(packageDirectory, "steps.py"),
		"triggers.py":   filepath.Join(packageDirectory, "triggers.py"),
	}
	if len(mockFacades) == 1 {
		manualFiles["mock.py"] = mockFacades[0]
	}
	for name, source := range generated {
		if facadePath, exists := manualFiles[name]; exists {
			isManual, err := isHandwrittenPythonFacade(facadePath)
			if err != nil {
				return nil, err
			}
			if isManual {
				continue
			}
		}
		files[filepath.Join(packageDirectory, "_generated", name)] = []byte(source)
	}
	if len(mockFacades) == 0 {
		if _, hasMock := generated["mock.py"]; hasMock {
			files[filepath.Join(packageDirectory, mockPackageName, "__init__.py")] = []byte(
				"# Copyright (c) 2026 Super Durable\n# SPDX-License-Identifier: MIT\n" +
					"# ruff: noqa: F403\n\n" +
					"from .._generated.mock import *\nfrom .._generated.mock import __all__ as __all__\n",
			)
		}
	}
	sharedDataFiles, err := connectorSharedDataFiles(filepath.Dir(manifestPath))
	if err != nil {
		return nil, err
	}
	for name, contents := range sharedDataFiles {
		files[filepath.Join(packageDirectory, pythonGeneratedDataDirectory, name)] = contents
	}
	return files, nil
}

// rejectManifestPythonPackageSymlinks checks the python/ directory beside a manifest, even an undeclared one.
func rejectManifestPythonPackageSymlinks(manifestPath string) error {
	pythonPath := filepath.Join(filepath.Dir(manifestPath), "python")
	if _, err := os.Lstat(pythonPath); os.IsNotExist(err) {
		return nil
	} else if err != nil {
		return fmt.Errorf("inspect connector Python package %s: %w", pythonPath, err)
	}
	connectorDirectory, err := connectorDirectoryInCatalog(manifestPath)
	if err != nil {
		return err
	}
	repositoryRoot, err := filepath.Abs(filepath.Dir(manifestPath))
	if err != nil {
		return err
	}
	for range strings.Split(connectorDirectory, "/") {
		repositoryRoot = filepath.Dir(repositoryRoot)
	}
	return rejectPythonPackageSymlinks(repositoryRoot, connectorDirectory)
}

// pythonGeneratedDataDirectory is generator-owned, so any file it holds that generation did not produce is stale.
var pythonGeneratedDataDirectory = filepath.Join("_generated", "data")

// Copy shared JSON because Python builds preserve symlinks.
func connectorSharedDataFiles(connectorPath string) (map[string][]byte, error) {
	entries, err := os.ReadDir(connectorPath)
	if err != nil {
		return nil, fmt.Errorf("read connector directory %s: %w", connectorPath, err)
	}
	files := make(map[string][]byte)
	for _, entry := range entries {
		if entry.IsDir() || filepath.Ext(entry.Name()) != ".json" {
			continue
		}
		path := filepath.Join(connectorPath, entry.Name())
		if err := requireRegularFile(path, "shared connector data file"); err != nil {
			return nil, err
		}
		contents, err := os.ReadFile(path)
		if err != nil {
			return nil, fmt.Errorf("read shared connector data file %s: %w", path, err)
		}
		files[entry.Name()] = contents
	}
	return files, nil
}

func publishedPythonModelNames(path string) ([]string, error) {
	contents, err := os.ReadFile(path)
	if os.IsNotExist(err) {
		return nil, nil
	}
	if err != nil {
		return nil, fmt.Errorf("read existing Python models: %w", err)
	}
	var names []string
	for _, match := range pythonPublishedModelPattern.FindAllSubmatch(contents, -1) {
		names = append(names, string(match[1]))
	}
	return names, nil
}

func renderPythonCodegen(input pythonCodegenInput) (map[string]string, error) {
	input.TimestampSource = pythonTimestampSource
	input.HasDeclaredTokenGrants = codegen.HasDeclaredTokenGrants(input.Manifest)
	input.SharedRequiredFields = make(map[string][]string)
	input.Triggers = nil
	if input.Manifest.Spec.Languages != nil && input.Manifest.Spec.Languages.Python != nil {
		for _, trigger := range declaredTriggers(input.Manifest, input.Manifest.Spec.Languages.Python.Triggers) {
			input.Triggers = append(input.Triggers, pythonCodegenTrigger{
				Name: trigger.Name, ConstantName: strings.ToUpper(lowerCamelToSnake(trigger.Name)),
				FactoryName: pythonTriggerBindingFactoryName(trigger.Name), Description: trigger.Description,
				EventType: trigger.EventType, ConfigurationType: trigger.ConfigurationType,
			})
		}
	}
	for _, method := range input.Manifest.Spec.Auth.AuthMethods() {
		input.SharedRequiredFields[method.ID] = codegen.SharedRequiredCredentialFields(method)
	}
	payload, err := json.Marshal(input)
	if err != nil {
		return nil, fmt.Errorf("encode Python generation input: %w", err)
	}
	command := exec.Command("python3", "-c", pythonCodegenSource)
	command.Stdin = bytes.NewReader(payload)
	var output bytes.Buffer
	var diagnostics bytes.Buffer
	command.Stdout = &output
	command.Stderr = &diagnostics
	if err := command.Run(); err != nil {
		return nil, fmt.Errorf("generate Python connector: %w: %s", err, diagnostics.String())
	}
	var generated map[string]string
	if err := json.Unmarshal(output.Bytes(), &generated); err != nil {
		return nil, fmt.Errorf("decode Python generation output: %w", err)
	}
	return generated, nil
}

func isHandwrittenPythonFacade(path string) (bool, error) {
	source, err := os.ReadFile(path)
	if os.IsNotExist(err) {
		return false, nil
	}
	if err != nil {
		return false, fmt.Errorf("read Python facade %s: %w", path, err)
	}
	return bytes.Contains(source, []byte("# connectorctl: handwritten facade")), nil
}

func stalePythonFiles(manifestPath string, generated map[string][]byte) ([]string, error) {
	if len(generated) == 0 {
		return nil, nil
	}
	connectorDirectory, err := connectorDirectoryInCatalog(manifestPath)
	if err != nil {
		return nil, err
	}
	importPackageDirectory := filepath.Join(filepath.Dir(manifestPath), "python", "src", "dex_connectors", pythonImportPackageName(connectorDirectory))
	packageDirectory := filepath.Join(importPackageDirectory, "_generated")
	entries, err := os.ReadDir(packageDirectory)
	if os.IsNotExist(err) {
		return nil, nil
	}
	if err != nil {
		return nil, fmt.Errorf("read generated Python module: %w", err)
	}
	var stale []string
	for _, entry := range entries {
		if entry.IsDir() || filepath.Ext(entry.Name()) != ".py" {
			continue
		}
		path := filepath.Join(packageDirectory, entry.Name())
		if _, expected := generated[path]; !expected {
			stale = append(stale, path)
		}
	}
	dataDirectory := filepath.Join(importPackageDirectory, pythonGeneratedDataDirectory)
	dataEntries, err := os.ReadDir(dataDirectory)
	if err != nil && !os.IsNotExist(err) {
		return nil, fmt.Errorf("read generated Python data: %w", err)
	}
	for _, entry := range dataEntries {
		path := filepath.Join(dataDirectory, entry.Name())
		if _, expected := generated[path]; expected {
			continue
		}
		subtree, err := pathsChildrenFirst(path)
		if err != nil {
			return nil, err
		}
		stale = append(stale, subtree...)
	}
	return stale, nil
}

// pathsChildrenFirst lists a subtree so removing paths in order empties each directory before removing it.
func pathsChildrenFirst(root string) ([]string, error) {
	var paths []string
	err := filepath.WalkDir(root, func(path string, _ fs.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		paths = append(paths, path)
		return nil
	})
	if err != nil {
		return nil, fmt.Errorf("list stale generated Python data %s: %w", root, err)
	}
	slices.Reverse(paths)
	return paths, nil
}
