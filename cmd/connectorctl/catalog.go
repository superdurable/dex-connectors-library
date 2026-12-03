// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strconv"
	"strings"
	"unicode"

	"github.com/superdurable/dex-connectors-library/internal/codegen"
	"github.com/superdurable/dex-connectors-library/schema"
	"gopkg.in/yaml.v3"
)

const (
	connectorCatalogSourceAPIVersion = "connectors.dex.dev/catalog-source/v1alpha1"
	connectorCatalogAPIVersion       = "connectors.dex.dev/catalog/v1alpha1"
	maximumGitHubActionsMatrixJobs   = 256
)

var connectorVersionPattern = regexp.MustCompile(`^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$`)

type connectorCatalogSource struct {
	APIVersion  string   `yaml:"apiVersion"`
	Kind        string   `yaml:"kind"`
	Directories []string `yaml:"directories"`
}

type connectorCatalog struct {
	APIVersion string `yaml:"apiVersion" json:"apiVersion"`
	Kind       string `yaml:"kind" json:"kind"`
	// Categories is the full taxonomy in display order, so the site never hard-codes category names.
	Categories []schema.ConnectorCategory `yaml:"categories" json:"categories"`
	Connectors []connectorCatalogItem     `yaml:"connectors" json:"connectors"`
}

type connectorCatalogItem struct {
	Company     string `yaml:"company" json:"company"`
	ID          string `yaml:"id" json:"id"`
	Name        string `yaml:"name" json:"name"`
	Description string `yaml:"description" json:"description"`
	// Categories lists the connector's category IDs, primary first.
	Categories []string          `yaml:"categories" json:"categories"`
	Version    string            `yaml:"version" json:"version"`
	Languages  map[string]string `yaml:"languages,omitempty" json:"languages,omitempty"`
	// LanguagePackages maps each listed Python, TypeScript, Java, or Rust language to its PyPI, npm, Maven Central
	// (groupId:artifactId), or crates.io package name. A package
	// name belongs to exactly one connector directory, so a host resolves an exact package version to the release
	// tag <directory>/<language>/v<version>.
	LanguagePackages map[string]string `yaml:"languagePackages,omitempty" json:"languagePackages,omitempty"`
	// PythonPackage locates the listed Python release when the catalog knows which tags PyPI serves.
	PythonPackage *catalogPythonPackage `yaml:"pythonPackage,omitempty" json:"pythonPackage,omitempty"`
	Directory     string                `yaml:"directory" json:"directory"`
	UIUnits       []catalogCapability   `yaml:"uiUnits" json:"uiUnits"`
	Triggers      []catalogCapability   `yaml:"triggers" json:"triggers"`
	Operations    []catalogCapability   `yaml:"operations" json:"operations"`
	// MockPackage is the Go import path of the generated mock package, or empty when the connector has no mocks.
	MockPackage string `yaml:"mockPackage,omitempty" json:"mockPackage,omitempty"`
	// Mocks lists the maintained mock outcomes that the mock package offers.
	Mocks []catalogMock `yaml:"mocks,omitempty" json:"mocks,omitempty"`
}

// catalogPythonPackage names a completed Python GitHub release and whether PyPI serves it yet.
type catalogPythonPackage struct {
	Name string `yaml:"name" json:"name"`
	Tag  string `yaml:"tag" json:"tag"`
	// IsPyPIPublished is false while the PyPI upload is pending; install from the GitHub release instead.
	IsPyPIPublished bool `yaml:"pypiPublished" json:"pypiPublished"`
}

type catalogMock struct {
	Operation   string `yaml:"operation" json:"operation"`
	Name        string `yaml:"name" json:"name"`
	Branch      string `yaml:"branch,omitempty" json:"branch,omitempty"`
	Description string `yaml:"description" json:"description"`
	IsDefault   bool   `yaml:"default,omitempty" json:"default,omitempty"`
}

type catalogCapability struct {
	Name        string   `yaml:"name" json:"name"`
	Kind        string   `yaml:"kind,omitempty" json:"kind,omitempty"`
	Description string   `yaml:"description" json:"description"`
	Languages   []string `yaml:"languages,omitempty" json:"languages,omitempty"`
}

type connectorDirectoryEntry struct {
	Directory    string
	ManifestPath string
	ModulePath   string
	Manifest     schema.Manifest
}

type connectorReleaseMatrix struct {
	Include []connectorReleaseMatrixItem `json:"include"`
}

type connectorReleaseMatrixItem struct {
	Directory    string `json:"directory"`
	ManifestPath string `json:"manifest_path"`
	TagPrefix    string `json:"tag_prefix"`
	Version      string `json:"version"`
	DisplayName  string `json:"display_name"`
	Language     string `json:"language,omitempty"`
	Package      string `json:"package,omitempty"`
	// ReleaseState orders Go releases for the per-run cap; language_publish.py removes it.
	ReleaseState string `json:"release_state,omitempty"`
}

// Go release states let the planner rank repairs, then updates, then first releases.
const (
	goReleaseStateTagged       = "tagged"
	goReleaseStateUpdate       = "update"
	goReleaseStateFirstRelease = "first_release"
)

type reachableConnectorRelease struct {
	Tag          string
	Version      string
	SourceCommit string
}

