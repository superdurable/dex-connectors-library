// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/schema"
	"gopkg.in/yaml.v3"
)

func TestValidateConnectorDirectoryAllowsAnyDepth(t *testing.T) {
	for _, directory := range []string{
		"connectors/github",
		"connectors/google/gmail",
		"connectors/google/gcp/cloudsql",
		"connectors/company/platform/product/service/resource",
	} {
		require.NoError(t, validateConnectorDirectory(directory))
	}
	for _, directory := range []string{"connectors", "connectors/../outside", "/connectors/github", `connectors\github`} {
		require.Error(t, validateConnectorDirectory(directory))
	}
}

func TestConnectorVersionTransitions(t *testing.T) {
	testCases := []struct {
		baseline string
		target   string
		pending  bool
		hasError bool
	}{
		{target: "v0.1.0", pending: true},
		{target: "v0.21.0", pending: true},
		{baseline: "v0.7.0", target: "v0.7.0"},
		{baseline: "v0.7.0", target: "v0.7.1", pending: true},
		{baseline: "v0.7.0", target: "v0.8.0", pending: true},
		{baseline: "v0.7.4", target: "v1.0.0", pending: true},
		{baseline: "v0.1.0", target: "v0.21.0", pending: true},
		{baseline: "v0.7.0", target: "v0.6.0", hasError: true},
		{baseline: "v0.7.0", target: "0.8.0", hasError: true},
	}
	for _, testCase := range testCases {
		pending, err := validateConnectorVersionTransition(testCase.baseline, testCase.target)
		if testCase.hasError {
			require.Error(t, err)
			continue
		}
		require.NoError(t, err)
		require.Equal(t, testCase.pending, pending)
	}
}

func TestLanguageReleaseMatrixUsesIndependentVersions(t *testing.T) {
	repositoryRoot := t.TempDir()
	directory := "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/connectors/acme/chat")
	manifestPath := filepath.Join(repositoryRoot, directory, "connector.yaml")
	replaceInFile(t, manifestPath, "spec:\n", "spec:\n  languages:\n    python: {version: v0.1.0, operations: [appendRows], triggers: []}\n    typescript: {version: v0.1.0, operations: [appendRows], triggers: []}\n")
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "python"), 0o755))
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "typescript"), 0o755))
	pythonPackage := filepath.Join(repositoryRoot, directory, "python", "pyproject.toml")
	typeScriptPackage := filepath.Join(repositoryRoot, directory, "typescript", "package.json")
	require.NoError(t, os.WriteFile(pythonPackage, []byte("[project]\nname = \"dex-connector-acme-chat\"\nversion = \"0.1.0\"\n"), 0o600))
	require.NoError(t, os.WriteFile(typeScriptPackage, []byte(`{"name":"@superdurable/connector-acme-chat","version":"0.1.0"}`), 0o600))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - connectors/acme/chat\n"), 0o600))
	initializeConnectorReleaseRepository(t, repositoryRoot, directory+"/v0.1.0")
	for _, language := range []string{"python", "typescript"} {
		command := exec.Command("git", "tag", directory+"/"+language+"/v0.1.0")
		command.Dir = repositoryRoot
		output, err := command.CombinedOutput()
		require.NoError(t, err, "%s", output)
	}
	replaceInFile(t, manifestPath, "python: {version: v0.1.0, operations: [appendRows], triggers: []}", "python: {version: v0.2.0, operations: [appendRows], triggers: []}")
	replaceInFile(t, pythonPackage, "0.1.0", "0.2.0")
	outputPath := filepath.Join(t.TempDir(), "output")
	require.NoError(t, releaseMatrixCommand([]string{"--catalog", catalogPath, "--github-output", outputPath}))
	output, err := os.ReadFile(outputPath)
	require.NoError(t, err)
	var languageMatrix connectorReleaseMatrix
	for _, line := range strings.Split(string(output), "\n") {
		if strings.HasPrefix(line, "language_matrix=") {
			require.NoError(t, json.Unmarshal([]byte(strings.TrimPrefix(line, "language_matrix=")), &languageMatrix))
		}
	}
	require.Equal(t, []connectorReleaseMatrixItem{{
		Directory: directory, ManifestPath: directory + "/connector.yaml", TagPrefix: directory + "/python/",
		Version: "v0.2.0", DisplayName: "Google Sheets Fixture", Language: "python", Package: "dex-connector-acme-chat",
	}}, languageMatrix.Include)
	replaceInFile(t, manifestPath, "typescript: {version: v0.1.0, operations: [appendRows], triggers: []}", "typescript: {version: v0.2.0, operations: [appendRows], triggers: []}")
	replaceInFile(t, typeScriptPackage, "0.1.0", "0.2.0")
	require.NoError(t, releaseMatrixCommand([]string{"--catalog", catalogPath, "--github-output", outputPath}))
	output, err = os.ReadFile(outputPath)
	require.NoError(t, err)
	for _, line := range strings.Split(string(output), "\n") {
		if strings.HasPrefix(line, "language_matrix=") {
			require.NoError(t, json.Unmarshal([]byte(strings.TrimPrefix(line, "language_matrix=")), &languageMatrix))
		}
	}
	require.Len(t, languageMatrix.Include, 2)
	require.Equal(t, "typescript", languageMatrix.Include[1].Language)
	require.Equal(t, "@superdurable/connector-acme-chat", languageMatrix.Include[1].Package)
}

