// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package main

import (
	"archive/tar"
	"bytes"
	"compress/gzip"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strings"
	"time"

	"github.com/superdurable/dex-connectors-library/internal/codegen"
	"github.com/superdurable/dex-connectors-library/schema"
)

// Exit codes that release tooling reads. releaseSourceRejectedExitCode means the manifest's content fails a current
// rule, so a retry with the same tooling cannot succeed. uiArtifactRequiredExitCode means the manifest declares Studio
// UI but the caller passed no UI artifact. languagePackageFileMissingExitCode means a declared language's
// pyproject.toml or package.json does not exist. Every other failure exits with 1.
const (
	releaseSourceRejectedExitCode      = 3
	uiArtifactRequiredExitCode         = 4
	languagePackageFileMissingExitCode = 5
)

func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, err)
		var rejected releaseSourceRejectedError
		if errors.As(err, &rejected) {
			os.Exit(releaseSourceRejectedExitCode)
		}
		if errors.Is(err, errUIArtifactRequired) {
			os.Exit(uiArtifactRequiredExitCode)
		}
		if errors.Is(err, errLanguagePackageFileMissing) {
			os.Exit(languagePackageFileMissingExitCode)
		}
		os.Exit(1)
	}
}

func run(args []string) error {
	if len(args) == 0 {
		return errors.New("usage: connectorctl <bump|validate|language-capabilities|conformance-operations|conformance-manifest-changes|catalog|release-matrix|release-candidate|connectors-mcp-inventory|test-matrix|generate|mocks|ui-artifact|release-artifact> [path ...]")
	}
	switch args[0] {
	case "validate":
		if len(args) < 2 {
			return errors.New("usage: connectorctl validate <manifest ...>")
		}
		for _, path := range args[1:] {
			manifest, err := load(path)
			if err != nil {
				return err
			}
			if err := manifest.ValidateMockCoverage(); err != nil {
				return fmt.Errorf("validate %s: %w", path, err)
			}
			staleAgentTools, err := staleAgentToolFiles(path, manifest)
			if err != nil {
				return fmt.Errorf("validate %s: %w", path, err)
			}
			if len(staleAgentTools) > 0 {
				return fmt.Errorf("validate %s: %s requires agent.exposed operations and %s %s or later in go/go.mod", path, staleAgentTools[0], connectorSDKModulePath, codegen.AgentToolsMinimumSDKVersion)
			}
			fmt.Printf("valid %s\n", manifest.Metadata.Name)
		}
		return nil
	case "catalog":
		return catalogCommand(args[1:])
	case "language-capabilities":
		if len(args) != 3 {
			return errors.New("usage: connectorctl language-capabilities <manifest> <python|typescript|java|rust>")
		}
		return languageCapabilitiesCommand(args[1], args[2], os.Stdout)
	case "conformance-operations":
		if len(args) != 2 {
			return errors.New("usage: connectorctl conformance-operations <manifest>")
		}
		return conformanceOperationsCommand(args[1], os.Stdout)
	case "conformance-manifest-changes":
		return conformanceManifestChangesCommand(args[1:], os.Stdout)
	case "release-matrix":
		return releaseMatrixCommand(args[1:])
	case "test-matrix":
		return testMatrixCommand(args[1:])
	case "generate":
		return generate(args[1:])
	case "mocks":
		return mocksCommand(args[1:], os.Stderr)
	case "ui-artifact":
		return uiArtifact(args[1:])
	case "release-artifact":
		return releaseArtifact(args[1:])
	case "bump":
		return bumpCommand(args[1:], os.Stdout)
	case "release-candidate":
		return releaseCandidateCommand(args[1:])
	case "connectors-mcp-inventory":
		return connectorsMCPInventoryCommand(args[1:])
	default:
		return fmt.Errorf("unknown command %q", args[0])
	}
}

