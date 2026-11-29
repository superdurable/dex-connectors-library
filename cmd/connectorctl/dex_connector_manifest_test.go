// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/santhosh-tekuri/jsonschema/v6"
	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/schema"
)

func TestOperationAndBranchNamesBecomePythonKeywords(t *testing.T) {
	require.Equal(t, "get_http_response", lowerCamelToSnake("getHTTPResponse"))
	require.Equal(t, "not_found", lowerCamelToSnake("notFound"))
	// An acronym followed by a word is one Python identifier segment.
	require.Equal(t, "read_id_token", lowerCamelToSnake("readIDToken"))
	require.Equal(t, "list_story_ids", lowerCamelToSnake("listStoryIDs"))
	require.Equal(t, "read_ids_from_cache", lowerCamelToSnake("readIDsFromCache"))
	require.Equal(t, "get_api_settings", lowerCamelToSnake("getAPISettings"))
	require.Equal(t, "acme_data_api", pythonImportPackageName("connectors/acme/data-api"))
	require.Equal(t, "_365api", pythonImportPackageName("connectors/365api"))
}

// sdkgo mirrors lowerCamelToSnake to name agent tools; both read the same vectors.
func TestLowerCamelToSnakeMatchesSDKAgentToolNameVectors(t *testing.T) {
	contents, err := os.ReadFile(filepath.Join("..", "..", "sdkgo", "testdata", "agent_tool_names.json"))
	require.NoError(t, err)
	var document struct {
		Vectors []struct {
			OperationID string `json:"operationId"`
			SnakeCase   string `json:"snakeCase"`
		} `json:"vectors"`
	}
	require.NoError(t, json.Unmarshal(contents, &document))
	require.NotEmpty(t, document.Vectors)
	for _, vector := range document.Vectors {
		require.Equal(t, vector.SnakeCase, lowerCamelToSnake(vector.OperationID), vector.OperationID)
	}
}

