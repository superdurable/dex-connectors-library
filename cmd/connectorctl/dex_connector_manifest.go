// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"

	"github.com/superdurable/dex-connectors-library/internal/codegen"
	"github.com/superdurable/dex-connectors-library/internal/codegen/gomodel"
	"github.com/superdurable/dex-connectors-library/schema"
)

type dexConnectorPackageManifest struct {
	ConnectorID string                      `json:"connectorId"`
	ReleaseTag  string                      `json:"releaseTag"`
	Package     dexConnectorPackageIdentity `json:"package"`
	Factories   []dexConnectorFactory       `json:"factories"`
}

type dexConnectorPackageIdentity struct {
	Ecosystem string `json:"ecosystem"`
	Name      string `json:"name"`
	Version   string `json:"version"`
}

type dexConnectorFactory struct {
	Name        string               `json:"name"`
	Kind        string               `json:"kind"`
	OperationID string               `json:"operationId,omitempty"`
	TriggerName string               `json:"triggerName,omitempty"`
	InputType   string               `json:"inputType,omitempty"`
	Description string               `json:"description,omitempty"`
	Agent       *dexConnectorAgent   `json:"agent,omitempty"`
	Fields      dexConnectorFields   `json:"fields"`
	Branches    []dexConnectorBranch `json:"branches,omitempty"`
	InputSchema map[string]any       `json:"inputSchema,omitempty"`
}

type dexConnectorAgent struct {
	Exposed  bool              `json:"exposed"`
	Approval string            `json:"approval,omitempty"`
	Retry    string            `json:"retry,omitempty"`
	Branches map[string]string `json:"branches,omitempty"`
	// RepeatOnUnknown is an exposed Mutation's tier once this language package requires an SDK that carries it.
	RepeatOnUnknown string `json:"repeatOnUnknown,omitempty"`
	// MaxSends is a limited Mutation's send cap, published with RepeatOnUnknown.
	MaxSends int32 `json:"maxSends,omitempty"`
}

type dexConnectorFields struct {
	StepType        string `json:"stepType,omitempty"`
	Annotations     string `json:"annotations,omitempty"`
	ConnectionName  string `json:"connectionName"`
	BindingName     string `json:"bindingName,omitempty"`
	ConfigurationUI string `json:"configurationUI,omitempty"`
	ResultAttribute string `json:"resultAttribute,omitempty"`
}

type dexConnectorBranch struct {
	ID       string `json:"id"`
	Field    string `json:"field"`
	Optional bool   `json:"optional"`
}

func generateNativePackage(manifestPath string, manifest schema.Manifest, goPackage *connectorGoPackage, language string, check bool) error {
	files, err := generatedLanguageManifestFiles(manifestPath, manifest, goPackage)
	if err != nil {
		return err
	}
	stale, err := staleLanguageManifestFiles(manifestPath, files)
	if err != nil {
		return err
	}
	directory := filepath.Join(filepath.Dir(manifestPath), language) + string(filepath.Separator)
	for path := range files {
		if !strings.HasPrefix(path, directory) {
			delete(files, path)
		}
	}
	for _, path := range stale {
		if !strings.HasPrefix(path, directory) {
			continue
		}
		if check {
			return fmt.Errorf("generated %s file is stale: %s", language, path)
		}
		if err := os.Remove(path); err != nil {
			return fmt.Errorf("remove stale %s: %w", path, err)
		}
	}
	if check {
		return checkGeneratedFiles(files)
	}
	return writeGeneratedFiles(files)
}