func TestJavaAndRustFirstReleasesJoinTheLanguageMatrixAndCatalog(t *testing.T) {
	repositoryRoot := t.TempDir()
	directory := "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/connectors/acme/chat")
	manifestPath := filepath.Join(repositoryRoot, directory, "connector.yaml")
	replaceInFile(t, manifestPath, "spec:\n", "spec:\n  languages:\n    java: {version: v0.1.0, operations: [appendRows], triggers: []}\n    rust: {version: v0.1.0, operations: [], triggers: []}\n")
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "java"), 0o755))
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "rust"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, directory, "java", "gradle.properties"),
		[]byte("group=io.superdurable\nartifactId=dex-connector-acme-chat\nversion=0.1.0\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, directory, "rust", "Cargo.toml"),
		[]byte("[package]\nname = \"dex-connector-acme-chat\"\nversion = \"0.1.0\"\n"), 0o600))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - connectors/acme/chat\n"), 0o600))
	initializeConnectorReleaseRepository(t, repositoryRoot, directory+"/go/v0.1.0")
	outputPath := filepath.Join(t.TempDir(), "output")
	require.NoError(t, releaseMatrixCommand([]string{"--catalog", catalogPath, "--github-output", outputPath}))
	output, err := os.ReadFile(outputPath)
	require.NoError(t, err)
	var languageMatrix connectorReleaseMatrix
	for _, line := range strings.Split(string(output), "\n") {
		if strings.HasPrefix(line, "language_matrix=") {
			require.NoError(t, json.Unmarshal([]byte(strings.TrimPrefix(line, "language_matrix=")), &languageMatrix))
		}
	}
	require.Equal(t, []connectorReleaseMatrixItem{
		{Directory: directory, ManifestPath: directory + "/connector.yaml", TagPrefix: directory + "/java/",
			Version: "v0.1.0", DisplayName: "Google Sheets Fixture", Language: "java", Package: "io.superdurable:dex-connector-acme-chat"},
		{Directory: directory, ManifestPath: directory + "/connector.yaml", TagPrefix: directory + "/rust/",
			Version: "v0.1.0", DisplayName: "Google Sheets Fixture", Language: "rust", Package: "dex-connector-acme-chat"},
	}, languageMatrix.Include)

	tagConnectorRelease(t, repositoryRoot, directory+"/java/v0.1.0")
	tagConnectorRelease(t, repositoryRoot, directory+"/rust/v0.1.0")
	outputDirectory := t.TempDir()
	jsonPath := filepath.Join(outputDirectory, "catalog.json")
	completedTagsPath := filepath.Join(outputDirectory, "completed-tags")
	require.NoError(t, os.WriteFile(completedTagsPath, []byte(directory+"/java/v0.1.0\n"+directory+"/rust/v0.1.0\n"), 0o600))
	require.NoError(t, catalogCommand([]string{"--catalog", catalogPath, "--output", filepath.Join(outputDirectory, "catalog.yaml"),
		"--json-output", jsonPath, "--completed-language-tags", completedTagsPath}))
	contents, err := os.ReadFile(jsonPath)
	require.NoError(t, err)
	var document struct {
		Connectors []struct {
			Languages        map[string]string `json:"languages"`
			LanguagePackages map[string]string `json:"languagePackages"`
			Operations       []struct {
				Languages []string `json:"languages"`
			} `json:"operations"`
		} `json:"connectors"`
	}
	require.NoError(t, json.Unmarshal(contents, &document))
	require.Equal(t, map[string]string{"go": "v0.1.0", "java": "v0.1.0", "rust": "v0.1.0"}, document.Connectors[0].Languages)
	require.Equal(t, map[string]string{"java": "io.superdurable:dex-connector-acme-chat", "rust": "dex-connector-acme-chat"},
		document.Connectors[0].LanguagePackages)
	require.Equal(t, []string{"go", "java"}, document.Connectors[0].Operations[0].Languages,
		"a capability lists only the languages whose package implements it")
}

func TestScheduledReleaseMatrixIncludesPendingGoAndTaggedLanguages(t *testing.T) {
	repositoryRoot := t.TempDir()
	directory := "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/connectors/acme/chat")
	manifestPath := filepath.Join(repositoryRoot, directory, "connector.yaml")
	replaceInFile(t, manifestPath, "spec:\n", "spec:\n  languages:\n    python: {version: v0.1.0, operations: [appendRows], triggers: []}\n")
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "python"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, directory, "python", "pyproject.toml"),
		[]byte("[project]\nname = \"dex-connector-acme-chat\"\nversion = \"0.1.0\"\n"), 0o600))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - connectors/acme/chat\n"), 0o600))
	initializeConnectorReleaseRepository(t, repositoryRoot, directory+"/go/v0.1.0")
	command := exec.Command("git", "tag", directory+"/python/v0.1.0")
	command.Dir = repositoryRoot
	output, err := command.CombinedOutput()
	require.NoError(t, err, "%s", output)
	githubOutput := filepath.Join(t.TempDir(), "output")
	require.NoError(t, releaseMatrixCommand([]string{"--catalog", catalogPath, "--include-published-languages", "--github-output", githubOutput}))
	require.Empty(t, readReleaseMatrixOutput(t, githubOutput).Include)
	contents, err := os.ReadFile(githubOutput)
	require.NoError(t, err)
	require.Contains(t, string(contents), `"tag_prefix":"connectors/acme/chat/python/"`)
	replaceInFile(t, manifestPath, "version: v0.1.0", "version: v0.2.0")
	require.NoError(t, releaseMatrixCommand([]string{"--catalog", catalogPath, "--include-published-languages", "--github-output", githubOutput}))
	require.Len(t, readReleaseMatrixOutput(t, githubOutput).Include, 1)
}

func TestCatalogSourceRejectsUnregisteredManifest(t *testing.T) {
	repositoryRoot := t.TempDir()
	writeConnectorFixture(t, repositoryRoot, "connectors/company/product", "example.com/connectors/company/product")
	writeConnectorFixture(t, repositoryRoot, "connectors/company/platform/deep/service", "example.com/connectors/company/platform/deep/service")
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/company/product
`), 0o600))
	_, err := loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "not registered")
}

func TestCatalogSourceRejectsSymlinkedDirectory(t *testing.T) {
	repositoryRoot := t.TempDir()
	writeConnectorFixture(t, repositoryRoot, "actual/example", "example.com/connectors/company/example")
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, "connectors", "company"), 0o755))
	require.NoError(t, os.Symlink(filepath.Join(repositoryRoot, "actual", "example"), filepath.Join(repositoryRoot, "connectors", "company", "example")))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/company/example
`), 0o600))
	_, err := loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "cannot contain symlinks")
}

func TestPythonPackageSymlinkCheckCoversOnlyTheConnectorPythonDirectory(t *testing.T) {
	repositoryRoot := t.TempDir()
	// The company directory is named python; only connectors/python/example/python is a Python package.
	connectorDirectory := filepath.Join(repositoryRoot, "connectors", "python", "example")
	for _, directory := range []string{"python/src", "rust/src", "python/.venv/bin"} {
		require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, directory), 0o755))
	}
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "table.json"), []byte("[]"), 0o600))
	require.NoError(t, os.Symlink("../../table.json", filepath.Join(connectorDirectory, "rust", "src", "table.json")))
	require.NoError(t, os.Symlink("/usr/bin/python3", filepath.Join(connectorDirectory, "python", ".venv", "bin", "python")))
	require.NoError(t, rejectPythonPackageSymlinks(repositoryRoot, "connectors/python/example"))
	require.NoError(t, rejectPythonPackageSymlinks(repositoryRoot, "connectors/python/missing"))

	// Dot directories below src are packaged, so only python/ root caches are skipped.
	hiddenResource := filepath.Join(connectorDirectory, "python", "src", ".custom", "asset.json")
	require.NoError(t, os.MkdirAll(filepath.Dir(hiddenResource), 0o755))
	require.NoError(t, os.Symlink("../../../table.json", hiddenResource))
	require.ErrorContains(t, rejectPythonPackageSymlinks(repositoryRoot, "connectors/python/example"), "connector Python package cannot contain symlinks")
	require.NoError(t, os.Remove(hiddenResource))

	require.NoError(t, syscall.Mkfifo(hiddenResource, 0o644))
	require.ErrorContains(t, rejectPythonPackageSymlinks(repositoryRoot, "connectors/python/example"), "must be regular files")
	require.NoError(t, os.Remove(hiddenResource))

	require.NoError(t, os.Symlink("../../table.json", filepath.Join(connectorDirectory, "python", "src", "table.json")))
	require.ErrorContains(t, rejectPythonPackageSymlinks(repositoryRoot, "connectors/python/example"), "connector Python package cannot contain symlinks")

	linkedConnector := filepath.Join(repositoryRoot, "connectors", "linked")
	require.NoError(t, os.MkdirAll(linkedConnector, 0o755))
	require.NoError(t, os.Symlink(filepath.Join(connectorDirectory, "rust"), filepath.Join(linkedConnector, "python")))
	require.ErrorContains(t, rejectPythonPackageSymlinks(repositoryRoot, "connectors/linked"), "cannot contain symlinks")
}