func TestGenerateLanguagePackageManifestsAndDetectDrift(t *testing.T) {
	repositoryRoot := t.TempDir()
	connectorDirectory := filepath.Join(repositoryRoot, "connectors", "google", "sheets")
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "python"), 0o755))
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "typescript"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, "catalog.yaml"), []byte("connectors: []\n"), 0o600))
	fixture, err := os.ReadFile(filepath.Join("..", "..", "schema", "testdata", "google-oauth.yaml"))
	require.NoError(t, err)
	languages := `  languages:
    python: {version: v0.2.0, package: dex-connector-custom-sheets, operations: [appendRows], triggers: []}
    typescript: {version: v0.3.0, operations: [appendRows], triggers: []}
    java: {version: v0.4.0, operations: [appendRows], triggers: []}
    rust: {version: v0.5.0, operations: [appendRows], triggers: []}
`
	manifestSource := strings.Replace(string(fixture), "spec:\n", "spec:\n"+languages, 1)
	manifestSource = strings.Replace(manifestSource, "  operations:\n", `  studio:
    setup:
      entrypoint: index.html
      hostApiRange: ">=0.1.0 <0.2.0"
      backendCapabilities: [configuration.write]
      mockScenarios: [ready]
      icon: icon.svg
    units:
      - id: sheetPicker
        goName: SheetPicker
        description: Select a sheet.
        outputs:
          - {name: sheetId, goName: SheetID, type: string}
  triggers:
    - {name: rowChanged, goName: RowChanged, eventType: RowChangedEvent, configurationType: RowChangedConfiguration, description: Receive a changed row.}
  operations:
`, 1)
	manifestPath := filepath.Join(connectorDirectory, "connector.yaml")
	require.NoError(t, os.WriteFile(manifestPath, []byte(manifestSource), 0o600))
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "go"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "go", "go.mod"), []byte("module example.com/sheets\n\ngo 1.24\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "python", "pyproject.toml"), []byte("[project]\nname = \"dex-connector-custom-sheets\"\nversion = \"0.2.0\"\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "typescript", "package.json"), []byte(`{"name":"@superdurable/connector-google-sheets","version":"0.3.0"}`), 0o600))
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "java"), 0o755))
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "rust"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "java", "gradle.properties"),
		[]byte("group=io.superdurable\nartifactId=dex-connector-google-sheets\nversion=0.4.0\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "rust", "Cargo.toml"),
		[]byte("[package]\nname = \"dex-connector-google-sheets\"\nversion = \"0.5.0\"\n"), 0o600))
	require.NoError(t, generate([]string{manifestPath}))
	require.NoError(t, generate([]string{"--check", manifestPath}))
	jsonSchemaBytes, err := os.ReadFile(filepath.Join("..", "..", "schema", "dex-connector.schema.json"))
	require.NoError(t, err)
	var jsonSchema any
	require.NoError(t, json.Unmarshal(jsonSchemaBytes, &jsonSchema))
	compiler := jsonschema.NewCompiler()
	require.NoError(t, compiler.AddResource("https://connectors.dex.dev/dex-connector.schema.json", jsonSchema))
	compiledSchema, err := compiler.Compile("https://connectors.dex.dev/dex-connector.schema.json")
	require.NoError(t, err)
	for _, testCase := range []struct {
		path, name, ecosystem, version, factory, stepType, connectionName, branchField string
	}{
		{filepath.Join(connectorDirectory, "python", "src", "dex_connectors", "google_sheets", "dex-connector.json"), "dex-connector-custom-sheets", "pypi", "0.2.0", "new_append_rows_step", "step_type", "connection_name", "appended"},
		{filepath.Join(connectorDirectory, "typescript", "dex-connector.json"), "@superdurable/connector-google-sheets", "npm", "0.3.0", "newAppendRowsStep", "stepType", "connectionName", "appended"},
		{filepath.Join(connectorDirectory, "java", "src", "main", "resources", "META-INF", "dex-connectors", "google", "sheets", "dex-connector.json"), "io.superdurable:dex-connector-google-sheets", "maven", "0.4.0", "newAppendRowsStep", "stepType", "connectionName", "appended"},
		{filepath.Join(connectorDirectory, "rust", "dex-connector.json"), "dex-connector-google-sheets", "cargo", "0.5.0", "new_append_rows_step", "step_type", "connection_name", "appended"},
	} {
		contents, err := os.ReadFile(testCase.path)
		require.NoError(t, err)
		var document map[string]any
		require.NoError(t, json.Unmarshal(contents, &document))
		require.NoError(t, compiledSchema.Validate(document))
		require.Equal(t, "google-sheets-fixture", document["connectorId"])
		require.Equal(t, "connectors/google/sheets/go/v0.1.0", document["releaseTag"])
		require.Equal(t, map[string]any{"ecosystem": testCase.ecosystem, "name": testCase.name, "version": testCase.version}, document["package"])
		factories := document["factories"].([]any)
		require.Len(t, factories, 1)
		factory := factories[0].(map[string]any)
		require.Equal(t, testCase.factory, factory["name"])
		require.Equal(t, "appendRows", factory["operationId"])
		fields := factory["fields"].(map[string]any)
		require.Equal(t, testCase.stepType, fields["stepType"])
		require.Equal(t, testCase.connectionName, fields["connectionName"])
		require.NotContains(t, fields, "configurationUI")
		require.NotContains(t, fields, "progressStream")
		require.NotContains(t, fields, "textStream")
		branches := factory["branches"].([]any)
		require.Equal(t, testCase.branchField, branches[0].(map[string]any)["field"])
		require.Equal(t, true, branches[2].(map[string]any)["optional"])
		require.NoError(t, os.WriteFile(testCase.path, []byte("stale"), 0o600))
		require.ErrorContains(t, generate([]string{"--check", manifestPath}), "generated file is stale")
		require.NoError(t, generate([]string{manifestPath}))
	}
	pythonOnly := strings.Replace(manifestSource, "python: {version: v0.2.0, package: dex-connector-custom-sheets, operations: [appendRows]", "python: {version: v0.2.0, package: dex-connector-custom-sheets, operations: []", 1)
	require.NoError(t, os.WriteFile(manifestPath, []byte(pythonOnly), 0o600))
	require.ErrorContains(t, generate([]string{"--check", manifestPath}), "generated file is stale")
	require.NoError(t, generate([]string{manifestPath}))
	pythonManifest, err := os.ReadFile(filepath.Join(connectorDirectory, "python", "src", "dex_connectors", "google_sheets", "dex-connector.json"))
	require.NoError(t, err)
	require.Contains(t, string(pythonManifest), `"factories": []`)
	require.NoError(t, generate([]string{"--check", manifestPath}))
	for _, language := range []string{"java", "rust"} {
		var declaration string
		for _, line := range strings.Split(languages, "\n") {
			if strings.HasPrefix(strings.TrimSpace(line), language+":") {
				declaration = "  languages:\n" + line + "\n"
			}
		}
		standalone := strings.Replace(manifestSource, languages, declaration, 1)
		require.NoError(t, os.WriteFile(manifestPath, []byte(standalone), 0o600))
		require.NoError(t, generate([]string{manifestPath}))
		require.NoError(t, generate([]string{"--check", manifestPath}))
		path := filepath.Join(connectorDirectory, language, "dex-connector.json")
		if language == "java" {
			path = filepath.Join(javaConnectorManifestDirectory(connectorDirectory, "connectors/google/sheets"), "dex-connector.json")
		}
		require.FileExists(t, path)
	}
	manifestSource = strings.Replace(manifestSource, languages, "", 1)
	require.NoError(t, os.WriteFile(manifestPath, []byte(manifestSource), 0o600))
	require.ErrorContains(t, generate([]string{"--check", manifestPath}), "generated language package manifest is stale")
	require.NoError(t, generate([]string{manifestPath}))
	require.NoError(t, generate([]string{"--check", manifestPath}))
	require.NoFileExists(t, filepath.Join(connectorDirectory, "java", "src", "main", "resources", "META-INF", "dex-connectors", "google", "sheets", "dex-connector.json"))
	require.NoFileExists(t, filepath.Join(connectorDirectory, "rust", "dex-connector.json"))
	manifestSource = strings.Replace(manifestSource, "spec:\n", "spec:\n"+languages, 1)
	manifestSource = strings.Replace(manifestSource, "id: appended", "id: annotations", 1)
	require.NoError(t, os.WriteFile(manifestPath, []byte(manifestSource), 0o600))
	require.ErrorContains(t, generate([]string{manifestPath}), `factory maps more than one field to "annotations"`)
}