func generatedLanguageManifestFiles(manifestPath string, manifest schema.Manifest, goPackage *connectorGoPackage) (map[string][]byte, error) {
	files := make(map[string][]byte)
	if manifest.Spec.Languages == nil {
		return files, nil
	}
	connectorDirectory, err := connectorDirectoryInCatalog(manifestPath)
	if err != nil {
		return nil, err
	}
	inputModels, err := languageOperationInputModels(manifest, goPackage)
	if err != nil {
		return nil, err
	}
	for _, language := range []struct {
		name               string
		ecosystem          string
		packageDeclaration *schema.LanguagePackage
	}{
		{name: "python", ecosystem: "pypi", packageDeclaration: manifest.Spec.Languages.Python},
		{name: "typescript", ecosystem: "npm", packageDeclaration: manifest.Spec.Languages.TypeScript},
		{name: "java", ecosystem: "maven", packageDeclaration: manifest.Spec.Languages.Java},
		{name: "rust", ecosystem: "cargo", packageDeclaration: manifest.Spec.Languages.Rust},
	} {
		if language.packageDeclaration == nil {
			continue
		}
		// Each package advertises the tier only when its own SDK requirement carries it, whatever Go requires.
		hasSendCaps, err := languageHasRepeatOnUnknownSendCaps(manifestPath, language.name)
		if err != nil {
			return nil, err
		}
		packageManifest := dexConnectorPackageManifest{
			ConnectorID: manifest.Metadata.Name,
			ReleaseTag:  connectorReleaseTag(connectorDirectory, manifest.Metadata.Version),
			Package: dexConnectorPackageIdentity{
				Ecosystem: language.ecosystem,
				Name:      languagePackageName(connectorDirectory, language.name, language.packageDeclaration.Package),
				Version:   strings.TrimPrefix(language.packageDeclaration.Version, "v"),
			},
			Factories: make([]dexConnectorFactory, 0, len(language.packageDeclaration.Operations)+len(language.packageDeclaration.Triggers)),
		}
		selectedOperations := make(map[string]bool, len(language.packageDeclaration.Operations))
		for _, name := range language.packageDeclaration.Operations {
			selectedOperations[name] = true
		}
		for _, operation := range manifest.Spec.Operations {
			if !selectedOperations[operation.Name] {
				continue
			}
			fields := dexConnectorFields{ConnectionName: "connectionName", ResultAttribute: "resultAttribute"}
			if language.name == "python" || language.name == "rust" {
				fields.StepType = "step_type"
				fields.Annotations = "annotations"
				fields.ConnectionName = "connection_name"
				fields.ResultAttribute = "result_attribute"
			} else {
				fields.StepType = "stepType"
				fields.Annotations = "annotations"
			}
			factory := dexConnectorFactory{
				Kind: operation.Kind, OperationID: operation.Name, Description: modelFacingOperationDescription(operation),
				Fields: fields, Branches: make([]dexConnectorBranch, 0, len(operation.Branches)),
			}
			if inputModels != nil {
				if factory.InputSchema, err = inputModels.JSONSchema(operation.InputType); err != nil {
					return nil, fmt.Errorf("%s %s input schema: %w", language.name, operation.Name, err)
				}
				factory.InputType = operation.InputType
				factory.Agent = dexConnectorOperationAgent(operation, hasSendCaps)
			}
			if language.name == "python" || language.name == "rust" {
				factory.Name = pythonStepFactoryName(operation.Name)
			} else {
				factory.Name = "new" + operation.GoName + "Step"
			}
			mappedFields := map[string]bool{
				fields.StepType: true, fields.Annotations: true,
				fields.ConnectionName: true, fields.ResultAttribute: true,
			}
			for _, branch := range operation.Branches {
				field := branch.ID
				if language.name == "python" || language.name == "rust" {
					field = lowerCamelToSnake(branch.ID)
				}
				if mappedFields[field] {
					return nil, fmt.Errorf("%s %s factory maps more than one field to %q", language.name, operation.Name, field)
				}
				mappedFields[field] = true
				factory.Branches = append(factory.Branches, dexConnectorBranch{ID: branch.ID, Field: field, Optional: branch.Optional})
			}
			packageManifest.Factories = append(packageManifest.Factories, factory)
		}
		selectedTriggers := declaredTriggers(manifest, language.packageDeclaration.Triggers)
		var nativeBindings []codegen.NativeTriggerBinding
		for _, trigger := range selectedTriggers {
			factory := triggerBindingFactory(trigger, language.name)
			packageManifest.Factories = append(packageManifest.Factories, factory)
			if language.name == "java" || language.name == "rust" {
				nativeBindings = append(nativeBindings, codegen.NativeTriggerBinding{Trigger: trigger, FactoryName: factory.Name})
			}
		}
		contents, err := encodeLanguageManifest(packageManifest)
		if err != nil {
			return nil, fmt.Errorf("encode %s connector package manifest: %w", language.name, err)
		}
		path := filepath.Join(filepath.Dir(manifestPath), language.name)
		if len(nativeBindings) > 0 {
			source, err := codegen.GenerateTriggerBindings(manifest, language.name, nativeBindings)
			if err != nil {
				return nil, err
			}
			target := filepath.Join(path, "src", "generated_trigger_bindings.rs")
			if language.name == "java" {
				target = filepath.Join(path, "src", "main", "java", "io", "superdurable", "dexconnectors", manifest.Spec.Codegen.Go.Package, "GeneratedTriggerBindings.java")
			}
			files[target] = source
		}
		switch language.name {
		case "python":
			importPackage := pythonImportPackageName(connectorDirectory)
			path = filepath.Join(path, "src", "dex_connectors", importPackage)
		case "rust":
			definitions, err := codegen.GenerateRustDefinitions(manifest, language.packageDeclaration.Operations)
			if err != nil {
				return nil, err
			}
			files[filepath.Join(path, "src", "generated_definitions.rs")] = definitions
		case "java":
			path = javaConnectorManifestDirectory(filepath.Dir(manifestPath), connectorDirectory)
			definitions, err := codegen.GenerateJavaDefinitions(manifest, language.packageDeclaration.Operations)
			if err != nil {
				return nil, err
			}
			files[filepath.Join(path, "operation-definitions.json")] = definitions
		}
		if (language.name == "java" || language.name == "rust") && codegen.HasDeclaredTokenGrants(manifest) {
			authorization, err := codegen.GenerateRefreshAuthorization(manifest)
			if err != nil {
				return nil, err
			}
			target := filepath.Join(path, "refresh-authorization.json")
			if language.name == "rust" {
				target = filepath.Join(path, "src", "generated_refresh_authorization.json")
			}
			files[target] = append(authorization, '\n')
		}
		if manifest.Spec.Codegen.ModelCatalog != nil && (language.name == "java" || language.name == "rust") && selectedOperations["listModels"] {
			client, err := codegen.GenerateModelCatalogClient(manifest, connectorDirectory, language.name)
			if err != nil {
				return nil, err
			}
			target := filepath.Join(filepath.Dir(manifestPath), "rust", "src", "generated_model_catalog.rs")
			if language.name == "java" {
				target = filepath.Join(filepath.Dir(manifestPath), "java", "src", "main", "java", "io", "superdurable", "dexconnectors", manifest.Spec.Codegen.Go.Package, "ModelCatalog.java")
			}
			files[target] = client
		}
		files[filepath.Join(path, "dex-connector.json")] = contents
	}
	return files, nil
}