func TestConnectorDiscoveryIgnoresManifestsInLocalToolDirectories(t *testing.T) {
	repositoryRoot := t.TempDir()
	connectorDirectory := filepath.Join(repositoryRoot, "connectors", "example")
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "python", ".venv", "local"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "connector.yaml"), nil, 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "python", ".venv", "local", "connector.yaml"), nil, 0o600))
	registered := map[string]bool{"connectors/example": true}
	require.NoError(t, validateDiscoveredConnectorDirectories(repositoryRoot, registered))

	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "nested"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "nested", "connector.yaml"), nil, 0o600))
	require.ErrorContains(t, validateDiscoveredConnectorDirectories(repositoryRoot, registered), "connector manifest is not registered: connectors/example/nested")
}

func TestCatalogSourceRejectsMissingDuplicateAndUnsortedDirectories(t *testing.T) {
	repositoryRoot := t.TempDir()
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, "connectors", "missing"), 0o755))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/missing
`), 0o600))
	_, err := loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "connector manifest is missing")

	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/missing
  - connectors/missing
`), 0o600))
	_, err = loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "duplicate connector directory")

	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/zeta
  - connectors/alpha
`), 0o600))
	_, err = loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "must be sorted")
}

func TestReleaseMatrixFindsEveryDeclaredRepositoryVersion(t *testing.T) {
	githubOutput := filepath.Join(t.TempDir(), "github-output")
	require.NoError(t, releaseMatrixCommand([]string{
		"--catalog", filepath.Join("..", "..", "catalog.yaml"),
		"--include-published",
		"--github-output", githubOutput,
	}))
	contents, err := os.ReadFile(githubOutput)
	require.NoError(t, err)
	entries, err := loadConnectorDirectoryEntries(filepath.Join("..", "..", "catalog.yaml"))
	require.NoError(t, err)
	require.Contains(t, string(contents), fmt.Sprintf("count=%d", len(entries)))
	for _, entry := range entries {
		require.Contains(t, string(contents), fmt.Sprintf(`"directory":%q`, entry.Directory))
		require.Contains(t, string(contents), fmt.Sprintf(`"version":%q`, entry.Manifest.Metadata.Version))
	}
}

func TestReleaseMatrixDefaultsToPendingVersions(t *testing.T) {
	catalogPath := filepath.Join("..", "..", "catalog.yaml")
	entries, err := loadConnectorDirectoryEntries(catalogPath)
	require.NoError(t, err)
	latestReleases, err := latestReachableConnectorReleases(filepath.Dir(catalogPath))
	require.NoError(t, err)
	expectedDirectories := []string{}
	for _, entry := range entries {
		isPending, transitionErr := validateConnectorVersionTransition(
			latestReleases[entry.Directory+"/go"].Version,
			entry.Manifest.Metadata.Version,
		)
		require.NoError(t, transitionErr)
		if isPending {
			expectedDirectories = append(expectedDirectories, entry.Directory)
		}
	}

	githubOutput := filepath.Join(t.TempDir(), "github-output")
	require.NoError(t, releaseMatrixCommand([]string{
		"--catalog", catalogPath,
		"--github-output", githubOutput,
	}))
	matrix := readReleaseMatrixOutput(t, githubOutput)
	actualDirectories := make([]string, 0, len(matrix.Include))
	for _, item := range matrix.Include {
		actualDirectories = append(actualDirectories, item.Directory)
	}
	require.Equal(t, expectedDirectories, actualDirectories)
}

func TestCatalogSourceRejectsMissingCompanyLogo(t *testing.T) {
	repositoryRoot := t.TempDir()
	writeConnectorFixture(t, repositoryRoot, "connectors/acme/mail", "example.com/connectors/acme/mail")
	require.NoError(t, os.Remove(filepath.Join(repositoryRoot, "connectors", "acme", "logo.svg")))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/acme/mail
`), 0o600))
	_, err := loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "company logo")
}

func TestCatalogSourceRejectsCompanyDirectoryMismatch(t *testing.T) {
	repositoryRoot := t.TempDir()
	writeConnectorFixture(t, repositoryRoot, "connectors/acme/mail", "example.com/connectors/acme/mail")
	manifestPath := filepath.Join(repositoryRoot, "connectors", "acme", "mail", "connector.yaml")
	manifest, err := os.ReadFile(manifestPath)
	require.NoError(t, err)
	require.NoError(t, os.WriteFile(manifestPath, []byte(strings.Replace(string(manifest), "company: acme", "company: Other", 1)), 0o600))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/acme/mail
`), 0o600))
	_, err = loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "must match directory acme")
}

func TestCatalogSourceRejectsDuplicateConnectorIDAndModulePathMismatch(t *testing.T) {
	repositoryRoot := t.TempDir()
	writeConnectorFixture(t, repositoryRoot, "connectors/acme/chat", "example.com/connectors/acme/chat")
	writeConnectorFixture(t, repositoryRoot, "connectors/other/mail", "example.com/connectors/other/mail")
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/acme/chat
  - connectors/other/mail
`), 0o600))
	_, err := loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "duplicate connector ID")

	require.NoError(t, os.WriteFile(
		filepath.Join(repositoryRoot, "connectors", "other", "mail", "connector.yaml"),
		[]byte(strings.Replace(readFixtureManifest(t), "name: google-sheets-fixture", "name: other-mail", 1)),
		0o600,
	))
	_, err = loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "company Google must match directory other")

	manifestPath := filepath.Join(repositoryRoot, "connectors", "other", "mail", "connector.yaml")
	manifest, readErr := os.ReadFile(manifestPath)
	require.NoError(t, readErr)
	require.NoError(t, os.WriteFile(manifestPath, []byte(strings.Replace(string(manifest), "company: Google", "company: other", 1)), 0o600))
	require.NoError(t, os.WriteFile(
		filepath.Join(repositoryRoot, "connectors", "other", "mail", "go", "go.mod"),
		[]byte("module example.com/wrong\n\ngo 1.24\n"),
		0o600,
	))
	_, err = loadConnectorDirectoryEntries(catalogPath)
	require.ErrorContains(t, err, "must end in /connectors/other/mail")
}