func TestGeneratedTypeScriptManifestDescribesTriggerBindingFactories(t *testing.T) {
	repositoryRoot := t.TempDir()
	connectorDirectory := filepath.Join(repositoryRoot, "connectors", "google", "sheets")
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "typescript"), 0o755))
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "go"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, "catalog.yaml"), []byte("connectors: []\n"), 0o600))
	fixture, err := os.ReadFile(filepath.Join("..", "..", "schema", "testdata", "google-oauth.yaml"))
	require.NoError(t, err)
	manifestSource := strings.Replace(string(fixture), "spec:\n", "spec:\n  languages:\n    typescript: {version: v0.3.0, operations: [appendRows], triggers: [rowChanged]}\n", 1)
	manifestSource = strings.Replace(manifestSource, "  operations:\n", "  triggers:\n    - {name: rowChanged, goName: RowChanged, eventType: RowChangedEvent, configurationType: RowChangedConfiguration, description: Receive a changed row.}\n  operations:\n", 1)
	manifestPath := filepath.Join(connectorDirectory, "connector.yaml")
	require.NoError(t, os.WriteFile(manifestPath, []byte(manifestSource), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "go", "go.mod"), []byte("module example.com/sheets\n\ngo 1.24\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "typescript", "package.json"), []byte(`{"name":"@superdurable/connector-google-sheets","version":"0.3.0"}`), 0o600))
	require.NoError(t, generate([]string{manifestPath}))
	require.NoError(t, generate([]string{"--check", manifestPath}))
	contents, err := os.ReadFile(filepath.Join(connectorDirectory, "typescript", "dex-connector.json"))
	require.NoError(t, err)
	var document map[string]any
	require.NoError(t, json.Unmarshal(contents, &document))
	require.NoError(t, compileJSONSchemaFile(t, filepath.Join("..", "..", "schema", "dex-connector.schema.json")).Validate(document))
	factories := document["factories"].([]any)
	require.Len(t, factories, 2)
	require.Equal(t, "appendRows", factories[0].(map[string]any)["operationId"])
	require.Equal(t, map[string]any{
		"name": "defineRowChangedTriggerBinding", "kind": "trigger", "triggerName": "rowChanged",
		"fields": map[string]any{"connectionName": "connectionName", "bindingName": "bindingName", "configurationUI": "configurationUI"},
	}, factories[1])
	unknownTrigger := strings.Replace(manifestSource, "triggers: [rowChanged]}", "triggers: [rowChanged, rowRemoved]}", 1)
	require.NoError(t, os.WriteFile(manifestPath, []byte(unknownTrigger), 0o600))
	require.ErrorContains(t, generate([]string{manifestPath}), "spec.languages.typescript.triggers names unknown rowRemoved")
}

func TestGeneratedPythonManifestDescribesTriggerBindingFactories(t *testing.T) {
	repositoryRoot := t.TempDir()
	connectorDirectory := filepath.Join(repositoryRoot, "connectors", "google", "sheets")
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "python"), 0o755))
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "go"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, "catalog.yaml"), []byte("connectors: []\n"), 0o600))
	fixture, err := os.ReadFile(filepath.Join("..", "..", "schema", "testdata", "google-oauth.yaml"))
	require.NoError(t, err)
	manifestSource := strings.Replace(string(fixture), "spec:\n", "spec:\n  languages:\n    python: {version: v0.2.0, operations: [appendRows], triggers: [rowChanged]}\n", 1)
	manifestSource = strings.Replace(manifestSource, "  operations:\n", "  triggers:\n    - {name: rowChanged, goName: RowChanged, eventType: RowChangedEvent, configurationType: RowChangedConfiguration, description: Receive a changed row.}\n  operations:\n", 1)
	manifestPath := filepath.Join(connectorDirectory, "connector.yaml")
	require.NoError(t, os.WriteFile(manifestPath, []byte(manifestSource), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "go", "go.mod"), []byte("module example.com/sheets\n\ngo 1.24\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "python", "pyproject.toml"), []byte("[project]\nname = \"dex-connector-google-sheets\"\nversion = \"0.2.0\"\n"), 0o600))
	require.NoError(t, generate([]string{manifestPath}))
	require.NoError(t, generate([]string{"--check", manifestPath}))
	contents, err := os.ReadFile(filepath.Join(connectorDirectory, "python", "src", "dex_connectors", "google_sheets", "dex-connector.json"))
	require.NoError(t, err)
	var document map[string]any
	require.NoError(t, json.Unmarshal(contents, &document))
	require.NoError(t, compileJSONSchemaFile(t, filepath.Join("..", "..", "schema", "dex-connector.schema.json")).Validate(document))
	factories := document["factories"].([]any)
	require.Len(t, factories, 2)
	require.Equal(t, "new_append_rows_step", factories[0].(map[string]any)["name"])
	require.Equal(t, map[string]any{
		"name": "define_row_changed_trigger_binding", "kind": "trigger", "triggerName": "rowChanged",
		"fields": map[string]any{"connectionName": "connection_name", "bindingName": "binding_name", "configurationUI": "configuration_ui"},
	}, factories[1])
	unknownTrigger := strings.Replace(manifestSource, "triggers: [rowChanged]}", "triggers: [rowChanged, rowRemoved]}", 1)
	require.NoError(t, os.WriteFile(manifestPath, []byte(unknownTrigger), 0o600))
	require.ErrorContains(t, generate([]string{manifestPath}), "spec.languages.python.triggers names unknown rowRemoved")
}