// Language packages share one graph and publish the same schema for an operation.
// It returns nil for a fixture without authored Go models; the catalog test requires every schema.
func languageOperationInputModels(manifest schema.Manifest, goPackage *connectorGoPackage) (*gomodel.Graph, error) {
	hasAuthoredGoTypes, err := hasAuthoredGoSource(goPackage.goDirectory)
	if err != nil || !hasAuthoredGoTypes {
		return nil, err
	}
	return loadOperationInputModels(goPackage, manifest, languageSelectedOperations(manifest))
}

// languageSelectedOperations names the operations that any language package implements.
func languageSelectedOperations(manifest schema.Manifest) map[string]bool {
	selectedOperations := make(map[string]bool)
	if manifest.Spec.Languages == nil {
		return selectedOperations
	}
	for _, languageName := range schema.PackageLanguageNames() {
		language := manifest.Spec.Languages.DeclarationOfLanguage(languageName)
		if language == nil {
			continue
		}
		for _, name := range language.Operations {
			selectedOperations[name] = true
		}
	}
	return selectedOperations
}

// loadOperationInputModels roots the graph at selected inputs in manifest order; the root set decides model names.
func loadOperationInputModels(goPackage *connectorGoPackage, manifest schema.Manifest, selectedOperations map[string]bool) (*gomodel.Graph, error) {
	var inputTypes []string
	for _, operation := range manifest.Spec.Operations {
		if selectedOperations[operation.Name] {
			inputTypes = append(inputTypes, operation.InputType)
		}
	}
	graph, err := goPackage.graph(inputTypes)
	if err != nil {
		return nil, err
	}
	return &graph, nil
}