func catalogCommand(args []string) error {
	flags := flag.NewFlagSet("catalog", flag.ContinueOnError)
	check := flags.Bool("check", false, "validate without writing a catalog")
	catalogPath := flags.String("catalog", "", "connector catalog source")
	outputPath := flags.String("output", "", "generated catalog path")
	jsonOutputPath := flags.String("json-output", "", "generated JSON catalog path")
	completedGoTagsPath := flags.String("completed-go-tags", "", "file listing completed Go release tags")
	completedLanguageTagsPath := flags.String("completed-language-tags", "", "file listing completed language release tags")
	pypiPublishedLanguageTagsPath := flags.String("pypi-published-language-tags", "", "file listing completed Python release tags that PyPI serves")
	if err := flags.Parse(args); err != nil {
		return err
	}
	if flags.NArg() != 0 || *catalogPath == "" || (*check && (*outputPath != "" || *jsonOutputPath != "")) || (!*check && *outputPath == "") {
		return errors.New("usage: connectorctl catalog --catalog PATH (--check | --output PATH [--json-output PATH] [--completed-go-tags PATH] [--completed-language-tags PATH] [--pypi-published-language-tags PATH])")
	}
	entries, err := loadConnectorDirectoryEntries(*catalogPath)
	if err != nil {
		return err
	}
	if err := validateUniqueLanguagePackageNames(entries); err != nil {
		return err
	}
	if *check {
		return nil
	}
	var completedGoTags map[string]bool
	if *completedGoTagsPath != "" {
		if completedGoTags, err = readReleaseTagSet(*completedGoTagsPath); err != nil {
			return fmt.Errorf("read completed Go release tags: %w", err)
		}
	}
	completedLanguageTags := make(map[string]bool)
	if *completedLanguageTagsPath != "" {
		if completedLanguageTags, err = readReleaseTagSet(*completedLanguageTagsPath); err != nil {
			return fmt.Errorf("read completed language release tags: %w", err)
		}
	}
	// A nil set means PyPI state is unknown, so the catalog omits pythonPackage.
	var pypiPublishedLanguageTags map[string]bool
	if *pypiPublishedLanguageTagsPath != "" {
		if pypiPublishedLanguageTags, err = readReleaseTagSet(*pypiPublishedLanguageTagsPath); err != nil {
			return fmt.Errorf("read PyPI-published language release tags: %w", err)
		}
	}
	generated, err := encodeConnectorCatalog(entries, completedGoTags, completedLanguageTags, pypiPublishedLanguageTags, filepath.Dir(*catalogPath))
	if err != nil {
		return err
	}
	if err := os.MkdirAll(filepath.Dir(*outputPath), 0o755); err != nil {
		return fmt.Errorf("create catalog output directory: %w", err)
	}
	if err := os.WriteFile(*outputPath, generated, 0o644); err != nil {
		return fmt.Errorf("write connector catalog: %w", err)
	}
	if *jsonOutputPath != "" {
		catalog := connectorCatalog{}
		if err := yaml.Unmarshal(generated, &catalog); err != nil {
			return fmt.Errorf("decode generated catalog: %w", err)
		}
		jsonCatalog, err := json.MarshalIndent(catalog, "", "  ")
		if err != nil {
			return fmt.Errorf("encode JSON catalog: %w", err)
		}
		if err := os.WriteFile(*jsonOutputPath, append(jsonCatalog, '\n'), 0o644); err != nil {
			return fmt.Errorf("write JSON catalog: %w", err)
		}
	}
	return nil
}

var pythonPackageNameSeparators = regexp.MustCompile(`[-_.]+`)

// validateUniqueLanguagePackageNames requires every declared PyPI and npm package name to belong to one connector
// directory, so a host can map an exact package version to one release tag. PyPI names compare as PEP 503
// canonical names; npm names compare case-insensitively.
func validateUniqueLanguagePackageNames(entries []connectorDirectoryEntry) error {
	directoriesByPackage := make(map[string]string)
	for _, entry := range entries {
		if entry.Manifest.Spec.Languages == nil {
			continue
		}
		for _, languageName := range schema.PackageLanguageNames() {
			declaration := entry.Manifest.Spec.Languages.DeclarationOfLanguage(languageName)
			if declaration == nil {
				continue
			}
			packageName := languagePackageName(entry.Directory, languageName, declaration.Package)
			if err := claimLanguagePackageName(directoriesByPackage, languageName, packageName, entry.Directory); err != nil {
				return err
			}
		}
	}
	return nil
}

// claimLanguagePackageName records that directory owns packageName, or fails when another directory owns it.
func claimLanguagePackageName(directoriesByPackage map[string]string, language, packageName, directory string) error {
	comparedName := strings.ToLower(packageName)
	if language == "python" {
		comparedName = pythonPackageNameSeparators.ReplaceAllString(comparedName, "-")
	}
	key := language + "\x00" + comparedName
	if otherDirectory, exists := directoriesByPackage[key]; exists && otherDirectory != directory {
		return fmt.Errorf("%s package %s of %s is also the package of %s; each package name must belong to one connector directory",
			language, packageName, directory, otherDirectory)
	}
	directoriesByPackage[key] = directory
	return nil
}

func readReleaseTagSet(path string) (map[string]bool, error) {
	contents, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	tags := make(map[string]bool)
	for _, tag := range strings.Split(string(contents), "\n") {
		if tag != "" {
			tags[tag] = true
		}
	}
	return tags, nil
}