func TestPythonTriggerBindingFactoryNameUsesOperationSnakeCase(t *testing.T) {
	for triggerName, want := range map[string]string{
		"envelopeEventReceived":  "define_envelope_event_received_trigger_binding",
		"checkoutSessionUpdated": "define_checkout_session_updated_trigger_binding",
		"issueURLChanged":        "define_issue_url_changed_trigger_binding",
	} {
		require.Equal(t, want, pythonTriggerBindingFactoryName(triggerName))
	}
}

func TestGeneratedLanguageManifestCarriesInputSchemaAndAgentReview(t *testing.T) {
	manifestPath, packageManifestPath := copyTypeScriptGoldenConnector(t)
	require.NoError(t, generate([]string{manifestPath}))
	factory := generatedFactory(t, packageManifestPath, "getItem")
	require.Equal(t, "GetItemInput", factory["inputType"])
	require.NotContains(t, factory, "agent", "an unreviewed operation is not offered to agents")
	inputSchema := factory["inputSchema"].(map[string]any)
	require.Equal(t, "object", inputSchema["type"])
	require.Contains(t, inputSchema["properties"], "id")
	operationDescription := factory["description"]
	require.NotEmpty(t, operationDescription, "the description falls back to the operation description")

	source, err := os.ReadFile(manifestPath)
	require.NoError(t, err)
	reviewed := strings.Replace(string(source), "      inputType: GetItemInput\n", "      inputType: GetItemInput\n      agent: {exposed: true, approval: recommended, branches: {notFound: rejected}, description: Read one <item>.}\n", 1)
	require.NotEqual(t, string(source), reviewed)
	require.ErrorContains(t, generateWithManifest(t, manifestPath, strings.Replace(reviewed, "exposed: true,", "exposed: true, retry: safe,", 1)), "agent.retry is only for mutations")
	require.ErrorContains(t, generateWithManifest(t, manifestPath, strings.Replace(reviewed, "{notFound: rejected}", "{notFuond: rejected}", 1)), "agent.branches.notFuond is not a branch of the operation")
	require.NoError(t, os.WriteFile(manifestPath, []byte(reviewed), 0o600))
	require.ErrorContains(t, generate([]string{"--check", manifestPath}), "generated file is stale", "drift in the agent block fails the check")
	require.NoError(t, generate([]string{manifestPath}))
	require.NoError(t, generate([]string{"--check", manifestPath}))
	factory = generatedFactory(t, packageManifestPath, "getItem")
	require.Equal(t, map[string]any{"exposed": true, "approval": "recommended", "branches": map[string]any{"notFound": "rejected"}}, factory["agent"])
	require.Equal(t, "Read one <item>.", factory["description"])
	contents, err := os.ReadFile(packageManifestPath)
	require.NoError(t, err)
	require.Contains(t, string(contents), "<item>", "descriptions keep their characters")

	declined := strings.Replace(string(source), "      inputType: GetItemInput\n", "      inputType: GetItemInput\n      agent: {exposed: false}\n", 1)
	require.NoError(t, os.WriteFile(manifestPath, []byte(declined), 0o600))
	require.NoError(t, generate([]string{manifestPath}))
	factory = generatedFactory(t, packageManifestPath, "getItem")
	require.Equal(t, map[string]any{"exposed": false}, factory["agent"])
	require.Equal(t, operationDescription, factory["description"])
}