func TestCatalogCheckAcceptsRepositoryCompanies(t *testing.T) {
	require.NoError(t, catalogCommand([]string{"--check", "--catalog", filepath.Join("..", "..", "catalog.yaml")}))
}

func TestReleaseMatrixFiltersOneCatalogDirectory(t *testing.T) {
	entries, err := loadConnectorDirectoryEntries(filepath.Join("..", "..", "catalog.yaml"))
	require.NoError(t, err)
	selectedDirectory := entries[0].Directory
	githubOutput := filepath.Join(t.TempDir(), "github-output")
	require.NoError(t, releaseMatrixCommand([]string{
		"--catalog", filepath.Join("..", "..", "catalog.yaml"),
		"--directory", selectedDirectory,
		"--include-published",
		"--github-output", githubOutput,
	}))
	contents, err := os.ReadFile(githubOutput)
	require.NoError(t, err)
	require.Contains(t, string(contents), "count=1")
	require.Contains(t, string(contents), fmt.Sprintf(`"directory":%q`, selectedDirectory))
	require.ErrorContains(t, releaseMatrixCommand([]string{
		"--catalog", filepath.Join("..", "..", "catalog.yaml"),
		"--directory", "connectors/not-registered",
	}), "not in the catalog")
}

func TestReleaseMatrixIncludesPublishedVersionAtRequestedSource(t *testing.T) {
	repositoryRoot := t.TempDir()
	selectedDirectory := "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, selectedDirectory, "example.com/connectors/acme/chat")
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, "catalog.yaml"), []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/acme/chat
`), 0o600))
	selectedSourceCommit := initializeConnectorReleaseRepository(t, repositoryRoot, selectedDirectory+"/v0.1.0")
	githubOutput := filepath.Join(t.TempDir(), "github-output")
	require.NoError(t, releaseMatrixCommand([]string{
		"--catalog", filepath.Join(repositoryRoot, "catalog.yaml"),
		"--directory", selectedDirectory,
		"--include-published-at", selectedSourceCommit,
		"--github-output", githubOutput,
	}))
	contents, err := os.ReadFile(githubOutput)
	require.NoError(t, err)
	require.Contains(t, string(contents), "count=1")
	require.Contains(t, string(contents), fmt.Sprintf(`"directory":%q`, selectedDirectory))
}

func TestCatalogVersionsEachConnectorIndependently(t *testing.T) {
	repositoryRoot := t.TempDir()
	for _, connector := range []struct{ directory, name string }{
		{directory: "connectors/acme/chat", name: "acme-chat"},
		{directory: "connectors/acme/mail", name: "acme-mail"},
	} {
		writeConnectorFixture(t, repositoryRoot, connector.directory, "example.com/"+connector.directory)
		replaceInFile(t, filepath.Join(repositoryRoot, filepath.FromSlash(connector.directory), "connector.yaml"),
			"name: fixture-connector", "name: "+connector.name)
	}
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte(`apiVersion: connectors.dex.dev/catalog-source/v1alpha1
kind: ConnectorCatalogSource
directories:
  - connectors/acme/chat
  - connectors/acme/mail