func releaseMatrixCommand(args []string) error {
	flags := flag.NewFlagSet("release-matrix", flag.ContinueOnError)
	catalogPath := flags.String("catalog", "", "connector catalog source")
	directoryFilter := flags.String("directory", "", "one registered connector directory")
	includePublished := flags.Bool("include-published", false, "include versions with reachable tags for recovery checks")
	includePublishedLanguages := flags.Bool("include-published-languages", false, "include tagged language versions for recovery checks")
	includePublishedAt := flags.String("include-published-at", "", "include published versions whose tag resolves to this revision")
	releaseInventoryPath := flags.String("release-inventory", "", "GitHub release inventory; include tagged Go versions whose release is incomplete")
	githubOutputPath := flags.String("github-output", "", "GitHub Actions output path")
	if err := flags.Parse(args); err != nil {
		return err
	}
	if flags.NArg() != 0 || *catalogPath == "" {
		return errors.New("usage: connectorctl release-matrix --catalog PATH [--directory DIRECTORY] [--include-published | --include-published-languages | --include-published-at REV] [--release-inventory PATH] [--github-output PATH]")
	}
	if *includePublished && *includePublishedAt != "" {
		return errors.New("include-published and include-published-at cannot be combined")
	}
	entries, err := loadConnectorDirectoryEntries(*catalogPath)
	if err != nil {
		return err
	}
	if *directoryFilter != "" {
		var selected *connectorDirectoryEntry
		for index := range entries {
			if entries[index].Directory == *directoryFilter {
				selected = &entries[index]
				break
			}
		}
		if selected == nil {
			return fmt.Errorf("connector directory is not in the catalog: %s", *directoryFilter)
		}
		entries = []connectorDirectoryEntry{*selected}
	}
	repositoryRoot := filepath.Dir(*catalogPath)
	latestReleases, err := latestReachableConnectorReleases(repositoryRoot)
	if err != nil {
		return err
	}
	// A nil set means no inventory, so only the other flags select tagged Go versions.
	var completedGoReleaseTags map[string]bool
	if *releaseInventoryPath != "" {
		if completedGoReleaseTags, err = readCompletedGoReleaseTags(*releaseInventoryPath); err != nil {
			return err
		}
	}
	includedSourceCommit := ""
	if *includePublishedAt != "" {
		includedSourceCommit, err = gitRevisionCommit(repositoryRoot, *includePublishedAt)
		if err != nil {
			return err
		}
	}
	matrix := connectorReleaseMatrix{Include: make([]connectorReleaseMatrixItem, 0, len(entries))}
	languageMatrix := connectorReleaseMatrix{Include: make([]connectorReleaseMatrixItem, 0)}
	for _, entry := range entries {
		latestRelease := latestReleases[entry.Directory+"/go"]
		isPending, transitionErr := validateConnectorVersionTransition(latestRelease.Version, entry.Manifest.Metadata.Version)
		if transitionErr != nil {
			return fmt.Errorf("%s: %w", entry.Directory, transitionErr)
		}
		if isPending {
			if err := validateGoMigrationVersion(entry.Directory, latestRelease, entry.Manifest.Metadata.Version); err != nil {
				return err
			}
		}
		if isPending {
			if err := validateConnectionCompatibility(repositoryRoot, entry, latestRelease, entry.Manifest.Metadata.Version); err != nil {
				return err
			}
		}
		isPublishedAtIncludedSource := includedSourceCommit != "" && latestRelease.SourceCommit == includedSourceCommit
		// Scheduled runs see only untagged versions otherwise, so a release that failed after tagging needs this.
		isIncompleteTaggedRelease := completedGoReleaseTags != nil && !isPending &&
			latestRelease.Tag == entry.Directory+"/go/"+entry.Manifest.Metadata.Version && !completedGoReleaseTags[latestRelease.Tag]
		if !isPending && !*includePublished && !isPublishedAtIncludedSource && !isIncompleteTaggedRelease {
			continue
		}
		releaseState := goReleaseStateTagged
		if isPending && latestRelease.Version == "" {
			releaseState = goReleaseStateFirstRelease
		} else if isPending {
			releaseState = goReleaseStateUpdate
		}
		matrix.Include = append(matrix.Include, connectorReleaseMatrixItem{
			Directory: entry.Directory, ManifestPath: entry.ManifestPath, TagPrefix: entry.Directory + "/go/",
			Version: entry.Manifest.Metadata.Version, DisplayName: entry.Manifest.Metadata.DisplayName,
			ReleaseState: releaseState,
		})
	}
	for _, entry := range entries {
		if entry.Manifest.Spec.Languages == nil {
			continue
		}
		for _, languageName := range schema.PackageLanguageNames() {
			packageDeclaration := entry.Manifest.Spec.Languages.DeclarationOfLanguage(languageName)
			if packageDeclaration == nil {
				continue
			}
			componentPath := entry.Directory + "/" + languageName
			latestRelease := latestReleases[componentPath]
			isPending, transitionErr := validateConnectorVersionTransition(latestRelease.Version, packageDeclaration.Version)
			if transitionErr != nil {
				return fmt.Errorf("%s: %w", componentPath, transitionErr)
			}
			if isPending {
				if err := validateConnectionCompatibility(repositoryRoot, entry, latestRelease, packageDeclaration.Version); err != nil {
					return err
				}
			}
			isPublishedAtIncludedSource := includedSourceCommit != "" && latestRelease.SourceCommit == includedSourceCommit
			if !isPending && !*includePublished && !*includePublishedLanguages && !isPublishedAtIncludedSource {
				continue
			}
			languageMatrix.Include = append(languageMatrix.Include, connectorReleaseMatrixItem{
				Directory: entry.Directory, ManifestPath: entry.ManifestPath, TagPrefix: componentPath + "/",
				Version: packageDeclaration.Version, DisplayName: entry.Manifest.Metadata.DisplayName,
				Language: languageName, Package: languagePackageName(entry.Directory, languageName, packageDeclaration.Package),
			})
		}
	}
	// language_publish.py select caps the Go matrix and enforces the GitHub job limit on what it emits.
	encoded, err := json.Marshal(matrix)
	if err != nil {
		return fmt.Errorf("encode connector release matrix: %w", err)
	}
	if *githubOutputPath == "" {
		_, err = fmt.Fprintln(os.Stdout, string(encoded))
		return err
	}
	languageEncoded, err := json.Marshal(languageMatrix)
	if err != nil {
		return fmt.Errorf("encode language release matrix: %w", err)
	}
	contents := fmt.Sprintf("matrix=%s\ncount=%d\nlanguage_matrix=%s\nlanguage_count=%d\n", encoded, len(matrix.Include), languageEncoded, len(languageMatrix.Include))
	if err := os.WriteFile(*githubOutputPath, []byte(contents), 0o644); err != nil {
		return fmt.Errorf("write GitHub output: %w", err)
	}
	return nil
}