func modelFacingOperationDescription(operation schema.Operation) string {
	if operation.Agent != nil && operation.Agent.Description != "" {
		return strings.TrimSpace(operation.Agent.Description)
	}
	return strings.TrimSpace(operation.Description)
}

// dexConnectorOperationAgent keeps retry to safe or absent, the only values Dex agent hosts accept;
// the tier travels in repeatOnUnknown and maxSends, which earlier hosts ignore.
func dexConnectorOperationAgent(operation schema.Operation, hasRepeatOnUnknownSendCaps bool) *dexConnectorAgent {
	if operation.Agent == nil {
		return nil
	}
	agent := &dexConnectorAgent{Exposed: *operation.Agent.Exposed, Approval: operation.Agent.Approval, Branches: operation.Agent.Branches}
	if !agent.Exposed || operation.Kind != "mutation" {
		return agent
	}
	if codegen.IsAgentRetrySafe(operation) {
		agent.Retry = schema.OperationAgentRetrySafe
	}
	if hasRepeatOnUnknownSendCaps {
		agent.RepeatOnUnknown = operation.ResolvedRepeatOnUnknown()
		agent.MaxSends = operation.ResolvedMaxSends()
	}
	return agent
}

// Descriptions are prose for a model, so keep comparison operators readable in the file.
func encodeLanguageManifest(packageManifest dexConnectorPackageManifest) ([]byte, error) {
	var contents bytes.Buffer
	encoder := json.NewEncoder(&contents)
	encoder.SetEscapeHTML(false)
	encoder.SetIndent("", "  ")
	if err := encoder.Encode(packageManifest); err != nil {
		return nil, err
	}
	return contents.Bytes(), nil
}

func pythonImportPackageName(connectorDirectory string) string {
	packageName := strings.NewReplacer("/", "_", "-", "_").Replace(strings.TrimPrefix(connectorDirectory, "connectors/"))
	if packageName != "" && packageName[0] >= '0' && packageName[0] <= '9' {
		return "_" + packageName
	}
	return packageName
}

func staleLanguageManifestFiles(manifestPath string, generated map[string][]byte) ([]string, error) {
	connectorDirectory := filepath.Dir(manifestPath)
	pythonFiles, err := filepath.Glob(filepath.Join(connectorDirectory, "python", "src", "dex_connectors", "*", "dex-connector.json"))
	if err != nil {
		return nil, fmt.Errorf("find Python connector package manifests: %w", err)
	}
	paths := append(pythonFiles, filepath.Join(connectorDirectory, "typescript", "dex-connector.json"),
		filepath.Join(connectorDirectory, "rust", "dex-connector.json"), filepath.Join(connectorDirectory, "rust", "src", "generated_definitions.rs"))
	paths = append(paths, filepath.Join(connectorDirectory, "rust", "src", "generated_model_catalog.rs"), filepath.Join(connectorDirectory, "rust", "src", "generated_trigger_bindings.rs"), filepath.Join(connectorDirectory, "rust", "src", "generated_refresh_authorization.json"))
	for _, name := range []string{"ModelCatalog.java", "GeneratedTriggerBindings.java"} {
		javaSources, err := filepath.Glob(filepath.Join(connectorDirectory, "java", "src", "main", "java", "io", "superdurable", "dexconnectors", "*", name))
		if err != nil {
			return nil, err
		}
		for _, path := range javaSources {
			content, err := os.ReadFile(path)
			if err != nil {
				return nil, err
			}
			if bytes.Contains(content, []byte("// Code generated by connectorctl. DO NOT EDIT.")) {
				paths = append(paths, path)
			}
		}
	}
	javaResources := filepath.Join(connectorDirectory, "java", "src", "main", "resources", "META-INF", "dex-connectors")
	err = filepath.WalkDir(javaResources, func(path string, entry os.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if (entry.Name() == "dex-connector.json" || entry.Name() == "operation-definitions.json" || entry.Name() == "refresh-authorization.json") && !entry.IsDir() {
			paths = append(paths, path)
		}
		return nil
	})
	if err != nil && !os.IsNotExist(err) {
		return nil, fmt.Errorf("find Java connector package manifests: %w", err)
	}
	stale := make([]string, 0)
	for _, path := range paths {
		if _, isGenerated := generated[path]; isGenerated {
			continue
		}
		if _, err := os.Lstat(path); err == nil {
			stale = append(stale, path)
		} else if !os.IsNotExist(err) {
			return nil, fmt.Errorf("inspect %s: %w", path, err)
		}
	}
	return stale, nil
}