func TestGeneratedLanguageManifestRejectsInputModelThatGoLacks(t *testing.T) {
	manifestPath, _ := copyTypeScriptGoldenConnector(t)
	source, err := os.ReadFile(manifestPath)
	require.NoError(t, err)
	renamed := strings.Replace(string(source), "inputType: GetItemInput", "inputType: MissingInput", 1)
	require.NotEqual(t, string(source), renamed)
	require.NoError(t, os.WriteFile(manifestPath, []byte(renamed), 0o600))
	require.ErrorContains(t, generate([]string{manifestPath}), "MissingInput")
}

func TestDexConnectorOperationAgentCarriesRetry(t *testing.T) {
	exposed, declined := true, false
	operation := schema.Operation{Kind: "mutation", Agent: &schema.OperationAgent{Exposed: &exposed, Retry: schema.OperationAgentRetrySafe, Branches: map[string]string{"lost": "unknown"}}}
	require.Equal(t, &dexConnectorAgent{Exposed: true, Retry: "safe", Branches: map[string]string{"lost": "unknown"}}, dexConnectorOperationAgent(operation, false))
	require.Equal(t, &dexConnectorAgent{Exposed: true, Retry: "safe", RepeatOnUnknown: "safe", Branches: map[string]string{"lost": "unknown"}}, dexConnectorOperationAgent(operation, true))

	limited := schema.Operation{Kind: "mutation", Agent: &schema.OperationAgent{Exposed: &exposed}}
	require.Equal(t, &dexConnectorAgent{Exposed: true}, dexConnectorOperationAgent(limited, false), "a module before sdkgo v0.37.0 publishes no tier")
	require.Equal(t, &dexConnectorAgent{Exposed: true, RepeatOnUnknown: "limited", MaxSends: 3}, dexConnectorOperationAgent(limited, true),
		"retry stays absent: Dex agent hosts reject any retry value other than safe")
	limited.Execution.MaxSends = 5
	require.Equal(t, &dexConnectorAgent{Exposed: true, RepeatOnUnknown: "limited", MaxSends: 5}, dexConnectorOperationAgent(limited, true))

	explicitSafe := schema.Operation{Kind: "mutation", Execution: schema.Execution{RepeatOnUnknown: "safe"}, Agent: &schema.OperationAgent{Exposed: &exposed}}
	require.Equal(t, &dexConnectorAgent{Exposed: true, Retry: "safe"}, dexConnectorOperationAgent(explicitSafe, false))
	unsafe := schema.Operation{Kind: "mutation", Execution: schema.Execution{RepeatOnUnknown: "unsafe"}, Agent: &schema.OperationAgent{Exposed: &exposed}}
	require.Equal(t, &dexConnectorAgent{Exposed: true, RepeatOnUnknown: "unsafe"}, dexConnectorOperationAgent(unsafe, true))

	query := schema.Operation{Kind: "query", Agent: &schema.OperationAgent{Exposed: &exposed}}
	require.Equal(t, &dexConnectorAgent{Exposed: true}, dexConnectorOperationAgent(query, true), "a Query carries neither retry nor a tier")
	declinedMutation := schema.Operation{Kind: "mutation", Agent: &schema.OperationAgent{Exposed: &declined}}
	require.Equal(t, &dexConnectorAgent{Exposed: false}, dexConnectorOperationAgent(declinedMutation, true))
}