// readCompletedGoReleaseTags returns the tags whose GitHub release has connector-release.complete,
// or nil when the plan job recorded the inventory as unavailable.
func readCompletedGoReleaseTags(path string) (map[string]bool, error) {
	contents, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("read release inventory: %w", err)
	}
	var inventory map[string]json.RawMessage
	if err := json.Unmarshal(contents, &inventory); err != nil {
		return nil, fmt.Errorf("decode release inventory: %w", err)
	}
	if _, isUnavailable := inventory["_inventory_unavailable"]; isUnavailable {
		fmt.Fprintln(os.Stderr, "::warning::Release inventory unavailable; a later run includes incomplete tagged Go releases")
		return nil, nil
	}
	completed := make(map[string]bool)
	for tag, encodedAssets := range inventory {
		var assets []string
		if err := json.Unmarshal(encodedAssets, &assets); err != nil {
			return nil, fmt.Errorf("release inventory assets of %s must be a list of names: %w", tag, err)
		}
		if slices.Contains(assets, "connector-release.complete") {
			completed[tag] = true
		}
	}
	return completed, nil
}

func loadConnectorDirectoryEntries(catalogPath string) ([]connectorDirectoryEntry, error) {
	catalogSource, err := loadConnectorCatalogSource(catalogPath)
	if err != nil {
		return nil, err
	}
	repositoryRoot, err := filepath.Abs(filepath.Dir(catalogPath))
	if err != nil {
		return nil, fmt.Errorf("resolve repository root: %w", err)
	}
	registeredDirectories := make(map[string]bool, len(catalogSource.Directories))
	for _, directory := range catalogSource.Directories {
		registeredDirectories[directory] = true
	}
	connectorIDs := make(map[string]bool, len(catalogSource.Directories))
	entries := make([]connectorDirectoryEntry, 0, len(catalogSource.Directories))
	for _, directory := range catalogSource.Directories {
		if err := rejectSymlinkPath(repositoryRoot, directory); err != nil {
			return nil, err
		}
		if err := rejectPythonPackageSymlinks(repositoryRoot, directory); err != nil {
			return nil, err
		}
		manifestPath := filepath.Join(repositoryRoot, filepath.FromSlash(directory), "connector.yaml")
		if err := requireRegularFile(manifestPath, "connector manifest"); err != nil {
			return nil, err
		}
		manifest, err := load(manifestPath)
		if err != nil {
			return nil, err
		}
		if connectorIDs[manifest.Metadata.Name] {
			return nil, fmt.Errorf("duplicate connector ID: %s", manifest.Metadata.Name)
		}
		connectorIDs[manifest.Metadata.Name] = true
		companyDir, companyErr := connectorCompanyDirectory(directory)
		if companyErr != nil {
			return nil, companyErr
		}
		if companyDirectorySlug(manifest.Metadata.Company) != companyDir {
			return nil, fmt.Errorf("%s company %s must match directory %s", directory, manifest.Metadata.Company, companyDir)
		}
		goModPath := filepath.Join(repositoryRoot, filepath.FromSlash(directory), "go", "go.mod")
		if err := requireRegularFile(goModPath, "connector go.mod"); err != nil {
			return nil, err
		}
		modulePath, err := readModulePath(goModPath)
		if err != nil {
			return nil, err
		}
		if !strings.HasSuffix(modulePath, "/"+directory+"/go") {
			return nil, fmt.Errorf("connector module %s must end in /%s/go", modulePath, directory)
		}
		entries = append(entries, connectorDirectoryEntry{
			Directory: directory, ManifestPath: directory + "/connector.yaml", ModulePath: modulePath, Manifest: manifest,
		})
	}
	if err := validateDiscoveredConnectorDirectories(repositoryRoot, registeredDirectories); err != nil {
		return nil, err
	}
	if err := validateCompanyLogos(repositoryRoot); err != nil {
		return nil, err
	}
	return entries, nil
}

func loadConnectorCatalogSource(catalogPath string) (connectorCatalogSource, error) {
	catalogContents, err := os.ReadFile(catalogPath)
	if err != nil {
		return connectorCatalogSource{}, fmt.Errorf("open connector catalog source: %w", err)
	}
	return decodeConnectorCatalogSource(catalogContents)
}