type connectorReleaseArtifact struct {
	ConnectorID string `json:"connectorId"`
	// Language is python, typescript, java, or rust for a language package release and absent for a Go release.
	Language string `json:"language,omitempty"`
	// Package is the PyPI, npm, Maven Central, or crates.io package name of a language release and absent for a
	// Go release. A Maven Central package is its groupId:artifactId coordinate.
	Package  string          `json:"package,omitempty"`
	Manifest schema.Manifest `json:"manifest"`
	// ModulePath is the Go module path of a Go release and absent for a language release.
	ModulePath     string              `json:"modulePath,omitempty"`
	Version        string              `json:"version"`
	Tag            string              `json:"tag"`
	SourceSHA      string              `json:"sourceSha"`
	ManifestSHA256 string              `json:"manifestSha256"`
	UI             *connectorUIRelease `json:"ui,omitempty"`
	// AuthMethods lists every authentication method with the credential fields that a host keeps from applications.
	// A host reads them here instead of deriving them from the manifest again.
	AuthMethods []connectorReleaseAuthMethod `json:"authMethods"`
}

type connectorReleaseAuthMethod struct {
	// ID is the method ID, empty for a manifest whose spec.auth is its only method.
	ID string `json:"id"`
	// HostKeptCredentials are schema.HostKeptCredentials of the method, an empty list when the host keeps none.
	HostKeptCredentials []string `json:"hostKeptCredentials"`
}

type connectorUIRelease struct {
	Artifact      string   `json:"artifact"`
	SHA256        string   `json:"sha256"`
	Entrypoint    string   `json:"entrypoint"`
	HostAPIRange  string   `json:"hostApiRange"`
	Capabilities  []string `json:"backendCapabilities"`
	MockScenarios []string `json:"mockScenarios"`
	Icon          string   `json:"icon"`
}