func generateWithManifest(t *testing.T, manifestPath, source string) error {
	t.Helper()
	require.NoError(t, os.WriteFile(manifestPath, []byte(source), 0o600))
	return generate([]string{manifestPath})
}

func copyTypeScriptGoldenConnector(t *testing.T) (string, string) {
	t.Helper()
	repository := t.TempDir()
	require.NoError(t, os.CopyFS(repository, os.DirFS(filepath.Join("testdata", "typescript-golden"))))
	connectorDirectory := filepath.Join(repository, "connectors", "hackernews")
	return filepath.Join(connectorDirectory, "connector.yaml"), filepath.Join(connectorDirectory, "typescript", "dex-connector.json")
}

func generatedFactory(t *testing.T, packageManifestPath, operationID string) map[string]any {
	t.Helper()
	contents, err := os.ReadFile(packageManifestPath)
	require.NoError(t, err)
	var document struct {
		Factories []map[string]any `json:"factories"`
	}
	require.NoError(t, json.Unmarshal(contents, &document))
	for _, factory := range document.Factories {
		if factory["operationId"] == operationID {
			return factory
		}
	}
	require.FailNow(t, "operation is missing", operationID)
	return nil
}

func TestNativeRefreshAuthorizationLifecycle(t *testing.T) {
	repositoryRoot := t.TempDir()
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, "catalog.yaml"), []byte("connectors: []\n"), 0o600))
	const fixtureDirectory = "connectors/acme/directory"
	writeConnectorFixture(t, repositoryRoot, fixtureDirectory, "example.com/directory/go")
	manifestPath := filepath.Join(repositoryRoot, fixtureDirectory, "connector.yaml")
	manifest, err := schema.Decode(strings.NewReader(readFixtureManifest(t)))
	require.NoError(t, err)
	manifest.Spec.Languages = &schema.Languages{
		Java: &schema.LanguagePackage{Version: "v0.1.0", Operations: []string{"appendRows"}},
		Rust: &schema.LanguagePackage{Version: "v0.1.0", Operations: []string{"appendRows"}},
	}
	manifest.Spec.Auth = schema.Auth{}
	require.NoError(t, json.Unmarshal([]byte(`{"type":"apiKey","refreshable":true,"guide":{"startURL":"https://example.org/setup"},"clientCredentials":{"tokenEndpoint":"https://example.org/token","tokenEndpointAuthMethod":"client_secret_post","tokenExchangeTimeout":"8s","scopes":["directory:read"]}}`), &manifest.Spec.Auth))
	goPackage := newConnectorGoPackage(manifestPath)
	files, err := generatedLanguageManifestFiles(manifestPath, manifest, goPackage)
	require.NoError(t, err)
	directory := filepath.Dir(manifestPath)
	javaPath := filepath.Join(javaConnectorManifestDirectory(directory, fixtureDirectory), "refresh-authorization.json")
	rustPath := filepath.Join(directory, "rust", "src", "generated_refresh_authorization.json")
	require.NotEmpty(t, files[javaPath])
	require.Equal(t, files[javaPath], files[rustPath])
	var authorization map[string]any
	require.NoError(t, json.Unmarshal(files[rustPath], &authorization))
	require.NotContains(t, authorization, "guide")
	grant := authorization["clientCredentials"].(map[string]any)
	require.Equal(t, "client_secret_post", grant["tokenEndpointAuthMethod"])
	require.Equal(t, "8s", grant["tokenExchangeTimeout"])
	require.Equal(t, []any{"directory:read"}, grant["scopes"])

	require.NoError(t, writeGeneratedFiles(files))
	manifest.Spec.Auth.ClientCredentials = nil
	files, err = generatedLanguageManifestFiles(manifestPath, manifest, goPackage)
	require.NoError(t, err)
	require.NotContains(t, files, javaPath)
	require.NotContains(t, files, rustPath)
	stale, err := staleLanguageManifestFiles(manifestPath, files)
	require.NoError(t, err)
	require.Contains(t, stale, javaPath)
	require.Contains(t, stale, rustPath)
}