func decodeConnectorCatalogSource(catalogContents []byte) (connectorCatalogSource, error) {
	decoder := yaml.NewDecoder(strings.NewReader(string(catalogContents)))
	decoder.KnownFields(true)
	var catalogSource connectorCatalogSource
	if err := decoder.Decode(&catalogSource); err != nil {
		return connectorCatalogSource{}, fmt.Errorf("decode connector catalog source: %w", err)
	}
	var extraDocument any
	if err := decoder.Decode(&extraDocument); err != io.EOF {
		if err == nil {
			return connectorCatalogSource{}, errors.New("connector catalog source must contain one YAML document")
		}
		return connectorCatalogSource{}, fmt.Errorf("decode connector catalog source: %w", err)
	}
	if catalogSource.APIVersion != connectorCatalogSourceAPIVersion {
		return connectorCatalogSource{}, fmt.Errorf("connector catalog source apiVersion must be %s", connectorCatalogSourceAPIVersion)
	}
	if catalogSource.Kind != "ConnectorCatalogSource" {
		return connectorCatalogSource{}, errors.New("connector catalog source kind must be ConnectorCatalogSource")
	}
	if len(catalogSource.Directories) == 0 {
		return connectorCatalogSource{}, errors.New("connector catalog source is empty")
	}
	if !sort.StringsAreSorted(catalogSource.Directories) {
		return connectorCatalogSource{}, errors.New("connector directories must be sorted")
	}
	registeredDirectories := make(map[string]bool, len(catalogSource.Directories))
	for _, directory := range catalogSource.Directories {
		if err := validateConnectorDirectory(directory); err != nil {
			return connectorCatalogSource{}, err
		}
		if registeredDirectories[directory] {
			return connectorCatalogSource{}, fmt.Errorf("duplicate connector directory: %s", directory)
		}
		registeredDirectories[directory] = true
	}
	return catalogSource, nil
}

func connectorCompanyDirectory(directory string) (string, error) {
	rest := strings.TrimPrefix(directory, "connectors/")
	companyDir, _, _ := strings.Cut(rest, "/")
	if companyDir == "" || companyDir == "." || companyDir == ".." {
		return "", fmt.Errorf("connector directory is missing a company: %s", directory)
	}
	return companyDir, nil
}

func companyDirectorySlug(company string) string {
	var slug strings.Builder
	for _, character := range strings.ToLower(company) {
		if unicode.IsLetter(character) || unicode.IsDigit(character) {
			slug.WriteRune(character)
		}
	}
	return slug.String()
}

func validateCompanyLogos(repositoryRoot string) error {
	connectorsRoot := filepath.Join(repositoryRoot, "connectors")
	entries, err := os.ReadDir(connectorsRoot)
	if err != nil {
		return fmt.Errorf("read company directories: %w", err)
	}
	for _, entry := range entries {
		if entry.Type()&os.ModeSymlink != 0 {
			return fmt.Errorf("company directory cannot be a symlink: connectors/%s", entry.Name())
		}
		if !entry.IsDir() {
			continue
		}
		logoPath := filepath.Join(connectorsRoot, entry.Name(), "logo.svg")
		if err := requireRegularFile(logoPath, "company logo"); err != nil {
			return fmt.Errorf("connectors/%s: %w", entry.Name(), err)
		}
	}
	return nil
}