func releaseArtifact(args []string) error {
	flags := flag.NewFlagSet("release-artifact", flag.ContinueOnError)
	manifestPath := flags.String("manifest", "", "connector manifest path")
	modulePath := flags.String("module-path", "", "connector Go module path of a Go release")
	language := flags.String("language", "", "python, typescript, java, or rust for a language package release; omit for Go")
	packageName := flags.String("package", "", "expected PyPI, npm, Maven Central, or crates.io package name of a language release")
	version := flags.String("version", "", "release version")
	tag := flags.String("tag", "", "full component tag")
	sourceSHA := flags.String("source-sha", "", "source commit SHA")
	output := flags.String("output", "", "artifact output path")
	digestOutput := flags.String("digest-output", "", "artifact digest output path")
	uiArtifactPath := flags.String("ui-artifact", "", "Connector Studio UI tarball")
	uiDigestPath := flags.String("ui-digest", "", "Connector Studio UI digest")
	if err := flags.Parse(args); err != nil {
		return err
	}
	isLanguageRelease := *language != ""
	if flags.NArg() != 0 || *manifestPath == "" || *version == "" || *tag == "" || *sourceSHA == "" || *output == "" || *digestOutput == "" ||
		isLanguageRelease == (*modulePath != "") || (!isLanguageRelease && *packageName != "") {
		return errors.New("usage: connectorctl release-artifact --manifest PATH (--module-path PATH | --language python|typescript|java|rust [--package NAME]) --version VERSION --tag TAG --source-sha SHA --output PATH --digest-output PATH")
	}
	manifestBytes, err := os.ReadFile(*manifestPath)
	if err != nil {
		return fmt.Errorf("read manifest: %w", err)
	}
	manifest, err := load(*manifestPath)
	if err != nil {
		return rejectReleaseSource(err)
	}
	manifestDigest := fmt.Sprintf("%x", sha256.Sum256(manifestBytes))
	artifact := connectorReleaseArtifact{
		ConnectorID: manifest.Metadata.Name, Manifest: manifest, ModulePath: *modulePath,
		Version: *version, Tag: *tag, SourceSHA: *sourceSHA, ManifestSHA256: manifestDigest,
	}
	if isLanguageRelease {
		releasedPackage, identityErr := languageReleaseIdentity(*manifestPath, manifest, *language, *version, *tag, *packageName)
		if identityErr != nil {
			return rejectReleaseSource(identityErr)
		}
		artifact.Language, artifact.Package = *language, releasedPackage
	} else if candidate := connectorReleaseCandidateVersionPattern.FindStringSubmatch(*version); manifest.Metadata.Version != *version &&
		(candidate == nil || candidate[1] != manifest.Metadata.Version) {
		return fmt.Errorf("release version %s does not match manifest version %s or a release candidate of it", *version, manifest.Metadata.Version)
	}
	for _, method := range manifest.Spec.Auth.AuthMethods() {
		hostKept := schema.HostKeptCredentials(method)
		if hostKept == nil {
			hostKept = []string{}
		}
		artifact.AuthMethods = append(artifact.AuthMethods, connectorReleaseAuthMethod{ID: method.ID, HostKeptCredentials: hostKept})
	}
	if (*uiArtifactPath == "") != (*uiDigestPath == "") {
		return errors.New("ui-artifact and ui-digest must be provided together")
	}
	if manifest.Spec.Studio != nil {
		if *uiArtifactPath == "" {
			return errUIArtifactRequired
		}
		digest, digestErr := readDigest(*uiDigestPath, filepath.Base(*uiArtifactPath))
		if digestErr != nil {
			return digestErr
		}
		uiBytes, readErr := os.ReadFile(*uiArtifactPath)
		if readErr != nil {
			return fmt.Errorf("read UI artifact: %w", readErr)
		}
		if actual := fmt.Sprintf("%x", sha256.Sum256(uiBytes)); actual != digest {
			return errors.New("UI artifact digest does not match artifact")
		}
		setup := manifest.Spec.Studio.Setup
		artifact.UI = &connectorUIRelease{
			Artifact: filepath.Base(*uiArtifactPath), SHA256: digest, Entrypoint: setup.Entrypoint,
			HostAPIRange: setup.HostAPIRange, Capabilities: setup.BackendCapabilities,
			MockScenarios: setup.MockScenarios, Icon: setup.Icon,
		}
	} else if *uiArtifactPath != "" {
		return errors.New("UI artifact requires spec.studio metadata")
	}
	encoded, err := json.MarshalIndent(artifact, "", "  ")
	if err != nil {
		return fmt.Errorf("encode release artifact: %w", err)
	}
	encoded = append(encoded, '\n')
	if err := verifyReleaseAuthMethods(encoded, manifest); err != nil {
		return rejectReleaseSource(err)
	}
	if err := os.WriteFile(*output, encoded, 0o644); err != nil {
		return fmt.Errorf("write release artifact: %w", err)
	}
	artifactDigest := fmt.Sprintf("%x  %s\n", sha256.Sum256(encoded), filepath.Base(*output))
	if err := os.WriteFile(*digestOutput, []byte(artifactDigest), 0o644); err != nil {
		return fmt.Errorf("write release artifact digest: %w", err)
	}
	return nil
}

// releaseSourceRejectedError is a release-artifact failure that the release source itself causes, such as a
// manifest written before a current rule. It keeps the message of the error it wraps.
type releaseSourceRejectedError struct {
	err error
}

func (rejected releaseSourceRejectedError) Error() string { return rejected.err.Error() }

func (rejected releaseSourceRejectedError) Unwrap() error { return rejected.err }

// errUIArtifactRequired reports a missing --ui-artifact for a manifest that declares Studio UI; it is the caller's
// input error, never a rejection of the release source.
var errUIArtifactRequired = errors.New("manifest declares Studio UI but no UI artifact was provided")

// rejectReleaseSource marks err as a rejection of the release source's content. A file system failure, including a
// missing file, stays an ordinary error: the caller decides which files the source has.
func rejectReleaseSource(err error) error {
	var pathError *fs.PathError
	if errors.As(err, &pathError) || errors.Is(err, fs.ErrNotExist) {
		return err
	}
	return releaseSourceRejectedError{err: err}
}