`), 0o600))
	initializeConnectorReleaseRepository(t, repositoryRoot, "connectors/acme/chat/v0.1.0")
	command := exec.Command("git", "tag", "connectors/acme/mail/v0.1.0")
	command.Dir = repositoryRoot
	output, err := command.CombinedOutput()
	require.NoError(t, err, "%s", output)
	replaceInFile(t, filepath.Join(repositoryRoot, "connectors", "acme", "chat", "connector.yaml"), "version: v0.1.0", "version: v0.2.0")

	require.NoError(t, catalogCommand([]string{"--check", "--catalog", catalogPath}), "connectors may declare different versions")
	githubOutput := filepath.Join(t.TempDir(), "github-output")
	require.NoError(t, releaseMatrixCommand([]string{"--catalog", catalogPath, "--github-output", githubOutput}))
	require.Equal(t, []connectorReleaseMatrixItem{{
		Directory: "connectors/acme/chat", ManifestPath: "connectors/acme/chat/connector.yaml", TagPrefix: "connectors/acme/chat/go/",
		Version: "v0.2.0", DisplayName: "Google Sheets Fixture", ReleaseState: goReleaseStateUpdate,
	}}, readReleaseMatrixOutput(t, githubOutput).Include, "only the connector whose version moved releases")
}

func TestCatalogKeepsCompletedGoReleaseWhenManifestIsAhead(t *testing.T) {
	repositoryRoot := t.TempDir()
	const directory = "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/"+directory)
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\n"+
		"kind: ConnectorCatalogSource\ndirectories:\n  - "+directory+"\n"), 0o600))
	manifestPath := filepath.Join(repositoryRoot, directory, "connector.yaml")
	replaceInFile(t, manifestPath, "  categories: [developer-tools]\n", "")
	initializeConnectorReleaseRepository(t, repositoryRoot, directory+"/go/v0.1.0")
	replaceInFile(t, manifestPath, "  company: acme\n", "  company: acme\n  categories: [developer-tools]\n")
	outputDirectory := t.TempDir()
	completedTagsPath := filepath.Join(outputDirectory, "completed-go-tags")
	require.NoError(t, os.WriteFile(completedTagsPath, []byte(directory+"/go/v0.1.0\n"), 0o600))
	outputPath := filepath.Join(outputDirectory, "catalog.yaml")
	arguments := []string{"--catalog", catalogPath, "--output", outputPath, "--completed-go-tags", completedTagsPath}
	require.NoError(t, catalogCommand(arguments))
	baseline, err := os.ReadFile(outputPath)
	require.NoError(t, err)
	require.Contains(t, string(baseline), "version: v0.1.0")
	replaceInFile(t, manifestPath, "version: v0.1.0", "version: v0.2.0")
	replaceInFile(t, manifestPath, "OAuth manifest fixture for generated connector metadata.", "Unreleased connector description.")
	require.NoError(t, catalogCommand(arguments))
	current, err := os.ReadFile(outputPath)
	require.NoError(t, err)
	require.Equal(t, baseline, current)
	require.NoError(t, os.WriteFile(completedTagsPath, nil, 0o600))
	require.NoError(t, catalogCommand(arguments))
	withoutRelease, err := os.ReadFile(outputPath)
	require.NoError(t, err)
	var catalog connectorCatalog
	require.NoError(t, yaml.Unmarshal(withoutRelease, &catalog))
	require.Empty(t, catalog.Connectors)
}

func TestReleaseMatrixLabelsGoReleaseStatesForThePerRunCap(t *testing.T) {
	repositoryRoot := t.TempDir()
	directories := []string{"connectors/acme/chat", "connectors/acme/mail", "connectors/acme/news"}
	for _, directory := range directories {
		writeConnectorFixture(t, repositoryRoot, directory, "example.com/"+directory)
		replaceInFile(t, filepath.Join(repositoryRoot, filepath.FromSlash(directory), "connector.yaml"),
			"name: fixture-connector", "name: "+strings.ReplaceAll(strings.TrimPrefix(directory, "connectors/"), "/", "-"))
	}
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - "+strings.Join(directories, "\n  - ")+"\n"), 0o600))
	sourceCommit := initializeConnectorReleaseRepository(t, repositoryRoot, "connectors/acme/chat/go/v0.1.0")
	command := exec.Command("git", "tag", "connectors/acme/mail/go/v0.1.0")
	command.Dir = repositoryRoot
	output, err := command.CombinedOutput()
	require.NoError(t, err, "%s", output)
	replaceInFile(t, filepath.Join(repositoryRoot, "connectors", "acme", "mail", "connector.yaml"), "version: v0.1.0", "version: v0.2.0")

	githubOutput := filepath.Join(t.TempDir(), "github-output")
	require.NoError(t, releaseMatrixCommand([]string{"--catalog", catalogPath, "--include-published-at", sourceCommit, "--github-output", githubOutput}))
	releaseStates := map[string]string{}
	for _, item := range readReleaseMatrixOutput(t, githubOutput).Include {
		releaseStates[item.Directory] = item.ReleaseState
	}
	require.Equal(t, map[string]string{
		"connectors/acme/chat": goReleaseStateTagged,
		"connectors/acme/mail": goReleaseStateUpdate,
		"connectors/acme/news": goReleaseStateFirstRelease,
	}, releaseStates)
}

func TestGoMigrationUsesOldTagWithoutConflatingLanguageTags(t *testing.T) {
	repositoryRoot := t.TempDir()
	const directory = "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/"+directory)
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - connectors/acme/chat\n"), 0o600))
	initializeConnectorReleaseRepository(t, repositoryRoot, directory+"/v0.1.0")
	for _, language := range []string{"python", "typescript"} {
		command := exec.Command("git", "tag", directory+"/"+language+"/v9.0.0")
		command.Dir = repositoryRoot
		output, err := command.CombinedOutput()
		require.NoError(t, err, "%s", output)
	}
	releases, err := latestReachableConnectorReleases(repositoryRoot)
	require.NoError(t, err)
	require.Equal(t, "v0.1.0", releases[directory+"/go"].Version)
	require.Equal(t, directory+"/v0.1.0", releases[directory+"/go"].Tag)
	require.Equal(t, "v9.0.0", releases[directory+"/python"].Version)
	require.Equal(t, "v9.0.0", releases[directory+"/typescript"].Version)
	require.ErrorContains(t, validateGoMigrationVersion(directory, releases[directory+"/go"], "v0.3.0"), "exactly one minor bump")
	require.NoError(t, validateGoMigrationVersion(directory, releases[directory+"/go"], "v0.2.0"))
}

func replaceInFile(t *testing.T, path, old, replacement string) {
	t.Helper()
	contents, err := os.ReadFile(path)
	require.NoError(t, err)
	require.Contains(t, string(contents), old)
	require.NoError(t, os.WriteFile(path, []byte(strings.Replace(string(contents), old, replacement, 1)), 0o600))
}

// tagConnectorRelease tags the fixture repository's HEAD.
func tagConnectorRelease(t *testing.T, repositoryRoot, tag string) {
	t.Helper()
	command := exec.Command("git", "tag", tag)
	command.Dir = repositoryRoot
	output, err := command.CombinedOutput()
	require.NoError(t, err, "%s", output)
}

func initializeConnectorReleaseRepository(t *testing.T, repositoryRoot, tag string) string {
	t.Helper()
	for _, args := range [][]string{
		{"init"},
		{"config", "user.name", "Connector release test"},
		{"config", "user.email", "connector-release-test@example.com"},
		{"add", "."},
		{"commit", "-m", "Add connector release fixture"},
		{"tag", tag},
	} {
		command := exec.Command("git", args...)
		command.Dir = repositoryRoot
		output, err := command.CombinedOutput()
		require.NoError(t, err, "%s", output)
	}
	command := exec.Command("git", "rev-parse", "HEAD")
	command.Dir = repositoryRoot
	output, err := command.Output()
	require.NoError(t, err)
	return strings.TrimSpace(string(output))
}

func TestCatalogIncludesUIUnitsOperationsAndTriggers(t *testing.T) {
	entries := []connectorDirectoryEntry{{
		Directory: "connectors/acme/chat",
		Manifest: schema.Manifest{
			Metadata: schema.Metadata{
				Name: "acme-chat", DisplayName: "Acme Chat", Description: "Catalog fixture.", Company: "Acme", Version: "v0.1.0",
			},
			Spec: schema.Spec{
				Studio: &schema.Studio{Units: []schema.StudioUnit{
					{ID: "channelPicker", Description: "Select one channel."},
					{ID: "searchQueryInput", Description: "Enter a search query."},
				}},
				Triggers: []schema.Trigger{{Name: "messageReceived", Description: "Receive one message."}},
				Operations: []schema.Operation{
					{Name: "getMessage", Kind: "query", Description: "Read one message."},
					{Name: "sendMessage", Kind: "mutation", Description: "Send one message."},
				},
			},
		},
	}}
	encoded, err := encodeConnectorCatalog(entries, nil, nil, nil, "")
	require.NoError(t, err)
	catalog := string(encoded)
	require.Contains(t, catalog, "name: channelPicker")
	require.Contains(t, catalog, "name: searchQueryInput")
	require.Contains(t, catalog, "name: messageReceived")
	require.Contains(t, catalog, "name: getMessage")
	require.Contains(t, catalog, "kind: query")
	require.Contains(t, catalog, "kind: mutation")
}

func TestCatalogJSONCarriesCategoryTaxonomyAndConnectorCategories(t *testing.T) {
	repositoryRoot := t.TempDir()
	directory := "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/connectors/acme/chat")
	replaceInFile(t, filepath.Join(repositoryRoot, directory, "connector.yaml"),
		"  categories: [developer-tools]\n", "  categories: [communication, ai]\n")
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - connectors/acme/chat\n"), 0o600))
	outputDirectory := t.TempDir()
	jsonPath := filepath.Join(outputDirectory, "catalog.json")
	require.NoError(t, catalogCommand([]string{"--catalog", catalogPath, "--output", filepath.Join(outputDirectory, "catalog.yaml"),
		"--json-output", jsonPath}))
	contents, err := os.ReadFile(jsonPath)
	require.NoError(t, err)
	var document struct {
		Categories []schema.ConnectorCategory `json:"categories"`
		Connectors []struct {
			Categories []string `json:"categories"`
		} `json:"connectors"`
	}
	require.NoError(t, json.Unmarshal(contents, &document))
	require.Equal(t, schema.ConnectorCategories(), document.Categories)
	require.Equal(t, []string{"communication", "ai"}, document.Connectors[0].Categories)
}

func TestCatalogJSONListsLanguageVersions(t *testing.T) {
	repositoryRoot := t.TempDir()
	directory := "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/connectors/acme/chat")
	manifestPath := filepath.Join(repositoryRoot, directory, "connector.yaml")
	replaceInFile(t, manifestPath, "spec:\n", "spec:\n  languages:\n    python: {version: v0.1.0, operations: [appendRows], triggers: []}\n    typescript: {version: v0.1.0, operations: [appendRows], triggers: []}\n")
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "python"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, directory, "python", "pyproject.toml"), []byte("[project]\nname = \"dex-connector-acme-chat\"\nversion = \"0.1.0\"\n"), 0o600))
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "typescript"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, directory, "typescript", "package.json"),
		[]byte(`{"name":"@superdurable/connector-acme-chat","version":"0.1.0"}`), 0o600))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - connectors/acme/chat\n"), 0o600))
	initializeConnectorReleaseRepository(t, repositoryRoot, directory+"/python/v0.1.0")
	tagConnectorRelease(t, repositoryRoot, directory+"/typescript/v0.1.0")
	outputDirectory := t.TempDir()
	jsonPath := filepath.Join(outputDirectory, "catalog.json")
	completedTagsPath := filepath.Join(outputDirectory, "completed-tags")
	require.NoError(t, os.WriteFile(completedTagsPath, []byte(directory+"/python/v0.1.0\n"), 0o600))
	require.NoError(t, catalogCommand([]string{"--catalog", catalogPath, "--output", filepath.Join(outputDirectory, "catalog.yaml"),
		"--json-output", jsonPath, "--completed-language-tags", completedTagsPath}))
	contents, err := os.ReadFile(jsonPath)
	require.NoError(t, err)
	var document struct {
		Connectors []struct {
			Languages        map[string]string `json:"languages"`
			LanguagePackages map[string]string `json:"languagePackages"`
			Operations       []struct {
				Languages []string `json:"languages"`
			} `json:"operations"`
		} `json:"connectors"`
	}
	require.NoError(t, json.Unmarshal(contents, &document))
	require.Equal(t, map[string]string{"go": "v0.1.0", "python": "v0.1.0"}, document.Connectors[0].Languages)
	require.Equal(t, map[string]string{"python": "dex-connector-acme-chat"}, document.Connectors[0].LanguagePackages,
		"only completed languages list their package")
	require.Equal(t, []string{"go", "python"}, document.Connectors[0].Operations[0].Languages)
	require.NoError(t, os.WriteFile(completedTagsPath,
		[]byte(directory+"/python/v0.1.0\n"+directory+"/typescript/v0.1.0\n"), 0o600))
	require.NoError(t, catalogCommand([]string{"--catalog", catalogPath, "--output", filepath.Join(outputDirectory, "catalog.yaml"),
		"--json-output", jsonPath, "--completed-language-tags", completedTagsPath}))
	contents, err = os.ReadFile(jsonPath)
	require.NoError(t, err)
	document.Connectors = nil
	require.NoError(t, json.Unmarshal(contents, &document))
	require.Equal(t, map[string]string{"go": "v0.1.0", "python": "v0.1.0", "typescript": "v0.1.0"}, document.Connectors[0].Languages)
	require.Equal(t, map[string]string{"python": "dex-connector-acme-chat", "typescript": "@superdurable/connector-acme-chat"},
		document.Connectors[0].LanguagePackages)
	require.Equal(t, []string{"go", "python", "typescript"}, document.Connectors[0].Operations[0].Languages)
	replaceInFile(t, manifestPath,
		"python: {version: v0.1.0, operations: [appendRows], triggers: []}",
		"python: {version: v0.2.0, operations: [appendRows], triggers: []}")
	replaceInFile(t, filepath.Join(repositoryRoot, directory, "python", "pyproject.toml"), "0.1.0", "0.2.0")
	require.NoError(t, catalogCommand([]string{"--catalog", catalogPath, "--output", filepath.Join(outputDirectory, "catalog.yaml"),
		"--json-output", jsonPath, "--completed-language-tags", completedTagsPath}))
	contents, err = os.ReadFile(jsonPath)
	require.NoError(t, err)
	document.Connectors = nil
	require.NoError(t, json.Unmarshal(contents, &document))
	require.Equal(t, map[string]string{"go": "v0.1.0", "python": "v0.1.0", "typescript": "v0.1.0"}, document.Connectors[0].Languages)
	require.NoError(t, catalogCommand([]string{"--catalog", catalogPath, "--output", filepath.Join(outputDirectory, "catalog.yaml"),
		"--json-output", jsonPath}))
	contents, err = os.ReadFile(jsonPath)
	require.NoError(t, err)
	document.Connectors = nil
	require.NoError(t, json.Unmarshal(contents, &document))
	require.Empty(t, document.Connectors[0].Languages)
	require.Empty(t, document.Connectors[0].LanguagePackages)
	require.Empty(t, document.Connectors[0].Operations[0].Languages)
}

func TestCatalogRejectsALanguagePackageNameThatTwoDirectoriesDeclare(t *testing.T) {
	for name, testCase := range map[string]struct {
		directories                         []string
		firstDeclaration, secondDeclaration string
		message                             string
	}{
		"same npm override": {
			directories:       []string{"connectors/acme/chat", "connectors/beta/chat"},
			firstDeclaration:  "typescript: {version: v0.1.0, package: '@superdurable/connector-chat', operations: [appendRows], triggers: []}",
			secondDeclaration: "typescript: {version: v0.1.0, package: '@superdurable/connector-chat', operations: [appendRows], triggers: []}",
			message:           "typescript package @superdurable/connector-chat of connectors/beta/chat is also the package of connectors/acme/chat",
		},
		"override equal to a default name": {
			directories:       []string{"connectors/acme/chat", "connectors/beta/chat"},
			firstDeclaration:  "python: {version: v0.1.0, operations: [appendRows], triggers: []}",
			secondDeclaration: "python: {version: v0.1.0, package: dex-connector-acme-chat, operations: [appendRows], triggers: []}",
			message:           "python package dex-connector-acme-chat of connectors/beta/chat is also the package of connectors/acme/chat",
		},
		"PEP 503 equivalent default Python names": {
			directories:       []string{"connectors/acme/chat-api", "connectors/acme/chat_api"},
			firstDeclaration:  "python: {version: v0.1.0, operations: [appendRows], triggers: []}",
			secondDeclaration: "python: {version: v0.1.0, operations: [appendRows], triggers: []}",
			message:           "python package dex-connector-acme-chat_api of connectors/acme/chat_api is also the package of connectors/acme/chat-api",
		},
	} {
		t.Run(name, func(t *testing.T) {
			repositoryRoot := t.TempDir()
			directories := testCase.directories
			for index, directory := range directories {
				writeConnectorFixture(t, repositoryRoot, directory, "example.com/"+directory)
				manifestPath := filepath.Join(repositoryRoot, directory, "connector.yaml")
				replaceInFile(t, manifestPath, "name: fixture-connector", fmt.Sprintf("name: fixture-connector-%d", index))
				declaration := []string{testCase.firstDeclaration, testCase.secondDeclaration}[index]
				replaceInFile(t, manifestPath, "spec:\n", "spec:\n  languages:\n    "+declaration+"\n")
				writeLanguagePackageFixture(t, repositoryRoot, directory, declaration)
			}
			catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
			require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\n"+
				"kind: ConnectorCatalogSource\ndirectories:\n  - "+directories[0]+"\n  - "+directories[1]+"\n"), 0o600))
			require.ErrorContains(t, catalogCommand([]string{"--catalog", catalogPath, "--check"}), testCase.message)
			require.ErrorContains(t, catalogCommand([]string{"--catalog", catalogPath, "--output", filepath.Join(t.TempDir(), "catalog.yaml")}),
				testCase.message)
		})
	}
}

func TestCatalogEncodingRejectsAPublishedPackageNameOfTwoDirectories(t *testing.T) {
	repositoryRoot := t.TempDir()
	declaration := "spec:\n  languages:\n    typescript: {version: v0.1.0, package: '@superdurable/connector-chat', operations: [], triggers: []}\n"
	var entries []connectorDirectoryEntry
	for _, directory := range []string{"connectors/acme/chat", "connectors/beta/chat"} {
		manifestPath := filepath.Join(repositoryRoot, filepath.FromSlash(directory), "connector.yaml")
		require.NoError(t, os.MkdirAll(filepath.Dir(manifestPath), 0o755))
		require.NoError(t, os.WriteFile(manifestPath, []byte(declaration), 0o600))
		entries = append(entries, connectorDirectoryEntry{Directory: directory, ManifestPath: directory + "/connector.yaml",
			Manifest: schema.Manifest{
				Metadata: schema.Metadata{Name: directory, DisplayName: "Chat", Description: "Chat.", Company: "Acme",
					Categories: []string{"productivity"}, Version: "v0.1.0"},
				Spec: schema.Spec{Languages: &schema.Languages{TypeScript: &schema.LanguagePackage{
					Version: "v0.1.0", Package: "@superdurable/connector-chat", Operations: []string{}, Triggers: []string{}}}},
			}})
	}
	initializeConnectorReleaseRepository(t, repositoryRoot, "connectors/acme/chat/typescript/v0.1.0")
	tagConnectorRelease(t, repositoryRoot, "connectors/beta/chat/typescript/v0.1.0")
	completed := map[string]bool{"connectors/acme/chat/typescript/v0.1.0": true, "connectors/beta/chat/typescript/v0.1.0": true}
	_, err := encodeConnectorCatalog(entries, nil, completed, nil, repositoryRoot)
	require.ErrorContains(t, err, "typescript package @superdurable/connector-chat of connectors/beta/chat is also the package of connectors/acme/chat")
	encoded, err := encodeConnectorCatalog(entries[:1], nil, completed, nil, repositoryRoot)
	require.NoError(t, err)
	require.Contains(t, string(encoded), "languagePackages:\n        typescript: '@superdurable/connector-chat'\n")
}

func TestCatalogListsTheReleasedPackageNameWhenTheWorkingTreeRenamesItAtTheSameVersion(t *testing.T) {
	repositoryRoot := t.TempDir()
	directory := "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/connectors/acme/chat")
	manifestPath := filepath.Join(repositoryRoot, directory, "connector.yaml")
	declaration := "typescript: {version: v0.1.0, operations: [appendRows], triggers: []}"
	replaceInFile(t, manifestPath, "spec:\n", "spec:\n  languages:\n    "+declaration+"\n")
	writeLanguagePackageFixture(t, repositoryRoot, directory, declaration)
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\n"+
		"kind: ConnectorCatalogSource\ndirectories:\n  - "+directory+"\n"), 0o600))
	initializeConnectorReleaseRepository(t, repositoryRoot, directory+"/typescript/v0.1.0")
	// main renames the package but defers its release, so v0.1.0 still names the released package.
	renamed := "typescript: {version: v0.1.0, package: '@superdurable/connector-acme-chat-next', operations: [appendRows], triggers: []}"
	replaceInFile(t, manifestPath, declaration, renamed)
	writeLanguagePackageFixture(t, repositoryRoot, directory, renamed)
	outputDirectory := t.TempDir()
	completedTagsPath := filepath.Join(outputDirectory, "completed-tags")
	require.NoError(t, os.WriteFile(completedTagsPath, []byte(directory+"/typescript/v0.1.0\n"), 0o600))
	jsonPath := filepath.Join(outputDirectory, "catalog.json")
	require.NoError(t, catalogCommand([]string{"--catalog", catalogPath, "--output", filepath.Join(outputDirectory, "catalog.yaml"),
		"--json-output", jsonPath, "--completed-language-tags", completedTagsPath}))
	contents, err := os.ReadFile(jsonPath)
	require.NoError(t, err)
	var document struct {
		Connectors []struct {
			LanguagePackages map[string]string `json:"languagePackages"`
		} `json:"connectors"`
	}
	require.NoError(t, json.Unmarshal(contents, &document))
	require.Equal(t, map[string]string{"typescript": "@superdurable/connector-acme-chat"}, document.Connectors[0].LanguagePackages)
}

// writeLanguagePackageFixture writes the pyproject.toml or package.json whose name and version a one-line
// spec.languages declaration requires.
func writeLanguagePackageFixture(t *testing.T, repositoryRoot, directory, declaration string) {
	t.Helper()
	language, rest, _ := strings.Cut(declaration, ": ")
	packageName := languagePackageName(directory, language, "")
	if _, override, hasOverride := strings.Cut(rest, "package: "); hasOverride {
		packageName = strings.Trim(strings.SplitN(override, ",", 2)[0], "'")
	}
	componentDirectory := filepath.Join(repositoryRoot, filepath.FromSlash(directory), language)
	require.NoError(t, os.MkdirAll(componentDirectory, 0o755))
	if language == "python" {
		require.NoError(t, os.WriteFile(filepath.Join(componentDirectory, "pyproject.toml"),
			[]byte("[project]\nname = \""+packageName+"\"\nversion = \"0.1.0\"\n"), 0o600))
		return
	}
	require.NoError(t, os.WriteFile(filepath.Join(componentDirectory, "package.json"),
		[]byte(`{"name":"`+packageName+`","version":"0.1.0"}`), 0o600))
}

func TestCatalogJSONReportsPendingAndPublishedPyPIPackages(t *testing.T) {
	repositoryRoot := t.TempDir()
	directory := "connectors/acme/chat"
	writeConnectorFixture(t, repositoryRoot, directory, "example.com/connectors/acme/chat")
	manifestPath := filepath.Join(repositoryRoot, directory, "connector.yaml")
	replaceInFile(t, manifestPath, "spec:\n", "spec:\n  languages:\n    python: {version: v0.1.0, operations: [appendRows], triggers: []}\n    typescript: {version: v0.1.0, operations: [appendRows], triggers: []}\n")
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "python"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, directory, "python", "pyproject.toml"), []byte("[project]\nname = \"dex-connector-acme-chat\"\nversion = \"0.1.0\"\n"), 0o600))
	require.NoError(t, os.MkdirAll(filepath.Join(repositoryRoot, directory, "typescript"), 0o755))
	require.NoError(t, os.WriteFile(filepath.Join(repositoryRoot, directory, "typescript", "package.json"),
		[]byte(`{"name":"@superdurable/connector-acme-chat","version":"0.1.0"}`), 0o600))
	catalogPath := filepath.Join(repositoryRoot, "catalog.yaml")
	require.NoError(t, os.WriteFile(catalogPath, []byte("apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - connectors/acme/chat\n"), 0o600))
	initializeConnectorReleaseRepository(t, repositoryRoot, directory+"/python/v0.1.0")
	tagConnectorRelease(t, repositoryRoot, directory+"/typescript/v0.1.0")
	outputDirectory := t.TempDir()
	jsonPath := filepath.Join(outputDirectory, "catalog.json")
	completedTagsPath := filepath.Join(outputDirectory, "completed-tags")
	require.NoError(t, os.WriteFile(completedTagsPath,
		[]byte(directory+"/python/v0.1.0\n"+directory+"/typescript/v0.1.0\n"), 0o600))
	pypiPublishedTagsPath := filepath.Join(outputDirectory, "pypi-published-tags")
	readPythonPackage := func(arguments ...string) map[string]any {
		require.NoError(t, catalogCommand(append([]string{"--catalog", catalogPath,
			"--output", filepath.Join(outputDirectory, "catalog.yaml"), "--json-output", jsonPath,
			"--completed-language-tags", completedTagsPath}, arguments...)))
		contents, err := os.ReadFile(jsonPath)
		require.NoError(t, err)
		var document struct {
			Connectors []struct {
				Languages     map[string]string `json:"languages"`
				PythonPackage map[string]any    `json:"pythonPackage"`
			} `json:"connectors"`
		}
		require.NoError(t, json.Unmarshal(contents, &document))
		require.Equal(t, map[string]string{"go": "v0.1.0", "python": "v0.1.0", "typescript": "v0.1.0"},
			document.Connectors[0].Languages)
		return document.Connectors[0].PythonPackage
	}

	require.Nil(t, readPythonPackage(), "unknown PyPI state omits the field")
	require.NoError(t, os.WriteFile(pypiPublishedTagsPath, nil, 0o600))
	require.Equal(t, map[string]any{"name": "dex-connector-acme-chat", "tag": directory + "/python/v0.1.0",
		"pypiPublished": false}, readPythonPackage("--pypi-published-language-tags", pypiPublishedTagsPath))
	require.NoError(t, os.WriteFile(pypiPublishedTagsPath, []byte(directory+"/python/v0.1.0\n"), 0o600))
	require.Equal(t, map[string]any{"name": "dex-connector-acme-chat", "tag": directory + "/python/v0.1.0",
		"pypiPublished": true}, readPythonPackage("--pypi-published-language-tags", pypiPublishedTagsPath))
}

func TestGoOnlyCatalogCapabilityBytesStayUnchanged(t *testing.T) {
	entry := connectorDirectoryEntry{Directory: "connectors/example", Manifest: schema.Manifest{
		Metadata: schema.Metadata{
			Name: "example", DisplayName: "Example", Description: "Example.", Company: "Example",
			Categories: []string{"productivity"}, Version: "v0.1.0",
		},
		Spec: schema.Spec{Operations: []schema.Operation{{Name: "getThing", Kind: "query", Description: "Get a thing."}}},
	}}
	baseline, err := encodeConnectorCatalog([]connectorDirectoryEntry{entry}, nil, nil, nil, "")
	require.NoError(t, err)
	encodedTaxonomy, err := yaml.Marshal(struct {
		Categories []schema.ConnectorCategory `yaml:"categories"`
	}{Categories: schema.ConnectorCategories()})
	require.NoError(t, err)
	require.Equal(t, `apiVersion: connectors.dex.dev/catalog/v1alpha1