func TestGenerateNativeTriggerBindingFactories(t *testing.T) {
	root := t.TempDir()
	directory := filepath.Join(root, "connectors", "google", "sheets")
	for _, subdirectory := range []string{"go", "java", "rust"} {
		require.NoError(t, os.MkdirAll(filepath.Join(directory, subdirectory), 0o755))
	}
	require.NoError(t, os.WriteFile(filepath.Join(root, "catalog.yaml"), []byte("connectors: []\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(directory, "go", "go.mod"), []byte("module example.com/sheets\n\ngo 1.24\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(directory, "java", "gradle.properties"),
		[]byte("group=io.superdurable\nartifactId=dex-connector-google-sheets\nversion=0.1.0\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(directory, "rust", "Cargo.toml"),
		[]byte("[package]\nname=\"dex-connector-google-sheets\"\nversion=\"0.1.0\"\n"), 0o600))
	fixture, err := os.ReadFile(filepath.Join("..", "..", "schema", "testdata", "google-oauth.yaml"))
	require.NoError(t, err)
	manifest := strings.Replace(string(fixture), "spec:\n", `spec:
  languages:
    java: {version: v0.1.0, operations: [], triggers: [rowChanged]}
    rust: {version: v0.1.0, operations: [], triggers: [rowURLChanged]}
  triggers:
    - {name: rowChanged, goName: RowChanged, eventType: RowEvent, configurationType: RowConfiguration, description: 'Observe "name" changes.'}
    - {name: rowURLChanged, goName: RowURLChanged, eventType: URLEvent, configurationType: URLConfiguration, description: 'Watch "# markers.'}
`, 1)
	path := filepath.Join(directory, "connector.yaml")
	require.NoError(t, os.WriteFile(path, []byte(manifest), 0o600))
	require.NoError(t, generate([]string{path}))
	require.NoError(t, generate([]string{"--check", path}))

	java := filepath.Join(directory, "java", "src", "main", "java", "io", "superdurable", "dexconnectors", "googlesheetsfixture", "GeneratedTriggerBindings.java")
	rust := filepath.Join(directory, "rust", "src", "generated_trigger_bindings.rs")
	for _, check := range []struct {
		source, factory, literal, excluded string
	}{
		{java, "defineRowChangedTriggerBinding(", `"Observe \"name\" changes."`, "rowURLChanged"},
		{rust, "define_row_url_changed_trigger_binding(", `r##"Watch "# markers."##`, "RowChangedTrigger"},
	} {
		contents, err := os.ReadFile(check.source)
		require.NoError(t, err)
		require.Contains(t, string(contents), check.factory)
		require.Contains(t, string(contents), check.literal)
		require.NotContains(t, string(contents), check.excluded)
	}
	require.NoError(t, os.WriteFile(java, []byte("stale"), 0o600))
	require.ErrorContains(t, generate([]string{"--check", path}), "generated file is stale")
	require.NoError(t, generate([]string{path}))
	// Raw Rust literals cannot retain carriage returns or delimiters longer than 255 hashes.
	for _, probe := range []struct{ yaml, escaped string }{
		{`"line one\r\nline two"`, "\"line one\\r\nline two\""},
		{"'quote \"" + strings.Repeat("#", 256) + "'", `"quote \"` + strings.Repeat("#", 256) + `"`},
	} {
		withDescription := strings.Replace(manifest, `'Watch "# markers.'`, probe.yaml, 1)
		require.NoError(t, os.WriteFile(path, []byte(withDescription), 0o600))
		require.NoError(t, generate([]string{"--lang", "rust", path}))
		contents, err := os.ReadFile(rust)
		require.NoError(t, err)
		require.Contains(t, string(contents), probe.escaped)
	}
	colliding := strings.Replace(manifest, "  triggers:\n", "  triggers:\n    - {name: rowUrlChanged, goName: RowUrlChanged, eventType: RowEvent, configurationType: RowConfiguration, description: Receive another change.}\n", 1)
	colliding = strings.Replace(colliding, "triggers: [rowURLChanged]", "triggers: [rowURLChanged, rowUrlChanged]", 1)
	require.NoError(t, os.WriteFile(path, []byte(colliding), 0o600))
	require.ErrorContains(t, generate([]string{path}), "same factory define_row_url_changed_trigger_binding")
	manifest = strings.Replace(manifest, "triggers: [rowChanged]", "triggers: []", 1)
	require.NoError(t, os.WriteFile(path, []byte(manifest), 0o600))
	require.Error(t, generate([]string{"--check", path}))
	require.NoError(t, generate([]string{path}))
	require.NoFileExists(t, java)
	require.FileExists(t, rust)

	manifest = strings.Replace(manifest, "triggers: [rowURLChanged]", "triggers: []", 1)
	require.NoError(t, os.WriteFile(path, []byte(manifest), 0o600))
	require.NoError(t, generate([]string{path}))
	require.NoFileExists(t, rust)
	require.NoError(t, generate([]string{"--check", path}))
}