// languageReleaseIdentity checks a language release against the manifest's spec.languages declaration and returns
// its package name. The version is the declared language version or a release candidate of it, and the tag is
// <connector directory>/<language>/<version>, so the metadata describes only the release it is attached to.
func languageReleaseIdentity(manifestPath string, manifest schema.Manifest, language, version, tag, expectedPackage string) (string, error) {
	if !slices.Contains(schema.PackageLanguageNames(), language) {
		return "", fmt.Errorf("release language must be python, typescript, java, or rust, not %q", language)
	}
	declaration := manifest.Spec.Languages.DeclarationOfLanguage(language)
	if declaration == nil {
		return "", fmt.Errorf("manifest does not declare spec.languages.%s", language)
	}
	if candidate := connectorReleaseCandidateVersionPattern.FindStringSubmatch(version); declaration.Version != version &&
		(candidate == nil || candidate[1] != declaration.Version) {
		return "", fmt.Errorf("release version %s does not match spec.languages.%s version %s or a release candidate of it",
			version, language, declaration.Version)
	}
	directory, err := connectorDirectoryInCatalog(manifestPath)
	if err != nil {
		return "", err
	}
	if expectedTag := directory + "/" + language + "/" + version; tag != expectedTag {
		return "", fmt.Errorf("release tag %s must be %s", tag, expectedTag)
	}
	releasedPackage := languagePackageName(directory, language, declaration.Package)
	if expectedPackage != "" && expectedPackage != releasedPackage {
		return "", fmt.Errorf("release package %s does not match the manifest's %s package %s", expectedPackage, language, releasedPackage)
	}
	return releasedPackage, nil
}

const (
	maximumUIFiles = 128
	maximumUIBytes = 8 << 20
)

var (
	activeSVGAttribute   = regexp.MustCompile(`(?i)\bon[a-z]+\s*=`)
	externalSVGReference = regexp.MustCompile(`(?i)(?:href|xlink:href)\s*=\s*["']\s*(?:https?:|//|data:)`)
)