kind: ConnectorCatalog
`+string(encodedTaxonomy)+`connectors:
    - company: Example
      id: example
      name: Example
      description: Example.
      categories:
        - productivity
      version: v0.1.0
      directory: connectors/example
      uiUnits: []
      triggers: []
      operations:
        - name: getThing
          kind: query
          description: Get a thing.
`, string(baseline))
	entry.Manifest.Spec.Languages = &schema.Languages{}
	withEmptyLanguages, err := encodeConnectorCatalog([]connectorDirectoryEntry{entry}, nil, nil, nil, "")
	require.NoError(t, err)
	require.Equal(t, baseline, withEmptyLanguages)
	require.NotContains(t, string(baseline), "languages:")
}

func writeConnectorFixture(t *testing.T, repositoryRoot, directory, modulePath string) {
	t.Helper()
	connectorDirectory := filepath.Join(repositoryRoot, filepath.FromSlash(directory))
	require.NoError(t, os.MkdirAll(connectorDirectory, 0o755))
	contents := strings.Replace(readFixtureManifest(t), "name: google-sheets-fixture", "name: fixture-connector", 1)
	if strings.HasPrefix(directory, "connectors/") {
		companyDir := strings.Split(strings.TrimPrefix(directory, "connectors/"), "/")[0]
		contents = strings.Replace(contents, "company: Google", "company: "+companyDir, 1)
		logoDirectory := filepath.Join(repositoryRoot, "connectors", companyDir)
		require.NoError(t, os.MkdirAll(logoDirectory, 0o755))
		require.NoError(t, os.WriteFile(filepath.Join(logoDirectory, "logo.svg"), []byte(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"></svg>`), 0o600))
	}
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "connector.yaml"), []byte(contents), 0o600))
	require.NoError(t, os.MkdirAll(filepath.Join(connectorDirectory, "go"), 0o755))
	if modulePath == "example.com/"+directory {
		modulePath += "/go"
	}
	require.NoError(t, os.WriteFile(filepath.Join(connectorDirectory, "go", "go.mod"), []byte("module "+modulePath+"\n\ngo 1.24\n"), 0o600))
}

func readFixtureManifest(t *testing.T) string {
	t.Helper()
	fixture, err := os.ReadFile(filepath.Join("..", "..", "schema", "testdata", "google-oauth.yaml"))
	require.NoError(t, err)
	return string(fixture)
}

func readReleaseMatrixOutput(t *testing.T, path string) connectorReleaseMatrix {
	t.Helper()
	contents, err := os.ReadFile(path)
	require.NoError(t, err)
	for _, line := range strings.Split(string(contents), "\n") {
		if !strings.HasPrefix(line, "matrix=") {
			continue
		}
		var matrix connectorReleaseMatrix
		require.NoError(t, json.Unmarshal([]byte(strings.TrimPrefix(line, "matrix=")), &matrix))
		return matrix
	}
	require.FailNow(t, "GitHub output has no release matrix")
	return connectorReleaseMatrix{}
}