func javaConnectorManifestDirectory(connectorPath, catalogDirectory string) string {
	return filepath.Join(connectorPath, "java", "src", "main", "resources", "META-INF", "dex-connectors",
		filepath.FromSlash(strings.TrimPrefix(catalogDirectory, "connectors/")))
}

// pythonStepFactoryName is the Python Step factory of an operation; Go agent tool names share its snake case.
func pythonStepFactoryName(operationID string) string {
	return "new_" + lowerCamelToSnake(operationID) + "_step"
}

func connectorReleaseTag(connectorDirectory, version string) string {
	return connectorDirectory + "/go/" + version
}

func lowerCamelToSnake(name string) string {
	var converted strings.Builder
	characters := []rune(name)
	for index, character := range characters {
		if character >= 'A' && character <= 'Z' {
			isPreviousLowerOrDigit := index > 0 && ((characters[index-1] >= 'a' && characters[index-1] <= 'z') || (characters[index-1] >= '0' && characters[index-1] <= '9'))
			isEndOfAcronym := index > 0 && index+1 < len(characters) && characters[index-1] >= 'A' && characters[index-1] <= 'Z' && characters[index+1] >= 'a' && characters[index+1] <= 'z'
			// A trailing lowercase s pluralizes the acronym, as in listStoryIDs.
			isAcronymPlural := index+1 < len(characters) && characters[index+1] == 's' && (index+2 == len(characters) || characters[index+2] < 'a' || characters[index+2] > 'z')
			isEndOfAcronym = isEndOfAcronym && !isAcronymPlural
			if isPreviousLowerOrDigit || isEndOfAcronym {
				converted.WriteByte('_')
			}
			converted.WriteRune(character + ('a' - 'A'))
		} else {
			converted.WriteRune(character)
		}
	}
	return converted.String()
}

// triggerBindingFactory describes the static binding fields Dex Web reads from a language package.
func triggerBindingFactory(trigger schema.Trigger, languageName string) dexConnectorFactory {
	factory := dexConnectorFactory{
		Name: "define" + trigger.GoName + "TriggerBinding", Kind: "trigger", TriggerName: trigger.Name,
		Fields: dexConnectorFields{ConnectionName: "connectionName", BindingName: "bindingName", ConfigurationUI: "configurationUI"},
	}
	if languageName == "python" || languageName == "rust" {
		factory.Name = pythonTriggerBindingFactoryName(trigger.Name)
		factory.Fields = dexConnectorFields{ConnectionName: "connection_name", BindingName: "binding_name", ConfigurationUI: "configuration_ui"}
	}
	return factory
}

// declaredTriggers returns the manifest Triggers a language package lists, in manifest order.
func declaredTriggers(manifest schema.Manifest, declared []string) []schema.Trigger {
	selected := make(map[string]bool, len(declared))
	for _, name := range declared {
		selected[name] = true
	}
	triggers := make([]schema.Trigger, 0, len(declared))
	for _, trigger := range manifest.Spec.Triggers {
		if selected[trigger.Name] {
			triggers = append(triggers, trigger)
		}
	}
	return triggers
}

// pythonTriggerBindingFactoryName is the Python mirror of TypeScript define<GoName>TriggerBinding.
func pythonTriggerBindingFactoryName(triggerName string) string {
	return "define_" + lowerCamelToSnake(triggerName) + "_trigger_binding"
}