func uiArtifact(args []string) error {
	flags := flag.NewFlagSet("ui-artifact", flag.ContinueOnError)
	manifestPath := flags.String("manifest", "", "connector manifest path")
	uiRoot := flags.String("ui-root", "", "built Connector Studio UI directory")
	output := flags.String("output", "", "UI tarball output path")
	digestOutput := flags.String("digest-output", "", "UI tarball digest output path")
	if err := flags.Parse(args); err != nil {
		return err
	}
	if flags.NArg() != 0 || *manifestPath == "" || *uiRoot == "" || *output == "" || *digestOutput == "" {
		return errors.New("usage: connectorctl ui-artifact --manifest PATH --ui-root DIRECTORY --output PATH --digest-output PATH")
	}
	manifest, err := load(*manifestPath)
	if err != nil {
		return err
	}
	if manifest.Spec.Studio == nil {
		return errors.New("manifest does not declare spec.studio")
	}
	files, err := studioUIFiles(*uiRoot)
	if err != nil {
		return err
	}
	required := map[string]bool{
		manifest.Spec.Studio.Setup.Entrypoint: false,
		manifest.Spec.Studio.Setup.Icon:       false,
	}
	for _, file := range files {
		if _, ok := required[file]; ok {
			required[file] = true
		}
	}
	for path, present := range required {
		if !present {
			return fmt.Errorf("Studio UI asset is missing: %s", path)
		}
	}
	archive, err := os.Create(*output)
	if err != nil {
		return fmt.Errorf("create UI artifact: %w", err)
	}
	failed := true
	defer func() {
		// Early-failure cleanup is best-effort; successful closes are checked below.
		_ = archive.Close()
		if failed {
			// Preserve the primary build error when removing an incomplete artifact also fails.
			_ = os.Remove(*output)
		}
	}()
	digest := sha256.New()
	gzipWriter, err := gzip.NewWriterLevel(io.MultiWriter(archive, digest), gzip.BestCompression)
	if err != nil {
		return fmt.Errorf("create deterministic gzip: %w", err)
	}
	gzipWriter.Header.ModTime = time.Unix(0, 0)
	gzipWriter.Header.OS = 255
	tarWriter := tar.NewWriter(gzipWriter)
	for _, relative := range files {
		content, readErr := os.ReadFile(filepath.Join(*uiRoot, filepath.FromSlash(relative)))
		if readErr != nil {
			return fmt.Errorf("read Studio UI asset %s: %w", relative, readErr)
		}
		if strings.HasSuffix(strings.ToLower(relative), ".svg") {
			lower := strings.ToLower(string(content))
			for _, prohibited := range []string{"<script", "<foreignobject", "<iframe", "<object", "<embed", "javascript:"} {
				if strings.Contains(lower, prohibited) {
					return fmt.Errorf("Studio UI SVG contains prohibited active content: %s", relative)
				}
			}
			if activeSVGAttribute.Match(content) || externalSVGReference.Match(content) {
				return fmt.Errorf("Studio UI SVG contains prohibited active content: %s", relative)
			}
		}
		header := &tar.Header{
			Name: relative, Mode: 0o644, Size: int64(len(content)),
			ModTime: time.Unix(0, 0), AccessTime: time.Unix(0, 0), ChangeTime: time.Unix(0, 0),
			Typeflag: tar.TypeReg, Format: tar.FormatPAX,
		}
		if err := tarWriter.WriteHeader(header); err != nil {
			return fmt.Errorf("write Studio UI header: %w", err)
		}
		if _, err := tarWriter.Write(content); err != nil {
			return fmt.Errorf("write Studio UI asset: %w", err)
		}
	}
	if err := tarWriter.Close(); err != nil {
		return fmt.Errorf("close Studio UI tar: %w", err)
	}
	if err := gzipWriter.Close(); err != nil {
		return fmt.Errorf("close Studio UI gzip: %w", err)
	}
	if err := archive.Close(); err != nil {
		return fmt.Errorf("close Studio UI artifact: %w", err)
	}
	digestLine := fmt.Sprintf("%x  %s\n", digest.Sum(nil), filepath.Base(*output))
	if err := os.WriteFile(*digestOutput, []byte(digestLine), 0o644); err != nil {
		return fmt.Errorf("write Studio UI digest: %w", err)
	}
	failed = false
	return nil
}

func studioUIFiles(root string) ([]string, error) {
	var files []string
	var total int64
	err := filepath.WalkDir(root, func(path string, entry fs.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if path == root {
			return nil
		}
		info, err := entry.Info()
		if err != nil {
			return err
		}
		if info.Mode()&os.ModeSymlink != 0 || (!entry.IsDir() && !info.Mode().IsRegular()) {
			return fmt.Errorf("Studio UI contains unsupported file: %s", path)
		}
		if entry.IsDir() {
			return nil
		}
		relative, err := filepath.Rel(root, path)
		if err != nil {
			return err
		}
		relative = filepath.ToSlash(relative)
		if strings.HasPrefix(relative, "../") || filepath.IsAbs(relative) {
			return fmt.Errorf("Studio UI asset escapes root: %s", path)
		}
		files = append(files, relative)
		total += info.Size()
		if len(files) > maximumUIFiles || total > maximumUIBytes {
			return fmt.Errorf("Studio UI exceeds %d files or %d bytes", maximumUIFiles, maximumUIBytes)
		}
		return nil
	})
	if err != nil {
		return nil, fmt.Errorf("scan Studio UI: %w", err)
	}
	if len(files) == 0 {
		return nil, errors.New("Studio UI directory is empty")
	}
	sort.Strings(files)
	return files, nil
}

func readDigest(path string, expectedFile string) (string, error) {
	content, err := os.ReadFile(path)
	if err != nil {
		return "", fmt.Errorf("read digest: %w", err)
	}
	fields := strings.Fields(string(content))
	if len(fields) != 2 || fields[1] != expectedFile || len(fields[0]) != sha256.Size*2 {
		return "", errors.New("invalid UI artifact digest")
	}
	for _, character := range fields[0] {
		if !strings.ContainsRune("0123456789abcdef", character) {
			return "", errors.New("invalid UI artifact digest")
		}
	}
	return fields[0], nil
}