func validateConnectorDirectory(directory string) error {
	if directory == "" || path.IsAbs(directory) || path.Clean(directory) != directory || strings.Contains(directory, `\`) {
		return fmt.Errorf("connector directory must be a normalized repository-relative POSIX path: %s", directory)
	}
	if !strings.HasPrefix(directory, "connectors/") || strings.TrimPrefix(directory, "connectors/") == "" {
		return fmt.Errorf("connector directory must be below connectors/: %s", directory)
	}
	for _, segment := range strings.Split(directory, "/") {
		if segment == "" || segment == "." || segment == ".." {
			return fmt.Errorf("connector directory contains an unsafe segment: %s", directory)
		}
	}
	return nil
}

func rejectSymlinkPath(repositoryRoot, directory string) error {
	current := repositoryRoot
	for _, segment := range strings.Split(directory, "/") {
		current = filepath.Join(current, segment)
		info, err := os.Lstat(current)
		if err != nil {
			return fmt.Errorf("inspect connector directory %s: %w", directory, err)
		}
		if info.Mode()&os.ModeSymlink != 0 {
			return fmt.Errorf("connector directory cannot contain symlinks: %s", directory)
		}
	}
	return nil
}

// rejectPythonPackageSymlinks rejects links under python/: sdists keep them, so wheels lose the content.
func rejectPythonPackageSymlinks(repositoryRoot, connectorDirectory string) error {
	pythonDirectory := path.Join(connectorDirectory, "python")
	pythonRoot := filepath.Join(repositoryRoot, filepath.FromSlash(pythonDirectory))
	if _, err := os.Lstat(pythonRoot); os.IsNotExist(err) {
		return nil
	} else if err != nil {
		return fmt.Errorf("inspect connector Python package %s: %w", pythonDirectory, err)
	}
	if err := rejectSymlinkPath(repositoryRoot, pythonDirectory); err != nil {
		return err
	}
	return filepath.WalkDir(pythonRoot, func(filePath string, entry fs.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if entry.Type()&os.ModeSymlink != 0 {
			return fmt.Errorf("connector Python package cannot contain symlinks because Python builds keep them: %s", filePath)
		}
		if entry.IsDir() {
			if filepath.Dir(filePath) == pythonRoot && pythonProjectLocalDirectoryNames[entry.Name()] {
				return filepath.SkipDir
			}
			return nil
		}
		if !entry.Type().IsRegular() {
			return fmt.Errorf("connector Python package files must be regular files: %s", filePath)
		}
		return nil
	})
}

// pythonProjectLocalDirectoryNames are tool outputs at the python/ root that builds never package.
var pythonProjectLocalDirectoryNames = map[string]bool{
	".venv": true, "node_modules": true, ".pytest_cache": true, ".mypy_cache": true, ".ruff_cache": true,
	"dist": true, "build": true, "__pycache__": true,
}

func requireRegularFile(filePath, description string) error {
	info, err := os.Lstat(filePath)
	if err != nil {
		return fmt.Errorf("%s is missing: %s", description, filePath)
	}
	if !info.Mode().IsRegular() {
		return fmt.Errorf("%s must be a regular file: %s", description, filePath)
	}
	return nil
}

func readModulePath(filePath string) (string, error) {
	content, err := os.ReadFile(filePath)
	if err != nil {
		return "", fmt.Errorf("read connector module %s: %w", filePath, err)
	}
	for _, line := range strings.Split(string(content), "\n") {
		trimmed := strings.TrimSpace(line)
		if strings.HasPrefix(trimmed, "module ") {
			modulePath := strings.TrimSpace(strings.TrimPrefix(trimmed, "module "))
			if modulePath != "" {
				return modulePath, nil
			}
		}
	}
	return "", fmt.Errorf("connector module does not declare a module path: %s", filePath)
}

func validateDiscoveredConnectorDirectories(repositoryRoot string, registeredDirectories map[string]bool) error {
	connectorsRoot := filepath.Join(repositoryRoot, "connectors")
	return filepath.WalkDir(connectorsRoot, func(filePath string, entry fs.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		// Local tool directories, such as .venv and node_modules, hold no connectors.
		if entry.IsDir() && filePath != connectorsRoot && (entry.Name() == "node_modules" || strings.HasPrefix(entry.Name(), ".")) {
			return filepath.SkipDir
		}
		if entry.IsDir() || entry.Name() != "connector.yaml" {
			return nil
		}
		if entry.Type()&os.ModeSymlink != 0 {
			return fmt.Errorf("connector manifest cannot be a symlink: %s", filePath)
		}
		directory, err := filepath.Rel(repositoryRoot, filepath.Dir(filePath))
		if err != nil {
			return err
		}
		directory = filepath.ToSlash(directory)
		if !registeredDirectories[directory] {
			return fmt.Errorf("connector manifest is not registered: %s", directory)
		}
		return nil
	})
}

func encodeConnectorCatalog(entries []connectorDirectoryEntry, completedGoTags, completedLanguageTags, pypiPublishedLanguageTags map[string]bool,
	repositoryRoot string) ([]byte, error) {
	var reachableTags map[string]bool
	if completedGoTags != nil {
		var err error
		reachableTags, err = reachableConnectorTags(repositoryRoot)
		if err != nil {
			return nil, err
		}
	}
	catalog := connectorCatalog{
		APIVersion: connectorCatalogAPIVersion,
		Kind:       "ConnectorCatalog",
		Categories: schema.ConnectorCategories(),
		Connectors: make([]connectorCatalogItem, 0, len(entries)),
	}
	for _, entry := range entries {
		declaredLanguages := entry.Manifest.Spec.Languages
		if completedGoTags != nil {
			releasedManifest, found, err := releasedGoManifest(entry, completedGoTags, reachableTags, repositoryRoot)
			if err != nil {
				return nil, err
			}
			if !found {
				continue
			}
			entry.Manifest = releasedManifest
			if releasedManifest.Spec.Languages != nil {
				if declaredLanguages == nil {
					declaredLanguages = releasedManifest.Spec.Languages
				} else {
					retainedLanguages := *declaredLanguages
					for _, languageName := range schema.PackageLanguageNames() {
						if retainedLanguages.DeclarationOfLanguage(languageName) == nil {
							retainedLanguages.ReplaceDeclarationOfLanguage(languageName, releasedManifest.Spec.Languages.DeclarationOfLanguage(languageName))
						}
					}
					declaredLanguages = &retainedLanguages
				}
			}
		}
		metadata := entry.Manifest.Metadata
		var releasedLanguages *schema.Languages
		if declaredLanguages != nil {
			filtered := *declaredLanguages
			for _, languageName := range schema.PackageLanguageNames() {
				released, declarationErr := releasedLanguageDeclaration(entry, languageName, filtered.DeclarationOfLanguage(languageName), completedLanguageTags, repositoryRoot)
				if declarationErr != nil {
					return nil, declarationErr
				}
				filtered.ReplaceDeclarationOfLanguage(languageName, released)
			}
			releasedLanguages = &filtered
		}
		uiUnits := []catalogCapability{}
		if entry.Manifest.Spec.Studio != nil {
			uiUnits = make([]catalogCapability, 0, len(entry.Manifest.Spec.Studio.Units))
			for _, unit := range entry.Manifest.Spec.Studio.Units {
				uiUnits = append(uiUnits, catalogCapability{Name: unit.ID, Description: unit.Description})
			}
		}
		triggers := make([]catalogCapability, 0, len(entry.Manifest.Spec.Triggers))
		for _, trigger := range entry.Manifest.Spec.Triggers {
			triggers = append(triggers, catalogCapability{Name: trigger.Name, Description: trigger.Description,
				Languages: capabilityLanguages(releasedLanguages, trigger.Name, true)})
		}
		operations := make([]catalogCapability, 0, len(entry.Manifest.Spec.Operations))
		for _, operation := range entry.Manifest.Spec.Operations {
			operations = append(operations, catalogCapability{
				Name: operation.Name, Kind: operation.Kind, Description: operation.Description,
				Languages: capabilityLanguages(releasedLanguages, operation.Name, false),
			})
		}
		item := connectorCatalogItem{
			Company: metadata.Company, ID: metadata.Name, Name: metadata.DisplayName,
			Description: metadata.Description, Categories: metadata.Categories, Version: metadata.Version, Directory: entry.Directory,
			UIUnits: uiUnits, Triggers: triggers, Operations: operations,
		}
		if releasedLanguages.HasAnyPackage() {
			item.Languages = map[string]string{"go": metadata.Version}
			item.LanguagePackages = make(map[string]string, len(schema.PackageLanguageNames()))
			for _, languageName := range schema.PackageLanguageNames() {
				if declaration := releasedLanguages.DeclarationOfLanguage(languageName); declaration != nil {
					item.Languages[languageName] = declaration.Version
					item.LanguagePackages[languageName] = languagePackageName(entry.Directory, languageName, declaration.Package)
				}
			}
			if python := releasedLanguages.Python; python != nil && pypiPublishedLanguageTags != nil {
				tag := entry.Directory + "/python/" + python.Version
				item.PythonPackage = &catalogPythonPackage{
					Name: languagePackageName(entry.Directory, "python", python.Package), Tag: tag,
					IsPyPIPublished: pypiPublishedLanguageTags[tag],
				}
			}
		}
		if entry.Manifest.HasMocks() {
			item.MockPackage = codegen.MockPackageImportPath(entry.Manifest, entry.ModulePath)
			item.Mocks = catalogMocks(entry.Manifest)
		}
		catalog.Connectors = append(catalog.Connectors, item)
	}
	// Released declarations can differ from the current ones, so the published names are checked as well.
	directoriesByPackage := make(map[string]string)
	for _, item := range catalog.Connectors {
		for _, language := range schema.PackageLanguageNames() {
			if packageName, isListed := item.LanguagePackages[language]; isListed {
				if err := claimLanguagePackageName(directoriesByPackage, language, packageName, item.Directory); err != nil {
					return nil, err
				}
			}
		}
	}
	encoded, err := yaml.Marshal(catalog)
	if err != nil {
		return nil, fmt.Errorf("encode connector catalog: %w", err)
	}
	return encoded, nil
}

func reachableConnectorTags(repositoryRoot string) (map[string]bool, error) {
	command := exec.Command("git", "for-each-ref", "--merged=HEAD", "--format=%(refname:short)", "refs/tags/connectors/")
	command.Dir = repositoryRoot
	output, err := command.Output()
	if err != nil {
		return nil, fmt.Errorf("list reachable connector tags for catalog: %w", err)
	}
	tags := make(map[string]bool)
	for _, tag := range strings.Split(strings.TrimSpace(string(output)), "\n") {
		tags[tag] = true
	}
	return tags, nil
}

func releasedGoManifest(entry connectorDirectoryEntry, completedGoTags, reachableTags map[string]bool,
	repositoryRoot string) (schema.Manifest, bool, error) {
	selectedTag := ""
	selectedVersion := ""
	for tag := range completedGoTags {
		prefix := entry.Directory + "/go/"
		if !strings.HasPrefix(tag, prefix) {
			prefix = entry.Directory + "/"
		}
		if !strings.HasPrefix(tag, prefix) || !reachableTags[tag] {
			continue
		}
		version := strings.TrimPrefix(tag, prefix)
		if !connectorVersionPattern.MatchString(version) || compareConnectorVersions(version, entry.Manifest.Metadata.Version) > 0 {
			continue
		}
		if selectedTag == "" || compareConnectorVersions(version, selectedVersion) > 0 {
			selectedTag, selectedVersion = tag, version
		}
	}
	if selectedTag == "" {
		return schema.Manifest{}, false, nil
	}
	command := exec.Command("git", "show", selectedTag+":"+entry.ManifestPath)
	command.Dir = repositoryRoot
	contents, err := command.Output()
	if err != nil {
		return schema.Manifest{}, false, fmt.Errorf("read %s release manifest for catalog: %w", selectedTag, err)
	}
	var releasedManifest schema.Manifest
	if err := yaml.Unmarshal(contents, &releasedManifest); err != nil {
		return schema.Manifest{}, false, fmt.Errorf("decode %s release manifest for catalog: %w", selectedTag, err)
	}
	if releasedManifest.Metadata.Version != selectedVersion {
		return schema.Manifest{}, false, fmt.Errorf("%s release manifest has a different Go version", selectedTag)
	}
	if len(releasedManifest.Metadata.Categories) == 0 {
		releasedManifest.Metadata.Categories = entry.Manifest.Metadata.Categories
	}
	return releasedManifest, true, nil
}

func releasedLanguageDeclaration(entry connectorDirectoryEntry, language string, current *schema.LanguagePackage,
	completedLanguageTags map[string]bool, repositoryRoot string) (*schema.LanguagePackage, error) {
	if current == nil {
		return nil, nil
	}
	prefix := entry.Directory + "/" + language + "/"
	selectedTag := ""
	for tag := range completedLanguageTags {
		if !strings.HasPrefix(tag, prefix) {
			continue
		}
		version := strings.TrimPrefix(tag, prefix)
		if !connectorVersionPattern.MatchString(version) || compareConnectorVersions(version, current.Version) > 0 {
			continue
		}
		if selectedTag == "" || compareConnectorVersions(version, strings.TrimPrefix(selectedTag, prefix)) > 0 {
			selectedTag = tag
		}
	}
	if selectedTag == "" {
		return nil, nil
	}
	selectedVersion := strings.TrimPrefix(selectedTag, prefix)
	// Even at the current version, the tag holds the released package name and capabilities; the working tree
	// may already rename the package before its next release.
	command := exec.Command("git", "show", selectedTag+":"+entry.ManifestPath)
	command.Dir = repositoryRoot
	contents, err := command.Output()
	if err != nil {
		return nil, fmt.Errorf("read %s release manifest for catalog: %w", selectedTag, err)
	}
	var releasedManifest schema.Manifest
	if err := yaml.Unmarshal(contents, &releasedManifest); err != nil {
		return nil, fmt.Errorf("decode %s release manifest for catalog: %w", selectedTag, err)
	}
	if releasedManifest.Spec.Languages == nil {
		return nil, fmt.Errorf("%s release manifest has no language declarations", selectedTag)
	}
	releasedDeclaration := releasedManifest.Spec.Languages.DeclarationOfLanguage(language)
	if releasedDeclaration == nil || releasedDeclaration.Version != selectedVersion {
		return nil, fmt.Errorf("%s release manifest has a different language version", selectedTag)
	}
	return releasedDeclaration, nil
}

func capabilityLanguages(languages *schema.Languages, capabilityName string, isTrigger bool) []string {
	if !languages.HasAnyPackage() {
		return nil
	}
	supported := []string{"go"}
	for _, languageName := range schema.PackageLanguageNames() {
		declaration := languages.DeclarationOfLanguage(languageName)
		if declaration == nil {
			continue
		}
		names := declaration.Operations
		if isTrigger {
			names = declaration.Triggers
		}
		if slices.Contains(names, capabilityName) {
			supported = append(supported, languageName)
		}
	}
	return supported
}

func catalogMocks(manifest schema.Manifest) []catalogMock {
	mocks := make([]catalogMock, 0)
	for _, operation := range manifest.Spec.Operations {
		for _, mock := range operation.Mocks {
			branch := mock.Branch
			if mock.Uncertain != nil {
				branch = "uncertain"
			}
			mocks = append(mocks, catalogMock{
				Operation: operation.Name, Name: mock.Name, Branch: branch, Description: mock.Description, IsDefault: mock.Default,
			})
		}
	}
	return mocks
}

func latestReachableConnectorReleases(repositoryRoot string) (map[string]reachableConnectorRelease, error) {
	command := exec.Command(
		"git", "for-each-ref", "--merged=HEAD",
		"--format=%(refname:short)%09%(objectname)%09%(*objectname)",
		"refs/tags/connectors/",
	)
	command.Dir = repositoryRoot
	output, err := command.Output()
	if err != nil {
		return nil, fmt.Errorf("list connector release tags: %w", err)
	}
	latest := make(map[string]reachableConnectorRelease)
	for _, line := range strings.Split(strings.TrimSuffix(string(output), "\n"), "\n") {
		fields := strings.Split(line, "\t")
		if len(fields) != 3 {
			continue
		}
		tag := fields[0]
		separator := strings.LastIndex(tag, "/")
		if separator < 0 {
			continue
		}
		directory := tag[:separator]
		version := tag[separator+1:]
		if !connectorVersionPattern.MatchString(version) {
			continue
		}
		if path.Dir(directory) == "connectors" || !slices.Contains(connectorPackageLanguages, path.Base(directory)) {
			directory += "/go"
		}
		current := latest[directory]
		if current.Version == "" || compareConnectorVersions(version, current.Version) > 0 {
			sourceCommit := fields[1]
			if fields[2] != "" {
				sourceCommit = fields[2]
			}
			latest[directory] = reachableConnectorRelease{Tag: tag, Version: version, SourceCommit: sourceCommit}
		}
	}
	return latest, nil
}

func validateGoMigrationVersion(directory string, latestRelease reachableConnectorRelease, target string) error {
	if latestRelease.Tag == "" || strings.HasPrefix(latestRelease.Tag, directory+"/go/") {
		return nil
	}
	parts := connectorVersionParts(latestRelease.Version)
	expected := fmt.Sprintf("v%d.%d.0", parts[0], parts[1]+1)
	if target != expected {
		return fmt.Errorf("%s Go module migration requires exactly one minor bump from %s to %s, got %s", directory, latestRelease.Version, expected, target)
	}
	return nil
}

func gitRevisionCommit(repositoryRoot string, revision string) (string, error) {
	command := exec.Command("git", "rev-parse", "--verify", revision+"^{commit}")
	command.Dir = repositoryRoot
	output, err := command.Output()
	if err != nil {
		return "", fmt.Errorf("resolve Git revision %s: %w", revision, err)
	}
	return strings.TrimSpace(string(output)), nil
}

// validateConnectorVersionTransition reports whether target is a release after baseline, the connector's latest
// released version. Each connector is versioned independently; an empty baseline means the connector has no release.
func validateConnectorVersionTransition(baseline, target string) (bool, error) {
	if !connectorVersionPattern.MatchString(target) {
		return false, fmt.Errorf("invalid target connector version: %s", target)
	}
	if baseline == "" {
		return true, nil
	}
	comparison := compareConnectorVersions(target, baseline)
	if comparison < 0 {
		return false, fmt.Errorf("connector version %s is behind latest release %s", target, baseline)
	}
	return comparison > 0, nil
}

func compareConnectorVersions(left, right string) int {
	leftParts := connectorVersionParts(left)
	rightParts := connectorVersionParts(right)
	for index := range leftParts {
		if leftParts[index] < rightParts[index] {
			return -1
		}
		if leftParts[index] > rightParts[index] {
			return 1
		}
	}
	return 0
}

func connectorVersionParts(version string) [3]int {
	match := connectorVersionPattern.FindStringSubmatch(version)
	var parts [3]int
	for index := range parts {
		part, err := strconv.Atoi(match[index+1])
		if err != nil {
			panic(fmt.Sprintf("validated connector version contains a non-numeric part: %s", version))
		}
		parts[index] = part
	}
	return parts
}