func generate(args []string) error {
	check := false
	language := ""
	var positional []string
	for index := 0; index < len(args); index++ {
		switch args[index] {
		case "--check":
			check = true
		case "--lang":
			index++
			if index >= len(args) {
				return errors.New("--lang requires a language")
			}
			language = args[index]
		default:
			positional = append(positional, args[index])
		}
	}
	args = positional
	if language != "" && !slices.Contains(schema.PackageLanguageNames(), language) {
		return fmt.Errorf("unsupported generate language %q", language)
	}
	if len(args) != 1 {
		return errors.New("usage: connectorctl generate [--check] [--lang python|typescript|java|rust] <manifest>")
	}
	// Every generation path may read or remove Python package files, so links are rejected first.
	if err := rejectManifestPythonPackageSymlinks(args[0]); err != nil {
		return err
	}
	manifest, err := load(args[0])
	if err != nil {
		return err
	}
	goPackage := newConnectorGoPackage(args[0])
	if language == "java" || language == "rust" {
		return generateNativePackage(args[0], manifest, goPackage, language, check)
	}
	if language == "python" {
		generated, err := generatedPythonFiles(args[0], manifest, goPackage)
		if err != nil {
			return err
		}
		stale, err := stalePythonFiles(args[0], generated)
		if err != nil {
			return err
		}
		if check {
			if len(stale) > 0 {
				return fmt.Errorf("generated Python module is stale: %s", stale[0])
			}
			return checkGeneratedFiles(generated)
		}
		for _, path := range stale {
			if err := os.Remove(path); err != nil {
				return fmt.Errorf("remove stale %s: %w", path, err)
			}
		}
		return writeGeneratedFiles(generated)
	}
	if language == "typescript" {
		generated, err := generatedTypeScriptFiles(args[0], manifest, goPackage)
		if err != nil {
			return err
		}
		stale, err := staleTypeScriptFiles(args[0], generated)
		if err != nil {
			return err
		}
		if check {
			if len(stale) > 0 {
				return fmt.Errorf("generated TypeScript file is stale: %s", stale[0])
			}
			return checkGeneratedFiles(generated)
		}
		for _, path := range stale {
			if err := os.Remove(path); err != nil {
				return fmt.Errorf("remove stale %s: %w", path, err)
			}
		}
		return writeGeneratedFiles(generated)
	}
	generateOptions, err := repeatOnUnknownGenerateOptions(args[0])
	if err != nil {
		return err
	}
	generated, err := codegen.Generate(manifest, generateOptions...)
	if err != nil {
		return err
	}
	output := filepath.Join(filepath.Dir(args[0]), "go", codegen.OutputFile)
	mockFiles, err := generatedMockFiles(args[0], manifest)
	if err != nil {
		return err
	}
	refreshAgreementFiles, err := generatedRefreshAgreementFiles(args[0], manifest)
	if err != nil {
		return err
	}
	sharedCredentialFiles, err := generatedSharedCredentialFiles(args[0], manifest)
	if err != nil {
		return err
	}
	conformanceTestFiles, err := generatedConformanceTestFiles(args[0])
	if err != nil {
		return err
	}
	agentToolFiles, err := generatedAgentToolFiles(args[0], manifest, goPackage)
	if err != nil {
		return err
	}
	staleAgentTools, err := staleAgentToolFiles(args[0], manifest)
	if err != nil {
		return err
	}
	languageManifestFiles, err := generatedLanguageManifestFiles(args[0], manifest, goPackage)
	if err != nil {
		return err
	}
	typeScriptFiles, err := generatedTypeScriptFiles(args[0], manifest, goPackage)
	if err != nil {
		return err
	}
	staleTypeScript, err := staleTypeScriptFiles(args[0], typeScriptFiles)
	if err != nil {
		return err
	}
	pythonFiles, err := generatedPythonFiles(args[0], manifest, goPackage)
	if err != nil {
		return err
	}
	stalePython, err := stalePythonFiles(args[0], pythonFiles)
	if err != nil {
		return err
	}
	staleLanguageManifests, err := staleLanguageManifestFiles(args[0], languageManifestFiles)
	if err != nil {
		return err
	}
	for path, contents := range refreshAgreementFiles {
		mockFiles[path] = contents
	}
	for path, contents := range sharedCredentialFiles {
		mockFiles[path] = contents
	}
	for path, contents := range conformanceTestFiles {
		mockFiles[path] = contents
	}
	for path, contents := range agentToolFiles {
		mockFiles[path] = contents
	}
	for path, contents := range languageManifestFiles {
		mockFiles[path] = contents
	}
	for path, contents := range typeScriptFiles {
		mockFiles[path] = contents
	}
	for path, contents := range pythonFiles {
		mockFiles[path] = contents
	}
	stale := staleMockFiles(args[0], manifest)
	staleRefreshAgreement := staleRefreshAgreementFiles(args[0], manifest)
	staleSharedCredential := staleSharedCredentialFiles(args[0], manifest)
	if check {
		current, readErr := os.ReadFile(output)
		if readErr != nil {
			return fmt.Errorf("generated connector is missing: %s", output)
		}
		if !bytes.Equal(current, generated) {
			return fmt.Errorf("generated connector is stale: %s", output)
		}
		if len(stale) > 0 {
			return fmt.Errorf("generated mock package is stale because the manifest declares no mocks: %s", stale[0])
		}
		if len(staleRefreshAgreement) > 0 {
			return fmt.Errorf("generated credential refresh agreement test is stale because the manifest declares no token grants: %s", staleRefreshAgreement[0])
		}
		if len(staleSharedCredential) > 0 {
			return fmt.Errorf("generated shared credential test is stale because the manifest keeps no credentials on the host: %s", staleSharedCredential[0])
		}
		if len(staleAgentTools) > 0 {
			return fmt.Errorf("generated agent tools are stale because the manifest exposes no operation to agents or go/go.mod requires sdkgo below %s: %s", codegen.AgentToolsMinimumSDKVersion, staleAgentTools[0])
		}
		if len(staleLanguageManifests) > 0 {
			return fmt.Errorf("generated language package manifest is stale: %s", staleLanguageManifests[0])
		}
		if len(staleTypeScript) > 0 {
			return fmt.Errorf("generated TypeScript file is stale: %s", staleTypeScript[0])
		}
		if len(stalePython) > 0 {
			return fmt.Errorf("generated Python module is stale: %s", stalePython[0])
		}
		return checkGeneratedFiles(mockFiles)
	}
	if err := os.WriteFile(output, generated, 0o644); err != nil {
		return fmt.Errorf("write %s: %w", output, err)
	}
	for _, path := range slices.Concat(stale, staleRefreshAgreement, staleSharedCredential, staleAgentTools, staleLanguageManifests, staleTypeScript, stalePython) {
		if err := os.Remove(path); err != nil {
			return fmt.Errorf("remove stale %s: %w", path, err)
		}
	}
	return writeGeneratedFiles(mockFiles)
}

func load(path string) (schema.Manifest, error) {
	file, err := os.Open(path)
	if err != nil {
		return schema.Manifest{}, fmt.Errorf("open %s: %w", path, err)
	}
	manifest, err := schema.Decode(file)
	closeErr := file.Close()
	if err != nil {
		return schema.Manifest{}, errors.Join(fmt.Errorf("validate %s: %w", path, err), closeErr)
	}
	if closeErr != nil {
		return schema.Manifest{}, fmt.Errorf("close %s: %w", path, closeErr)
	}
	if err := validateLanguagePackages(path, manifest); err != nil {
		return schema.Manifest{}, fmt.Errorf("validate %s: %w", path, err)
	}
	return manifest, nil
}
