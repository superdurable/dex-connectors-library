// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

// Package schema loads and validates connector manifests.
package schema

import (
	"bytes"
	"fmt"
	"io"
	"net/url"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"

	"gopkg.in/yaml.v3"
)

const APIVersion = "connectors.dex.dev/v1alpha1"

type Manifest struct {
	APIVersion string   `yaml:"apiVersion" json:"apiVersion"`
	Kind       string   `yaml:"kind" json:"kind"`
	Metadata   Metadata `yaml:"metadata" json:"metadata"`
	Spec       Spec     `yaml:"spec" json:"spec"`
}

type Metadata struct {
	Name        string `yaml:"name" json:"name"`
	DisplayName string `yaml:"displayName" json:"displayName"`
	Description string `yaml:"description" json:"description"`
	Company     string `yaml:"company" json:"company"`
	// Categories lists one or two connector category IDs; the first is the primary category.
	Categories []string `yaml:"categories" json:"categories"`
	Version    string   `yaml:"version" json:"version"`
}

type Spec struct {
	Provider string `yaml:"provider" json:"provider"`
	// Languages declares optional distributions alongside the implied Go package.
	Languages     *Languages    `yaml:"languages,omitempty" json:"languages,omitempty"`
	Codegen       Codegen       `yaml:"codegen" json:"codegen"`
	Configuration Configuration `yaml:"configuration" json:"configuration"`
	Auth          Auth          `yaml:"auth" json:"auth"`
	Studio        *Studio       `yaml:"studio,omitempty" json:"studio,omitempty"`
	Triggers      []Trigger     `yaml:"triggers,omitempty" json:"triggers,omitempty"`
	Operations    []Operation   `yaml:"operations" json:"operations"`
}

// Languages declares optional Python, TypeScript, Java, and Rust distributions with independent versions.
type Languages struct {
	// Python declares a PyPI distribution.
	Python *LanguagePackage `yaml:"python,omitempty" json:"python,omitempty"`
	// TypeScript declares an npm distribution.
	TypeScript *LanguagePackage `yaml:"typescript,omitempty" json:"typescript,omitempty"`
	// Java declares a Maven Central artifact in the io.superdurable group.
	Java *LanguagePackage `yaml:"java,omitempty" json:"java,omitempty"`
	// Rust declares a crates.io crate.
	Rust *LanguagePackage `yaml:"rust,omitempty" json:"rust,omitempty"`
}

// PackageLanguageNames returns every language that spec.languages may declare, in catalog display order.
//
// Go is absent because every connector implies its Go module. The result is a new slice on every call.
func PackageLanguageNames() []string {
	return []string{"python", "typescript", "java", "rust"}
}

// DeclarationOfLanguage returns the package declaration of one language from PackageLanguageNames.
//
// It returns nil when languages is nil, the language is not declared, or the name is not a package language.
func (languages *Languages) DeclarationOfLanguage(name string) *LanguagePackage {
	if languages == nil {
		return nil
	}
	switch name {
	case "python":
		return languages.Python
	case "typescript":
		return languages.TypeScript
	case "java":
		return languages.Java
	case "rust":
		return languages.Rust
	}
	return nil
}

// ReplaceDeclarationOfLanguage stores declaration, which may be nil, as the package of one language.
//
// It panics for a name outside PackageLanguageNames, which is a programming error.
func (languages *Languages) ReplaceDeclarationOfLanguage(name string, declaration *LanguagePackage) {
	switch name {
	case "python":
		languages.Python = declaration
	case "typescript":
		languages.TypeScript = declaration
	case "java":
		languages.Java = declaration
	case "rust":
		languages.Rust = declaration
	default:
		panic("unsupported package language: " + name)
	}
}

// HasAnyPackage reports whether languages declares at least one package language.
func (languages *Languages) HasAnyPackage() bool {
	for _, name := range PackageLanguageNames() {
		if languages.DeclarationOfLanguage(name) != nil {
			return true
		}
	}
	return false
}

// LanguagePackage identifies one language distribution and its release version.
type LanguagePackage struct {
	// Version is the independently released stable semantic version with a v prefix.
	Version string `yaml:"version" json:"version"`
	// Package overrides the distribution name derived from the connector directory.
	Package string `yaml:"package,omitempty" json:"package,omitempty"`
	// TimestampFormat selects lossless RFC 3339 nanosecond strings for Python time.Time models.
	TimestampFormat string `yaml:"timestampFormat,omitempty" json:"timestampFormat,omitempty"`
	// ExactIntegerModels preserves signed Go integer fields in the selected TypeScript models.
	ExactIntegerModels []string `yaml:"exactIntegerModels,omitempty" json:"exactIntegerModels,omitempty"`
	// Operations lists exactly the operation factories implemented by this package.
	Operations []string `yaml:"operations" json:"operations"`
	// Triggers lists exactly the Trigger factories implemented by this package.
	Triggers []string `yaml:"triggers" json:"triggers"`
}

func validateLanguageCapabilities(name string, language *LanguagePackage, spec Spec) []string {
	var problems []string
	if language.ExactIntegerModels != nil {
		if name != "typescript" || len(language.ExactIntegerModels) == 0 {
			problems = append(problems, "exactIntegerModels requires a nonempty TypeScript model selection")
		}
		seen := make(map[string]bool)
		for _, model := range language.ExactIntegerModels {
			if !goNamePattern.MatchString(model) || seen[model] {
				problems = append(problems, "invalid or duplicate exactIntegerModels entry: "+model)
			}
			seen[model] = true
		}
	}
	for _, capability := range []struct {
		field  string
		listed []string
		known  map[string]bool
	}{
		{field: "operations", listed: language.Operations, known: operationNames(spec.Operations)},
		{field: "triggers", listed: language.Triggers, known: triggerNames(spec.Triggers)},
	} {
		path := "spec.languages." + name + "." + capability.field
		if capability.listed == nil {
			problems = append(problems, path+" is required (use [] when none are implemented)")
			continue
		}
		seen := make(map[string]bool, len(capability.listed))
		for _, listedName := range capability.listed {
			if seen[listedName] {
				problems = append(problems, path+" has duplicate name "+listedName)
			} else if !capability.known[listedName] {
				problems = append(problems, path+" names unknown "+listedName)
			}
			seen[listedName] = true
		}
	}
	return problems
}

func operationNames(operations []Operation) map[string]bool {
	names := make(map[string]bool, len(operations))
	for _, operation := range operations {
		names[operation.Name] = true
	}
	return names
}

func triggerNames(triggers []Trigger) map[string]bool {
	names := make(map[string]bool, len(triggers))
	for _, trigger := range triggers {
		names[trigger.Name] = true
	}
	return names
}

type Studio struct {
	Setup    StudioSetup     `yaml:"setup" json:"setup"`
	Commands []StudioCommand `yaml:"commands,omitempty" json:"commands,omitempty"`
	Units    []StudioUnit    `yaml:"units,omitempty" json:"units,omitempty"`
}

type StudioCommand struct {
	ID         string                   `yaml:"id" json:"id"`
	Capability string                   `yaml:"capability" json:"capability"`
	Request    StudioCommandHTTPRequest `yaml:"request" json:"request"`
}

type StudioCommandHTTPRequest struct {
	Method     string                  `yaml:"method" json:"method"`
	URL        string                  `yaml:"url" json:"url"`
	Credential StudioCommandCredential `yaml:"credential" json:"credential"`
	FixedQuery map[string]string       `yaml:"fixedQuery,omitempty" json:"fixedQuery,omitempty"`
	// FixedHeaders are non-secret header values, such as an API version, sent
	// with every request. Names compare case-insensitively, and "_" matches "-".
	FixedHeaders map[string]string        `yaml:"fixedHeaders,omitempty" json:"fixedHeaders,omitempty"`
	Parameters   []StudioCommandParameter `yaml:"parameters,omitempty" json:"parameters,omitempty"`
}

type StudioCommandCredential struct {
	Field string `yaml:"field" json:"field"`
	// Scheme is bearer, which sends Authorization: Bearer <secret>, or header,
	// which sends the raw secret in Header.
	Scheme string `yaml:"scheme" json:"scheme"`
	// Header names the request header that carries the raw secret. Only the
	// header scheme declares it.
	Header string `yaml:"header,omitempty" json:"header,omitempty"`
}

type StudioCommandParameter struct {
	Name     string `yaml:"name" json:"name"`
	Location string `yaml:"location" json:"location"`
	Target   string `yaml:"target" json:"target"`
}

type StudioSetup struct {
	Entrypoint          string   `yaml:"entrypoint" json:"entrypoint"`
	HostAPIRange        string   `yaml:"hostApiRange" json:"hostApiRange"`
	BackendCapabilities []string `yaml:"backendCapabilities" json:"backendCapabilities"`
	MockScenarios       []string `yaml:"mockScenarios" json:"mockScenarios"`
	Icon                string   `yaml:"icon" json:"icon"`
}

type StudioUnit struct {
	ID                  string           `yaml:"id" json:"id"`
	GoName              string           `yaml:"goName" json:"goName"`
	Description         string           `yaml:"description" json:"description"`
	BackendCapabilities []string         `yaml:"backendCapabilities,omitempty" json:"backendCapabilities,omitempty"`
	Inputs              []StudioUnitPort `yaml:"inputs,omitempty" json:"inputs,omitempty"`
	Outputs             []StudioUnitPort `yaml:"outputs" json:"outputs"`
}

type StudioUnitPort struct {
	Name   string `yaml:"name" json:"name"`
	GoName string `yaml:"goName" json:"goName"`
	Type   string `yaml:"type" json:"type"`
}

type Codegen struct {
	Go GoCodegen `yaml:"go" json:"go"`
	// ModelCatalog generates native clients for the bounded model-list protocol.
	ModelCatalog *ModelCatalogCodegen `yaml:"modelCatalog,omitempty" json:"modelCatalog,omitempty"`
}

// ModelCatalogCodegen selects a bearer-authenticated GET of an OpenAI-compatible model catalog.
type ModelCatalogCodegen struct {
	// JSONContentType sends the application/json Content-Type required by some model-list APIs.
	JSONContentType bool `yaml:"jsonContentType,omitempty" json:"jsonContentType,omitempty"`
	// ConnectorResponse delegates response validation and output projection to the connector package.
	ConnectorResponse bool `yaml:"connectorResponse,omitempty" json:"connectorResponse,omitempty"`
	// ObjectTags specifies the list and model type tags: lowercase (default), uppercase, or absent.
	ObjectTags string `yaml:"objectTags,omitempty" json:"objectTags,omitempty"`
	// MaxKeyBytes bounds the bearer credential in bytes. Zero uses 1024.
	MaxKeyBytes int `yaml:"maxKeyBytes,omitempty" json:"maxKeyBytes,omitempty"`
	// ReadRejectedBody applies the response size limit before classifying a definitive HTTP rejection.
	ReadRejectedBody bool `yaml:"readRejectedBody,omitempty" json:"readRejectedBody,omitempty"`
	// ValidationStatuses identifies definitive provider HTTP rejections classified as input validation failures.
	ValidationStatuses []int `yaml:"validationStatuses,omitempty" json:"validationStatuses,omitempty"`
	// Endpoint is the default HTTPS model-list URL.
	Endpoint string `yaml:"endpoint" json:"endpoint"`
	// KeyPrefix is the required API key prefix, or empty for any nonempty visible ASCII key.
	KeyPrefix string `yaml:"keyPrefix,omitempty" json:"keyPrefix,omitempty"`
	// ProviderLabel identifies the provider in safe error messages.
	ProviderLabel string `yaml:"providerLabel" json:"providerLabel"`
}

type GoCodegen struct {
	Package string `yaml:"package" json:"package"`
}

type Configuration struct {
	Fields []Field `yaml:"fields" json:"fields"`
}

const maximumAuthMethodLabelLength = 32

type Auth struct {
	Type           string              `yaml:"type,omitempty" json:"type,omitempty"`
	ConnectionKind string              `yaml:"connectionKind,omitempty" json:"connectionKind,omitempty"`
	Fields         []Field             `yaml:"fields,omitempty" json:"fields,omitempty"`
	Guide          *AuthorizationGuide `yaml:"guide,omitempty" json:"guide,omitempty"`
	OAuth2         *OAuth2             `yaml:"oauth2,omitempty" json:"oauth2,omitempty"`
	// ClientCredentials declares how an apiKey connection mints its access token with the client credentials grant.
	ClientCredentials *ClientCredentialsGrant `yaml:"clientCredentials,omitempty" json:"clientCredentials,omitempty"`
	// ServiceAccount declares how a serviceAccount connection mints its access token.
	ServiceAccount *ServiceAccount `yaml:"serviceAccount,omitempty" json:"serviceAccount,omitempty"`
	// Refreshable declares that the connector renews expiring credentials, such as with an OAuth
	// refresh token, client credentials, or a signed JWT assertion. Generated code then requires a
	// refreshing credential provider, so wiring a connector without refresh does not compile.
	Refreshable bool `yaml:"refreshable,omitempty" json:"refreshable,omitempty"`
	// MethodLabel is the singular noun, such as Provider, that setup UI uses for a method.
	MethodLabel   string `yaml:"methodLabel,omitempty" json:"methodLabel,omitempty"`
	DefaultMethod string `yaml:"defaultMethod,omitempty" json:"defaultMethod,omitempty"`
	// Methods are alternative authentication models; each connection selects exactly one.
	Methods []AuthMethod `yaml:"methods,omitempty" json:"methods,omitempty"`
}

type AuthMethod struct {
	ID             string  `yaml:"id" json:"id"`
	DisplayName    string  `yaml:"displayName" json:"displayName"`
	Description    string  `yaml:"description" json:"description"`
	Recommended    bool    `yaml:"recommended,omitempty" json:"recommended,omitempty"`
	Type           string  `yaml:"type" json:"type"`
	ConnectionKind string  `yaml:"connectionKind" json:"connectionKind"`
	Fields         []Field `yaml:"fields" json:"fields"`
	// Configuration holds non-secret fields that apply only while this method is selected.
	Configuration *Configuration      `yaml:"configuration,omitempty" json:"configuration,omitempty"`
	Guide         *AuthorizationGuide `yaml:"guide,omitempty" json:"guide,omitempty"`
	OAuth2        *OAuth2             `yaml:"oauth2,omitempty" json:"oauth2,omitempty"`
	// ClientCredentials declares how an apiKey connection mints its access token with the client credentials grant.
	ClientCredentials *ClientCredentialsGrant `yaml:"clientCredentials,omitempty" json:"clientCredentials,omitempty"`
	// ServiceAccount declares how a serviceAccount connection mints its access token.
	ServiceAccount *ServiceAccount `yaml:"serviceAccount,omitempty" json:"serviceAccount,omitempty"`
}

type AuthorizationGuide struct {
	StartURL string   `yaml:"startURL" json:"startURL"`
	Steps    []string `yaml:"steps" json:"steps"`
}

type OAuth2 struct {
	AuthorizationEndpoint ValueSource `yaml:"authorizationEndpoint" json:"authorizationEndpoint"`
	TokenEndpoint         ValueSource `yaml:"tokenEndpoint" json:"tokenEndpoint"`
	// TokenEndpointNetworkPolicy restricts resolved token endpoint addresses for a configurable OAuth server.
	TokenEndpointNetworkPolicy string                      `yaml:"tokenEndpointNetworkPolicy,omitempty" json:"tokenEndpointNetworkPolicy,omitempty"`
	AuthorizationParameters    map[string]string           `yaml:"authorizationParameters,omitempty" json:"authorizationParameters,omitempty"`
	ClientIDCredential         string                      `yaml:"clientIDCredential,omitempty" json:"clientIDCredential,omitempty"`
	ClientSecretCredential     string                      `yaml:"clientSecretCredential,omitempty" json:"clientSecretCredential,omitempty"`
	Scopes                     ValueSource                 `yaml:"scopes" json:"scopes"`
	UserScopes                 []string                    `yaml:"userScopes,omitempty" json:"userScopes,omitempty"`
	CredentialMappings         []OAuthCredentialMapping    `yaml:"credentialMappings,omitempty" json:"credentialMappings,omitempty"`
	CredentialDerivations      []OAuthCredentialDerivation `yaml:"credentialDerivations,omitempty" json:"credentialDerivations,omitempty"`
	PKCE                       bool                        `yaml:"pkce" json:"pkce"`
	Protocol                   string                      `yaml:"protocol,omitempty" json:"protocol,omitempty"`
	OIDC                       *OIDC                       `yaml:"oidc,omitempty" json:"oidc,omitempty"`
	// TokenEndpointAuthMethod is how token requests present the client: client_secret_post when nil, or a value
	// source that resolves to client_secret_post or client_secret_basic. A connection without a client secret
	// sends only client_id, as a public client.
	TokenEndpointAuthMethod *ValueSource `yaml:"tokenEndpointAuthMethod,omitempty" json:"tokenEndpointAuthMethod,omitempty"`
	// TokenRequestEncoding is the token request body: form when empty, or json.
	TokenRequestEncoding string `yaml:"tokenRequestEncoding,omitempty" json:"tokenRequestEncoding,omitempty"`
	// Refresh declares how a host refreshes the access token with the stored refresh token. Its defaults apply when
	// the method maps a refresh token without declaring it.
	Refresh *OAuthRefresh `yaml:"refresh,omitempty" json:"refresh,omitempty"`
}

type OAuthCredentialMapping struct {
	Credential string `yaml:"credential" json:"credential"`
	Source     string `yaml:"source" json:"source"`
}

type OAuthCredentialDerivation struct {
	Credential string      `yaml:"credential" json:"credential"`
	Endpoint   ValueSource `yaml:"endpoint" json:"endpoint"`
	Source     string      `yaml:"source" json:"source"`
	VerifiedBy string      `yaml:"verifiedBy,omitempty" json:"verifiedBy,omitempty"`
}

type OIDC struct {
	Issuer            ValueSource `yaml:"issuer" json:"issuer"`
	DiscoveryEndpoint ValueSource `yaml:"discoveryEndpoint" json:"discoveryEndpoint"`
	UserInfoEndpoint  ValueSource `yaml:"userInfoEndpoint" json:"userInfoEndpoint"`
	NonceRequired     bool        `yaml:"nonceRequired" json:"nonceRequired"`
}

type Field struct {
	Name        string   `yaml:"name" json:"name"`
	GoName      string   `yaml:"goName" json:"goName"`
	Type        string   `yaml:"type" json:"type"`
	Description string   `yaml:"description" json:"description"`
	Required    bool     `yaml:"required" json:"required"`
	Default     any      `yaml:"default,omitempty" json:"default,omitempty"`
	Enum        []string `yaml:"enum,omitempty" json:"enum,omitempty"`
	// StudioUnit renders a spec.configuration field with a Studio unit once the connection is saved.
	StudioUnit *FieldStudioUnit `yaml:"studioUnit,omitempty" json:"studioUnit,omitempty"`
}

// FieldStudioUnit names a declared Studio unit and the output port that writes the field.
type FieldStudioUnit struct {
	Unit string `yaml:"unit" json:"unit"`
	Port string `yaml:"port" json:"port"`
}

type Operation struct {
	Name          string            `yaml:"name" json:"name"`
	GoName        string            `yaml:"goName" json:"goName"`
	InputType     string            `yaml:"inputType" json:"inputType"`
	OutputType    string            `yaml:"outputType" json:"outputType"`
	Kind          string            `yaml:"kind" json:"kind"`
	Description   string            `yaml:"description" json:"description"`
	Idempotency   string            `yaml:"idempotency" json:"idempotency"`
	Branches      []OperationBranch `yaml:"branches" json:"branches"`
	Progress      []string          `yaml:"progress,omitempty" json:"progress,omitempty"`
	Authorization string            `yaml:"authorization,omitempty" json:"authorization,omitempty"`
	Execution     Execution         `yaml:"execution" json:"execution"`
	// Pagination names a query's listing cursor fields; generated mocks follow it across pages.
	Pagination *Pagination `yaml:"pagination,omitempty" json:"pagination,omitempty"`
	// Mocks are the maintained outcomes that the generated mock package offers to application tests.
	Mocks []OperationMock `yaml:"mocks,omitempty" json:"mocks,omitempty"`
	// MockChecks name connector functions that validate mock requests and scripted answers.
	MockChecks *MockChecks `yaml:"mockChecks,omitempty" json:"mockChecks,omitempty"`
	// Agent records the review of this operation for agent use; nil means it is not offered to agents.
	Agent *OperationAgent `yaml:"agent,omitempty" json:"agent,omitempty"`
}

// OperationAgentApprovalRecommended asks an agent host to stop for a person before the call runs.
const OperationAgentApprovalRecommended = "recommended"

// OperationAgentRetrySafe says a repeat with the same Call ID cannot make a second effect.
const OperationAgentRetrySafe = "safe"

// OperationAgent is an author's review of one operation for use as an agent tool.
type OperationAgent struct {
	// Exposed offers the operation to agents when true. False records a review that declined it.
	Exposed *bool `yaml:"exposed" json:"exposed"`
	// Approval is recommended for a high-risk operation. Empty leaves the decision to the agent host.
	Approval string `yaml:"approval,omitempty" json:"approval,omitempty"`
	// Retry is safe when repeating a Mutation with the same Call ID, inside the operation's own Execute
	// retry policy, cannot make a second effect. Empty means a repeat may not be safe.
	Retry string `yaml:"retry,omitempty" json:"retry,omitempty"`
	// Description replaces the operation description for a model choosing a tool.
	Description string `yaml:"description,omitempty" json:"description,omitempty"`
	// Branches classifies optional branches for an agent host by whether the operation's effect may
	// have happened. An agent host treats an unlisted optional Mutation branch as unknown.
	Branches map[string]string `yaml:"branches,omitempty" json:"branches,omitempty"`
}

// OperationAgentBranchRejected says the call changed nothing: the provider or connector refused it.
const OperationAgentBranchRejected = "rejected"

// OperationAgentBranchUnknown says the operation's effect may have happened.
const OperationAgentBranchUnknown = "unknown"

func validateOperationAgent(operation Operation) []string {
	if operation.Agent == nil {
		return nil
	}
	if operation.Agent.Exposed == nil {
		return []string{operation.Name + ": agent.exposed is required"}
	}
	var problems []string
	if operation.Agent.Approval != "" && operation.Agent.Approval != OperationAgentApprovalRecommended {
		problems = append(problems, operation.Name+": agent.approval must be recommended")
	}
	if operation.Agent.Retry != "" && operation.Agent.Retry != OperationAgentRetrySafe {
		problems = append(problems, operation.Name+": agent.retry must be safe")
	}
	if operation.Agent.Retry != "" && operation.Kind != "mutation" {
		problems = append(problems, operation.Name+": agent.retry is only for mutations")
	}
	if operation.Agent.Description != "" && strings.TrimSpace(operation.Agent.Description) == "" {
		problems = append(problems, operation.Name+": agent.description must not be blank")
	}
	if !*operation.Agent.Exposed && (operation.Agent.Approval != "" || operation.Agent.Retry != "" || operation.Agent.Description != "" || len(operation.Agent.Branches) > 0) {
		problems = append(problems, operation.Name+": agent.approval, agent.retry, agent.description, and agent.branches require agent.exposed to be true")
	}
	return append(problems, validateOperationAgentBranches(operation)...)
}

// The happy-path branch is the success, so only optional branches carry a classification.
func validateOperationAgentBranches(operation Operation) []string {
	optionalBranches := make(map[string]bool, len(operation.Branches))
	for _, branch := range operation.Branches {
		optionalBranches[branch.ID] = branch.Optional
	}
	branchIDs := make([]string, 0, len(operation.Agent.Branches))
	for branchID := range operation.Agent.Branches {
		branchIDs = append(branchIDs, branchID)
	}
	sort.Strings(branchIDs)
	var problems []string
	for _, branchID := range branchIDs {
		isOptional, exists := optionalBranches[branchID]
		switch {
		case !exists:
			problems = append(problems, operation.Name+": agent.branches."+branchID+" is not a branch of the operation")
		case !isOptional:
			problems = append(problems, operation.Name+": agent.branches."+branchID+" is the happy-path branch; classify only optional branches")
		}
		switch classification := operation.Agent.Branches[branchID]; {
		case classification == OperationAgentBranchUnknown && operation.Kind != "mutation":
			problems = append(problems, operation.Name+": agent.branches."+branchID+" unknown is only for mutations")
		case classification != OperationAgentBranchRejected && classification != OperationAgentBranchUnknown:
			problems = append(problems, operation.Name+": agent.branches."+branchID+" must be rejected or unknown")
		case branchID == "uncertain" && classification == OperationAgentBranchRejected:
			problems = append(problems, operation.Name+": agent.branches.uncertain must be unknown; the write may have taken effect")
		}
	}
	return problems
}

// MockChecks names exported functions in the connector package for generated mock validation.
type MockChecks struct {
	// RequestFunction takes the operation input and returns *sdkgo.Failure, or nil for a valid request.
	RequestFunction string `yaml:"requestFunction,omitempty" json:"requestFunction,omitempty"`
	// Answer checks an output on one branch against the operation input.
	Answer *MockAnswerCheck `yaml:"answer,omitempty" json:"answer,omitempty"`
}

// MockAnswerCheck names a declared branch and connector function that checks its output.
type MockAnswerCheck struct {
	// Branch is the declared branch whose scripted output is checked.
	Branch string `yaml:"branch" json:"branch"`
	// Function names an exported connector function accepting the input and output.
	Function string `yaml:"function" json:"function"`
}

type Trigger struct {
	Name              string `yaml:"name" json:"name"`
	GoName            string `yaml:"goName" json:"goName"`
	EventType         string `yaml:"eventType" json:"eventType"`
	ConfigurationType string `yaml:"configurationType" json:"configurationType"`
	Description       string `yaml:"description" json:"description"`
}

type OperationBranch struct {
	ID          string `yaml:"id" json:"id"`
	GoName      string `yaml:"goName" json:"goName"`
	Description string `yaml:"description" json:"description"`
	Optional    bool   `yaml:"optional,omitempty" json:"optional,omitempty"`
	// Retired marks a released branch the connector no longer selects; removing it would break applications.
	Retired bool `yaml:"retired,omitempty" json:"retired,omitempty"`
	// RetiredReason says why a retired branch is no longer selected and what is selected instead.
	RetiredReason string `yaml:"retiredReason,omitempty" json:"retiredReason,omitempty"`
}

type Execution struct {
	ExecuteMethodTimeout string `yaml:"executeMethodTimeout" json:"executeMethodTimeout"`
	HeartbeatTimeout     string `yaml:"heartbeatTimeout,omitempty" json:"heartbeatTimeout,omitempty"`
	Durability           string `yaml:"durability" json:"durability"`
	// DispatchFence requires sync Execute durability for heartbeat checkpoint visibility.
	DispatchFence bool   `yaml:"dispatchFence,omitempty" json:"dispatchFence,omitempty"`
	Retry         *Retry `yaml:"retry,omitempty" json:"retry,omitempty"`
	// RepeatOnUnknown is safe, limited, or unsafe; empty takes Operation.ResolvedRepeatOnUnknown's default.
	RepeatOnUnknown string `yaml:"repeatOnUnknown,omitempty" json:"repeatOnUnknown,omitempty"`
	// MaxSends caps possibly effective sends of a limited Mutation's Call ID, from 2 to 10; zero means 3.
	MaxSends int32 `yaml:"maxSends,omitempty" json:"maxSends,omitempty"`
}

const (
	// RepeatOnUnknownSafe repeats an unknown outcome within the Step retry policy.
	RepeatOnUnknownSafe = "safe"
	// RepeatOnUnknownLimited reads back, then resends while possible sends stay below maxSends.
	RepeatOnUnknownLimited = "limited"
	// RepeatOnUnknownUnsafe reads back only and never resends; adding one requires an owner-reviewed issue.
	RepeatOnUnknownUnsafe = "unsafe"
	// DefaultLimitedMaxSends is the send cap of a limited operation that omits execution.maxSends.
	DefaultLimitedMaxSends int32 = 3
	// MinimumLimitedMaxSends is the smallest execution.maxSends; one send would never resend.
	MinimumLimitedMaxSends int32 = 2
	// MaximumLimitedMaxSends is the largest execution.maxSends, equal to sdkgo.MaxSendsCeiling.
	MaximumLimitedMaxSends int32 = 10
)

// ResolvedRepeatOnUnknown returns execution.repeatOnUnknown, or its default when omitted: safe for a
// Query, safe for a Mutation whose agent.retry is safe, and limited for every other Mutation.
func (operation Operation) ResolvedRepeatOnUnknown() string {
	switch {
	case operation.Execution.RepeatOnUnknown != "":
		return operation.Execution.RepeatOnUnknown
	case operation.Kind != "mutation":
		return RepeatOnUnknownSafe
	case operation.Agent != nil && operation.Agent.Retry == OperationAgentRetrySafe:
		return RepeatOnUnknownSafe
	default:
		return RepeatOnUnknownLimited
	}
}

// ResolvedMaxSends returns the send cap of a limited operation: execution.maxSends, or
// DefaultLimitedMaxSends when omitted. It is zero for every other tier.
func (operation Operation) ResolvedMaxSends() int32 {
	if operation.ResolvedRepeatOnUnknown() != RepeatOnUnknownLimited {
		return 0
	}
	if operation.Execution.MaxSends == 0 {
		return DefaultLimitedMaxSends
	}
	return operation.Execution.MaxSends
}

func validateOperationRepeatOnUnknown(operation Operation) []string {
	var problems []string
	execution := operation.Execution
	switch execution.RepeatOnUnknown {
	case "", RepeatOnUnknownSafe, RepeatOnUnknownLimited, RepeatOnUnknownUnsafe:
	default:
		problems = append(problems, operation.Name+": execution.repeatOnUnknown must be safe, limited, or unsafe")
	}
	if operation.Kind == "query" && execution.RepeatOnUnknown != "" && execution.RepeatOnUnknown != RepeatOnUnknownSafe {
		problems = append(problems, operation.Name+": a query's execution.repeatOnUnknown may only be safe")
	}
	resolved := operation.ResolvedRepeatOnUnknown()
	if execution.MaxSends != 0 {
		if resolved != RepeatOnUnknownLimited {
			problems = append(problems, operation.Name+": execution.maxSends requires execution.repeatOnUnknown limited")
		} else if execution.MaxSends < MinimumLimitedMaxSends || execution.MaxSends > MaximumLimitedMaxSends {
			problems = append(problems, fmt.Sprintf("%s: execution.maxSends must be within %d through %d", operation.Name, MinimumLimitedMaxSends, MaximumLimitedMaxSends))
		}
	}
	if operation.Agent != nil && operation.Agent.Retry == OperationAgentRetrySafe && resolved != RepeatOnUnknownSafe {
		problems = append(problems, operation.Name+": agent.retry safe requires execution.repeatOnUnknown safe")
	}
	return problems
}

// Retry declares a Connector Step Execute retry policy.
type Retry struct {
	InitialInterval    string  `yaml:"initialInterval" json:"initialInterval"`
	BackoffCoefficient float64 `yaml:"backoffCoefficient" json:"backoffCoefficient"`
	MaximumInterval    string  `yaml:"maximumInterval" json:"maximumInterval"`
	MaximumAttempts    int32   `yaml:"maximumAttempts" json:"maximumAttempts"`
	TotalDuration      string  `yaml:"totalDuration" json:"totalDuration"`
	// Reason is required when attempts are bounded or total duration is under one hour.
	Reason *RetryReason `yaml:"reason,omitempty" json:"reason,omitempty"`
}

// RetryReason explains a policy that limits attempts or runs for less than one hour.
type RetryReason struct {
	// Kind is billedOperation, personWaiting, or duplicateWriteRisk.
	Kind string `yaml:"kind" json:"kind"`
	// Explanation is a sentence specific to the operation's shorter policy.
	Explanation string `yaml:"explanation" json:"explanation"`
}

var (
	namePattern              = regexp.MustCompile(`^[a-z][a-z0-9-]{1,62}$`)
	operationPattern         = regexp.MustCompile(`^[a-z][A-Za-z0-9]+$`)
	authMethodIDPattern      = regexp.MustCompile(`^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`)
	goNamePattern            = regexp.MustCompile(`^[A-Z][A-Za-z0-9]*$`)
	fieldNamePattern         = regexp.MustCompile(`^[a-z][A-Za-z0-9_]*$`)
	capabilityPattern        = regexp.MustCompile(`^[a-z][a-z0-9]*(\.[a-z][a-z0-9-]*)+$`)
	mockScenarioPattern      = regexp.MustCompile(`^[a-z][a-z0-9-]*$`)
	versionPattern           = regexp.MustCompile(`^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$`)
	pythonPackagePattern     = regexp.MustCompile(`^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`)
	typeScriptPackagePattern = regexp.MustCompile(`^@[a-z][a-z0-9-]*/[a-z][a-z0-9-]*$`)
	javaPackagePattern       = regexp.MustCompile(`^io\.superdurable:[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`)
	rustPackagePattern       = regexp.MustCompile(`^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`)
	// httpHeaderTokenPattern is the RFC 7230 token grammar for header field names.
	httpHeaderTokenPattern = regexp.MustCompile("^[!#$%&'*+.^_`|~0-9A-Za-z-]+$")
	// studioCommandHeaderValuePattern is printable ASCII without surrounding spaces.
	studioCommandHeaderValuePattern = regexp.MustCompile(`^[\x21-\x7E](?:[\x20-\x7E]*[\x21-\x7E])?$`)
)

const maximumStudioCommandFixedHeaderValueLength = 256

// reservedAuthMethodNames are the credential wire and Go names that carry the selected method.
var reservedAuthMethodNames = map[string]bool{"auth_method": true, "AuthMethodID": true}

// studioCommandReservedHeaders are lowercase names the Dex Web broker, the
// transport, or routing intermediaries own.
var studioCommandReservedHeaders = map[string]bool{
	"accept": true, "connection": true, "content-length": true, "cookie": true,
	"forwarded": true, "host": true, "keep-alive": true, "origin": true,
	"referer": true, "set-cookie": true, "te": true, "trailer": true,
	"transfer-encoding": true, "upgrade": true,
	"x-http-method": true, "x-http-method-override": true, "x-method-override": true,
}

func Decode(reader io.Reader) (Manifest, error) {
	contents, err := io.ReadAll(reader)
	if err != nil {
		return Manifest{}, fmt.Errorf("read manifest: %w", err)
	}
	decoder := yaml.NewDecoder(bytes.NewReader(contents))
	decoder.KnownFields(true)
	var manifest Manifest
	if err := decoder.Decode(&manifest); err != nil {
		return Manifest{}, fmt.Errorf("decode manifest: %w", err)
	}
	if err := requireDeclaredOAuthPKCE(contents); err != nil {
		return Manifest{}, err
	}
	manifest.setImplicitAuthDefaults()
	if err := manifest.Validate(); err != nil {
		return Manifest{}, err
	}
	for index := range manifest.Spec.Operations {
		sort.Strings(manifest.Spec.Operations[index].Progress)
	}
	return manifest, nil
}

// requireDeclaredOAuthPKCE rejects oauth2 without pkce, matching the JSON Schema; a bool cannot tell omitted from false.
func requireDeclaredOAuthPKCE(contents []byte) error {
	var document yaml.Node
	if err := yaml.Unmarshal(contents, &document); err != nil {
		return fmt.Errorf("decode manifest: %w", err)
	}
	if len(document.Content) == 0 {
		return nil
	}
	auth := yamlMappingValue(yamlMappingValue(document.Content[0], "spec"), "auth")
	var problems []string
	if oauth := yamlMappingValue(auth, "oauth2"); oauth != nil && yamlMappingValue(oauth, "pkce") == nil {
		problems = append(problems, "spec.auth oauth2 requires pkce")
	}
	if methods := yamlMappingValue(auth, "methods"); methods != nil && methods.Kind == yaml.SequenceNode {
		for index, method := range methods.Content {
			if oauth := yamlMappingValue(method, "oauth2"); oauth != nil && yamlMappingValue(oauth, "pkce") == nil {
				methodID := ""
				if idNode := yamlMappingValue(method, "id"); idNode != nil {
					methodID = idNode.Value
				}
				problems = append(problems, fmt.Sprintf("spec.auth method %s (index %d) oauth2 requires pkce", methodID, index))
			}
		}
	}
	if len(problems) > 0 {
		return fmt.Errorf("invalid connector manifest: %s", strings.Join(problems, "; "))
	}
	return nil
}

// yamlMappingValue returns the value node for key, or nil when node is not a mapping or lacks key.
func yamlMappingValue(node *yaml.Node, key string) *yaml.Node {
	if node == nil || node.Kind != yaml.MappingNode {
		return nil
	}
	for index := 0; index+1 < len(node.Content); index += 2 {
		if node.Content[index].Value == key {
			return node.Content[index+1]
		}
	}
	return nil
}

func (manifest *Manifest) setImplicitAuthDefaults() {
	if manifest.Spec.Auth.OAuth2 != nil && manifest.Spec.Auth.OAuth2.Protocol == "" {
		manifest.Spec.Auth.OAuth2.Protocol = "oauth2"
	}
	for index := range manifest.Spec.Auth.Methods {
		method := &manifest.Spec.Auth.Methods[index]
		if method.OAuth2 != nil && method.OAuth2.Protocol == "" {
			method.OAuth2.Protocol = "oauth2"
		}
	}
	if len(manifest.Spec.Auth.Methods) > 0 {
		manifest.Spec.Auth.Fields = manifest.Spec.Auth.allFields()
	}
	for index := range manifest.Spec.Operations {
		if manifest.Spec.Operations[index].Authorization != "" {
			continue
		}
		if !manifest.Spec.Auth.requiresAuthorization() {
			manifest.Spec.Operations[index].Authorization = "none"
		} else {
			manifest.Spec.Operations[index].Authorization = "required"
		}
	}
}

func (auth Auth) requiresAuthorization() bool {
	if len(auth.Methods) == 0 {
		return auth.Type != "none"
	}
	for _, method := range auth.Methods {
		if method.Type != "none" {
			return true
		}
	}
	return false
}

// singleMethod returns a spec.auth without methods as its one method, whose ID is empty.
func (auth Auth) singleMethod() AuthMethod {
	return AuthMethod{
		Type: auth.Type, ConnectionKind: auth.ConnectionKind, Fields: auth.Fields, Guide: auth.Guide, OAuth2: auth.OAuth2,
		ClientCredentials: auth.ClientCredentials, ServiceAccount: auth.ServiceAccount,
	}
}

func (auth Auth) allFields() []Field {
	if len(auth.Methods) == 0 {
		return auth.Fields
	}
	fields := make([]Field, 0)
	seen := make(map[string]bool)
	for _, method := range auth.Methods {
		for _, field := range method.Fields {
			if seen[field.Name] {
				continue
			}
			field.Required = false
			fields = append(fields, field)
			seen[field.Name] = true
		}
	}
	return fields
}

func (manifest Manifest) Validate() error {
	var problems []string
	if manifest.APIVersion != APIVersion {
		problems = append(problems, "apiVersion must be "+APIVersion)
	}
	if mapsRefreshToken(manifest.Spec.Auth) && !manifest.Spec.Auth.Refreshable {
		problems = append(problems, "spec.auth.refreshable must be true when an OAuth flow stores a refresh token")
	}
	if mintsAccessToken(manifest.Spec.Auth) && !manifest.Spec.Auth.Refreshable {
		problems = append(problems, "spec.auth.refreshable must be true when a method declares clientCredentials or serviceAccount.jwtBearer")
	}
	if manifest.Spec.Auth.Refreshable && !mapsRefreshToken(manifest.Spec.Auth) && !mintsAccessToken(manifest.Spec.Auth) {
		problems = append(problems, "spec.auth.refreshable requires a method that maps a refresh token or declares clientCredentials or serviceAccount.jwtBearer, so a host knows how to refresh it")
	}
	if manifest.Kind != "Connector" {
		problems = append(problems, "kind must be Connector")
	}
	if !namePattern.MatchString(manifest.Metadata.Name) {
		problems = append(problems, "metadata.name must be DNS-like and 2-63 characters")
	}
	if strings.TrimSpace(manifest.Metadata.DisplayName) == "" || strings.TrimSpace(manifest.Metadata.Description) == "" {
		problems = append(problems, "metadata.displayName and metadata.description are required")
	}
	if strings.TrimSpace(manifest.Metadata.Company) == "" {
		problems = append(problems, "metadata.company is required")
	}
	problems = append(problems, validateMetadataCategories(manifest.Metadata.Categories)...)
	if !versionPattern.MatchString(manifest.Metadata.Version) {
		problems = append(problems, "metadata.version must be a stable semantic version with a v prefix")
	}
	if manifest.Spec.Languages != nil {
		if language := manifest.Spec.Languages.Python; language != nil {
			if !versionPattern.MatchString(language.Version) {
				problems = append(problems, "spec.languages.python.version must be a stable semantic version with a v prefix")
			}
			if language.Package != "" && !pythonPackagePattern.MatchString(language.Package) {
				problems = append(problems, "spec.languages.python.package must be a normalized PyPI distribution name")
			}
			if language.TimestampFormat != "" && language.TimestampFormat != "rfc3339Nano" {
				problems = append(problems, "spec.languages.python.timestampFormat must be rfc3339Nano")
			}
			problems = append(problems, validateLanguageCapabilities("python", language, manifest.Spec)...)
		}
		if language := manifest.Spec.Languages.TypeScript; language != nil {
			if language.TimestampFormat != "" {
				problems = append(problems, "spec.languages.typescript.timestampFormat is Python-only")
			}
			if !versionPattern.MatchString(language.Version) {
				problems = append(problems, "spec.languages.typescript.version must be a stable semantic version with a v prefix")
			}
			if language.Package != "" && !typeScriptPackagePattern.MatchString(language.Package) {
				problems = append(problems, "spec.languages.typescript.package must be a scoped npm package name")
			}
			problems = append(problems, validateLanguageCapabilities("typescript", language, manifest.Spec)...)
		}
		for _, language := range []struct {
			name           string
			declaration    *LanguagePackage
			packagePattern *regexp.Regexp
			packageFormat  string
		}{
			{name: "java", declaration: manifest.Spec.Languages.Java, packagePattern: javaPackagePattern,
				packageFormat: "an io.superdurable:<artifactId> Maven coordinate"},
			{name: "rust", declaration: manifest.Spec.Languages.Rust, packagePattern: rustPackagePattern,
				packageFormat: "a lowercase kebab-case crates.io crate name"},
		} {
			if language.declaration == nil {
				continue
			}
			if language.declaration.TimestampFormat != "" {
				problems = append(problems, "spec.languages."+language.name+".timestampFormat is Python-only")
			}
			if !versionPattern.MatchString(language.declaration.Version) {
				problems = append(problems, "spec.languages."+language.name+".version must be a stable semantic version with a v prefix")
			}
			if language.declaration.Package != "" && !language.packagePattern.MatchString(language.declaration.Package) {
				problems = append(problems, "spec.languages."+language.name+".package must be "+language.packageFormat)
			}
			problems = append(problems, validateLanguageCapabilities(language.name, language.declaration, manifest.Spec)...)
		}
	}
	if strings.TrimSpace(manifest.Spec.Provider) == "" {
		problems = append(problems, "spec.provider is required")
	}
	if !regexp.MustCompile(`^[a-z][a-z0-9]*$`).MatchString(manifest.Spec.Codegen.Go.Package) {
		problems = append(problems, "spec.codegen.go.package must be a Go package name")
	}
	if protocol := manifest.Spec.Codegen.ModelCatalog; protocol != nil {
		if !slices.Contains([]string{"", "lowercase", "uppercase", "absent"}, protocol.ObjectTags) {
			problems = append(problems, "spec.codegen.modelCatalog.objectTags must be lowercase, uppercase, or absent")
		}
		if protocol.MaxKeyBytes < 0 || protocol.MaxKeyBytes > 8192 {
			problems = append(problems, "spec.codegen.modelCatalog.maxKeyBytes must be between zero and 8192")
		}
		seenStatuses := map[int]bool{}
		for _, status := range protocol.ValidationStatuses {
			if status < 400 || status > 499 || slices.Contains([]int{401, 403, 408, 429}, status) || seenStatuses[status] {
				problems = append(problems, "spec.codegen.modelCatalog.validationStatuses requires unique definitive 4xx statuses other than 401 and 403")
			}
			seenStatuses[status] = true
		}
		endpoint, err := url.Parse(protocol.Endpoint)
		if err != nil || endpoint.Scheme != "https" || endpoint.Hostname() == "" || endpoint.Path == "" || endpoint.User != nil || endpoint.RawQuery != "" || endpoint.Fragment != "" {
			problems = append(problems, "spec.codegen.modelCatalog.endpoint must be a fixed HTTPS URL with a path")
		}
		if !regexp.MustCompile(`^[A-Za-z0-9._-]*$`).MatchString(protocol.KeyPrefix) || !regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9 ._-]*$`).MatchString(protocol.ProviderLabel) {
			problems = append(problems, "spec.codegen.modelCatalog requires a printable provider label and an alphanumeric key prefix with optional punctuation")
		}
	}
	problems = append(problems, validateFields("configuration", manifest.Spec.Configuration.Fields, false)...)
	if len(manifest.Spec.Auth.Methods) == 0 {
		problems = append(problems, validateAuthMethod("spec.auth", manifest.Spec.Auth.singleMethod(), manifest.Spec.Configuration.Fields)...)
		if manifest.Spec.Auth.MethodLabel != "" {
			problems = append(problems, "spec.auth.methodLabel requires spec.auth methods")
		}
	} else {
		problems = append(problems, validateAuthMethodLabel(manifest.Spec.Auth.MethodLabel)...)
		if manifest.Spec.Auth.Type != "" || manifest.Spec.Auth.ConnectionKind != "" || manifest.Spec.Auth.Guide != nil || manifest.Spec.Auth.OAuth2 != nil ||
			manifest.Spec.Auth.ClientCredentials != nil || manifest.Spec.Auth.ServiceAccount != nil {
			problems = append(problems, "spec.auth methods cannot be combined with legacy auth fields")
		}
		seenMethodIDs := make(map[string]bool, len(manifest.Spec.Auth.Methods))
		seenCredentialFields := make(map[string]Field)
		recommendedMethods := 0
		for _, method := range manifest.Spec.Auth.Methods {
			if !authMethodIDPattern.MatchString(method.ID) || seenMethodIDs[method.ID] {
				problems = append(problems, "spec.auth method IDs must be unique lowercase kebab-case values")
			}
			seenMethodIDs[method.ID] = true
			if strings.TrimSpace(method.DisplayName) == "" || strings.TrimSpace(method.Description) == "" {
				problems = append(problems, "spec.auth method "+method.ID+" requires displayName and description")
			}
			if method.Recommended {
				recommendedMethods++
			}
			problems = append(problems, validateAuthMethod("spec.auth method "+method.ID, method, manifest.Spec.Configuration.Fields)...)
			for _, field := range method.Fields {
				if reservedAuthMethodNames[field.Name] || reservedAuthMethodNames[field.GoName] {
					problems = append(problems, "auth_method and AuthMethodID are reserved for the selected auth method")
				}
				if existing, found := seenCredentialFields[field.Name]; found && (existing.GoName != field.GoName || existing.Type != field.Type) {
					problems = append(problems, "credential fields shared by auth methods must use the same goName and type")
				}
				seenCredentialFields[field.Name] = field
			}
		}
		if manifest.Spec.Auth.DefaultMethod == "" || !seenMethodIDs[manifest.Spec.Auth.DefaultMethod] {
			problems = append(problems, "spec.auth.defaultMethod must identify a declared auth method")
		}
		if recommendedMethods > 1 {
			problems = append(problems, "spec.auth may recommend at most one auth method")
		}
	}
	problems = append(problems, validateConsistentTokenExchangeTimeouts(manifest.Spec.Auth)...)
	problems = append(problems, validateConfigurationFieldNames(manifest.Spec)...)
	problems = append(problems, validateConfigurationFieldStudioUnits(manifest.Spec)...)
	if manifest.Spec.Studio != nil {
		setup := manifest.Spec.Studio.Setup
		if !isSafeStudioAssetPath(setup.Entrypoint, ".html") {
			problems = append(problems, "studio setup entrypoint must be a safe relative .html path")
		}
		if !isSafeStudioIconPath(setup.Icon) {
			problems = append(problems, "studio setup icon must be a safe relative .png or .svg path")
		}
		if strings.TrimSpace(setup.HostAPIRange) == "" {
			problems = append(problems, "studio setup hostApiRange is required")
		}
		if len(setup.BackendCapabilities) == 0 || !hasValidUniqueStrings(setup.BackendCapabilities, capabilityPattern) {
			problems = append(problems, "studio setup backendCapabilities must be non-empty, unique capability IDs")
		}
		if len(setup.MockScenarios) == 0 || !hasValidUniqueStrings(setup.MockScenarios, mockScenarioPattern) {
			problems = append(problems, "studio setup mockScenarios must be non-empty, unique scenario IDs")
		}
		setupCapabilities := make(map[string]bool, len(setup.BackendCapabilities))
		for _, capability := range setup.BackendCapabilities {
			setupCapabilities[capability] = true
		}
		authFields := make(map[string]Field, len(manifest.Spec.Auth.Fields))
		for _, field := range manifest.Spec.Auth.Fields {
			authFields[field.Name] = field
		}
		seenCommandIDs := map[string]bool{}
		for _, command := range manifest.Spec.Studio.Commands {
			if !operationPattern.MatchString(command.ID) || seenCommandIDs[command.ID] {
				problems = append(problems, "studio command IDs must be lower camel case and unique")
			}
			seenCommandIDs[command.ID] = true
			if !capabilityPattern.MatchString(command.Capability) || !setupCapabilities[command.Capability] {
				problems = append(problems, "studio command "+command.ID+": capability must be declared by studio setup")
			}
			problems = append(problems, validateStudioCommand(command, authFields)...)
		}
		seenUnitIDs := map[string]bool{}
		seenUnitGoNames := map[string]bool{}
		for _, unit := range manifest.Spec.Studio.Units {
			if !operationPattern.MatchString(unit.ID) || seenUnitIDs[unit.ID] {
				problems = append(problems, "studio unit IDs must be lower camel case and unique")
			}
			seenUnitIDs[unit.ID] = true
			if !goNamePattern.MatchString(unit.GoName) || seenUnitGoNames[unit.GoName] {
				problems = append(problems, "studio units require unique exported goName values")
			}
			seenUnitGoNames[unit.GoName] = true
			if strings.TrimSpace(unit.Description) == "" {
				problems = append(problems, "studio unit "+unit.ID+": description is required")
			}
			if !hasValidUniqueStrings(unit.BackendCapabilities, capabilityPattern) {
				problems = append(problems, "studio unit "+unit.ID+": backendCapabilities must be unique capability IDs")
			}
			for _, capability := range unit.BackendCapabilities {
				if !setupCapabilities[capability] {
					problems = append(problems, "studio unit "+unit.ID+": backendCapabilities must be declared by studio setup")
				}
			}
			if len(unit.Outputs) == 0 {
				problems = append(problems, "studio unit "+unit.ID+": at least one output port is required")
			}
			problems = append(problems, validateStudioUnitPorts(unit.ID, unit.Inputs, unit.Outputs)...)
		}
	}
	if len(manifest.Spec.Operations) == 0 {
		problems = append(problems, "spec.operations must contain at least one operation")
	}
	seenTriggers := map[string]bool{}
	seenTriggerGoNames := map[string]bool{}
	for _, trigger := range manifest.Spec.Triggers {
		if !operationPattern.MatchString(trigger.Name) || seenTriggers[trigger.Name] {
			problems = append(problems, "trigger names must be lower camel case and unique")
		}
		seenTriggers[trigger.Name] = true
		if !goNamePattern.MatchString(trigger.GoName) || seenTriggerGoNames[trigger.GoName] {
			problems = append(problems, trigger.Name+": goName must be exported and unique")
		}
		seenTriggerGoNames[trigger.GoName] = true
		if !goNamePattern.MatchString(trigger.EventType) || !goNamePattern.MatchString(trigger.ConfigurationType) {
			problems = append(problems, trigger.Name+": eventType and configurationType must name exported local Go types")
		}
		if strings.TrimSpace(trigger.Description) == "" {
			problems = append(problems, trigger.Name+": description is required")
		}
	}
	seenOperations := map[string]bool{}
	seenOperationGoNames := map[string]bool{}
	for _, operation := range manifest.Spec.Operations {
		if !operationPattern.MatchString(operation.Name) || seenOperations[operation.Name] {
			problems = append(problems, "operation names must be lower camel case and unique")
		}
		seenOperations[operation.Name] = true
		if !goNamePattern.MatchString(operation.GoName) || seenOperationGoNames[operation.GoName] {
			problems = append(problems, operation.Name+": goName must be exported and unique")
		}
		seenOperationGoNames[operation.GoName] = true
		if !goNamePattern.MatchString(operation.InputType) || !goNamePattern.MatchString(operation.OutputType) {
			problems = append(problems, operation.Name+": inputType and outputType must name exported local Go types")
		}
		if operation.Kind != "query" && operation.Kind != "mutation" {
			problems = append(problems, operation.Name+": kind must be query or mutation")
		}
		if strings.TrimSpace(operation.Description) == "" {
			problems = append(problems, operation.Name+": description is required")
		}
		problems = append(problems, validateOperationAgent(operation)...)
		if operation.Idempotency != "none" && operation.Idempotency != "required" {
			problems = append(problems, operation.Name+": invalid idempotency")
		}
		if operation.Kind == "mutation" && operation.Idempotency == "none" {
			problems = append(problems, operation.Name+": mutations must declare required idempotency")
		}
		if operation.Kind == "query" && operation.Idempotency != "none" {
			problems = append(problems, operation.Name+": queries must declare no idempotency")
		}
		branches := map[string]bool{}
		branchGoNames := map[string]bool{}
		for _, branch := range operation.Branches {
			if !operationPattern.MatchString(branch.ID) || branches[branch.ID] || !goNamePattern.MatchString(branch.GoName) || branchGoNames[branch.GoName] || strings.TrimSpace(branch.Description) == "" {
				problems = append(problems, operation.Name+": branches require unique lower camel IDs, goName, and description")
			}
			branches[branch.ID] = true
			branchGoNames[branch.GoName] = true
			if branch.ID == "defect" && !branch.Optional {
				problems = append(problems, operation.Name+": the defect branch must be optional")
			}
			if branch.Retired && (!branch.Optional || branch.ID == "defect" || strings.TrimSpace(branch.RetiredReason) == "") {
				problems = append(problems, operation.Name+": retired branch "+branch.ID+" must be optional, not defect, and state a retiredReason")
			}
			if !branch.Retired && branch.RetiredReason != "" {
				problems = append(problems, operation.Name+": branch "+branch.ID+" has a retiredReason but is not retired")
			}
			// Retiring uncertain would hide the at-cap path that limited and unsafe Mutations must select.
			if branch.Retired && branch.ID == "uncertain" && operation.Kind == "mutation" && operation.ResolvedRepeatOnUnknown() != RepeatOnUnknownSafe {
				problems = append(problems, operation.Name+": the uncertain branch of a limited or unsafe mutation cannot be retired")
			}
			// Only the happy path is required; an unwired uncertain branch fails the Flow when selected.
			if !branch.Optional && branch.ID == "uncertain" && operation.Kind == "mutation" && operation.ResolvedRepeatOnUnknown() != RepeatOnUnknownSafe {
				problems = append(problems, operation.Name+": the uncertain branch of a limited or unsafe mutation must be optional")
			}
		}
		if len(branches) == 0 || !branches["defect"] {
			problems = append(problems, operation.Name+": branches must declare defect")
		}
		if operation.Kind == "query" && branches["uncertain"] {
			problems = append(problems, operation.Name+": query cannot declare uncertain")
		}
		// The at-cap path of a limited or unsafe write needs a branch to select.
		if operation.Kind == "mutation" && operation.ResolvedRepeatOnUnknown() != RepeatOnUnknownSafe && !branches["uncertain"] {
			problems = append(problems, operation.Name+": a limited or unsafe mutation must declare an uncertain branch")
		}
		if operation.MockChecks != nil {
			if len(operation.Mocks) == 0 {
				problems = append(problems, operation.Name+": mockChecks requires the operation to declare mocks, because only the generated mock package runs them")
			}
			if operation.MockChecks.RequestFunction == "" && operation.MockChecks.Answer == nil {
				problems = append(problems, operation.Name+": mockChecks requires a requestFunction or answer")
			}
			if operation.MockChecks.RequestFunction != "" && !goNamePattern.MatchString(operation.MockChecks.RequestFunction) {
				problems = append(problems, operation.Name+": mockChecks.requestFunction must name an exported connector function")
			}
			if operation.MockChecks.Answer != nil {
				answer := operation.MockChecks.Answer
				if !branches[answer.Branch] || !goNamePattern.MatchString(answer.Function) {
					problems = append(problems, operation.Name+": mockChecks.answer requires a declared branch and exported connector function")
				}
			}
		}
		if operation.Authorization != "none" && operation.Authorization != "required" {
			problems = append(problems, operation.Name+": authorization must be none or required")
		}
		if operation.Authorization == "required" && !manifest.Spec.Auth.requiresAuthorization() {
			problems = append(problems, operation.Name+": required authorization needs connector auth")
		}
		seenProgress := map[string]bool{}
		for _, capability := range operation.Progress {
			if capability != "structured" && capability != "text" {
				problems = append(problems, operation.Name+": progress must contain only structured or text")
			}
			if seenProgress[capability] {
				problems = append(problems, operation.Name+": progress capabilities must be unique")
			}
			seenProgress[capability] = true
		}
		executeMethodTimeout, timeoutError := time.ParseDuration(operation.Execution.ExecuteMethodTimeout)
		if timeoutError != nil {
			problems = append(problems, operation.Name+": executeMethodTimeout must be a duration")
		}
		if operation.Execution.HeartbeatTimeout != "" {
			if _, err := time.ParseDuration(operation.Execution.HeartbeatTimeout); err != nil {
				problems = append(problems, operation.Name+": heartbeatTimeout must be a duration")
			}
		}
		if operation.Execution.Durability != "sync" && operation.Execution.Durability != "async" {
			problems = append(problems, operation.Name+": execution durability must be sync or async")
		}
		if operation.Execution.DispatchFence && operation.Execution.Durability != "sync" {
			problems = append(problems, operation.Name+": dispatchFence requires sync execution durability")
		}
		problems = append(problems, validateOperationRepeatOnUnknown(operation)...)
		if retry := operation.Execution.Retry; retry != nil {
			if initialInterval, err := time.ParseDuration(retry.InitialInterval); err != nil || initialInterval <= 0 {
				problems = append(problems, operation.Name+": retry initialInterval must be a positive duration")
			}
			if maximumInterval, err := time.ParseDuration(retry.MaximumInterval); err != nil || maximumInterval <= 0 {
				problems = append(problems, operation.Name+": retry maximumInterval must be a positive duration")
			}
			totalDuration, durationError := time.ParseDuration(retry.TotalDuration)
			if durationError != nil || totalDuration <= 0 {
				problems = append(problems, operation.Name+": retry totalDuration must be a positive duration")
			} else if timeoutError == nil && executeMethodTimeout >= totalDuration {
				problems = append(problems, operation.Name+": executeMethodTimeout must be shorter than retry totalDuration")
			}
			if retry.MaximumAttempts < 0 {
				problems = append(problems, operation.Name+": retry maximumAttempts must be non-negative (zero means unlimited)")
			}
			if retry.BackoffCoefficient < 1 {
				problems = append(problems, operation.Name+": retry backoffCoefficient must be at least 1")
			}
			isShorter := retry.MaximumAttempts > 0 || durationError == nil && totalDuration > 0 && totalDuration < time.Hour
			if isShorter && retry.Reason == nil {
				problems = append(problems, operation.Name+": retry limits attempts or runs under 1h; add reason.kind (billedOperation, personWaiting, or duplicateWriteRisk) and reason.explanation")
			}
			if retry.Reason != nil {
				if !isShorter {
					problems = append(problems, operation.Name+": remove retry reason: the policy does not limit attempts or run under 1h")
				}
				switch retry.Reason.Kind {
				case "billedOperation", "personWaiting", "duplicateWriteRisk":
				default:
					problems = append(problems, operation.Name+": retry reason.kind must be billedOperation, personWaiting, or duplicateWriteRisk")
				}
				if strings.TrimSpace(retry.Reason.Explanation) == "" {
					problems = append(problems, operation.Name+": retry reason.explanation must contain non-whitespace text")
				}
			}
		} else if timeoutError == nil && executeMethodTimeout >= time.Hour {
			problems = append(problems, operation.Name+": executeMethodTimeout must be shorter than the omitted retry policy's 1h totalDuration")
		}
		problems = append(problems, validateOperationMocks(operation)...)
	}
	if len(problems) > 0 {
		sort.Strings(problems)
		return fmt.Errorf("invalid connector manifest: %s", strings.Join(problems, "; "))
	}
	return nil
}

// validateAuthMethodLabel checks the optional singular noun that setup UI uses for a method.
func validateAuthMethodLabel(label string) []string {
	if label != "" && (strings.TrimSpace(label) != label || utf8.RuneCountInString(label) > maximumAuthMethodLabelLength) {
		return []string{fmt.Sprintf("spec.auth.methodLabel must be 1-%d characters without surrounding whitespace", maximumAuthMethodLabelLength)}
	}
	return nil
}

// validateConfigurationFieldNames keeps one flat generated Config, which holds
// spec.configuration fields and every method's configuration fields.
func validateConfigurationFieldNames(spec Spec) []string {
	var problems []string
	const specConfigurationOwner = "spec.configuration"
	ownerByName := make(map[string]string)
	ownerByGoName := make(map[string]string)
	for _, field := range spec.Configuration.Fields {
		ownerByName[field.Name] = specConfigurationOwner
		ownerByGoName[field.GoName] = specConfigurationOwner
	}
	credentialFieldNames := make(map[string]bool)
	for _, method := range spec.Auth.Methods {
		for _, field := range method.Fields {
			credentialFieldNames[field.Name] = true
		}
	}
	for _, method := range spec.Auth.Methods {
		if method.Configuration == nil {
			continue
		}
		owner := "auth method " + method.ID
		for _, field := range method.Configuration.Fields {
			if existingOwner, found := ownerByName[field.Name]; found && existingOwner != owner {
				problems = append(problems, "configuration field "+field.Name+" must be unique across spec.configuration and auth method configuration")
			}
			ownerByName[field.Name] = owner
			if existingOwner, found := ownerByGoName[field.GoName]; found && existingOwner != owner {
				problems = append(problems, "configuration field goName "+field.GoName+" must be unique across spec.configuration and auth method configuration")
			}
			ownerByGoName[field.GoName] = owner
			if credentialFieldNames[field.Name] {
				problems = append(problems, owner+" configuration field "+field.Name+" cannot repeat a credential field name")
			}
		}
	}
	return problems
}

func validateConfigurationFieldStudioUnits(spec Spec) []string {
	var problems []string
	units := map[string]StudioUnit{}
	if spec.Studio != nil {
		for _, unit := range spec.Studio.Units {
			units[unit.ID] = unit
		}
	}
	for _, field := range spec.Configuration.Fields {
		if field.StudioUnit == nil {
			continue
		}
		prefix := "configuration field " + field.Name + " studioUnit"
		unit, found := units[field.StudioUnit.Unit]
		if !found {
			problems = append(problems, prefix+" must name a declared spec.studio unit")
			continue
		}
		var port *StudioUnitPort
		for index := range unit.Outputs {
			if unit.Outputs[index].Name == field.StudioUnit.Port {
				port = &unit.Outputs[index]
				break
			}
		}
		switch {
		case port == nil:
			problems = append(problems, prefix+" port must name an output port of studio unit "+unit.ID)
		case port.Type != field.Type:
			problems = append(problems, prefix+" port "+port.Name+" type "+port.Type+" must equal field type "+field.Type)
		}
	}
	return problems
}

func validateStudioUnitPorts(unitID string, inputPorts []StudioUnitPort, outputPorts []StudioUnitPort) []string {
	var problems []string
	seenNames := map[string]bool{}
	seenGoNames := map[string]bool{}
	allowedTypes := map[string]bool{
		"string": true, "stringList": true, "integer": true, "number": true, "boolean": true,
	}
	for _, port := range append(append([]StudioUnitPort(nil), inputPorts...), outputPorts...) {
		if !operationPattern.MatchString(port.Name) || seenNames[port.Name] {
			problems = append(problems, "studio unit "+unitID+": port names must be lower camel case and unique")
		}
		seenNames[port.Name] = true
		if !goNamePattern.MatchString(port.GoName) || seenGoNames[port.GoName] || !allowedTypes[port.Type] {
			problems = append(problems, "studio unit "+unitID+": ports require unique exported goName values and supported types")
		}
		seenGoNames[port.GoName] = true
	}
	return problems
}

func validateStudioCommand(command StudioCommand, authFields map[string]Field) []string {
	request := command.Request
	prefix := "studio command " + command.ID + ": "
	problems := []string{}
	if request.Method != "GET" {
		problems = append(problems, prefix+"request method must be GET")
	}
	target, err := url.Parse(request.URL)
	if err != nil || target.Scheme != "https" || target.Host == "" || target.User != nil || target.RawQuery != "" || target.Fragment != "" {
		problems = append(problems, prefix+"request URL must be an absolute HTTPS URL without credentials, query, or fragment")
	}
	credential, exists := authFields[request.Credential.Field]
	if !exists || credential.Type != "secretString" || (request.Credential.Scheme != "bearer" && request.Credential.Scheme != "header") {
		problems = append(problems, prefix+"credential must name a secretString auth field with bearer or header scheme")
	}
	switch {
	case request.Credential.Scheme == "header" && request.Credential.Header == "":
		problems = append(problems, prefix+"header credential scheme requires a header name")
	case request.Credential.Scheme == "header":
		if reason := describeStudioCommandHeaderNameProblem(request.Credential.Header); reason != "" {
			problems = append(problems, prefix+"credential header "+strconv.QuoteToASCII(request.Credential.Header)+" "+reason)
		}
	case request.Credential.Header != "":
		problems = append(problems, prefix+"credential header is allowed only with the header scheme")
	}
	problems = append(problems, validateStudioCommandFixedHeaders(prefix, request)...)
	seenParameters := map[string]bool{}
	seenTargets := map[string]bool{}
	for _, parameter := range request.Parameters {
		if !fieldNamePattern.MatchString(parameter.Name) || seenParameters[parameter.Name] {
			problems = append(problems, prefix+"parameter names must be lower camel case and unique")
		}
		seenParameters[parameter.Name] = true
		if strings.TrimSpace(parameter.Target) == "" || seenTargets[parameter.Location+"\x00"+parameter.Target] {
			problems = append(problems, prefix+"parameter targets must be non-empty and unique per location")
		}
		seenTargets[parameter.Location+"\x00"+parameter.Target] = true
		switch parameter.Location {
		case "query":
			if _, fixed := request.FixedQuery[parameter.Target]; fixed {
				problems = append(problems, prefix+"query parameter targets cannot replace fixed query values")
			}
		case "path":
			placeholder := "{" + parameter.Target + "}"
			if strings.Count(request.URL, placeholder) != 1 {
				problems = append(problems, prefix+"path parameter target must have exactly one URL placeholder")
			}
		default:
			problems = append(problems, prefix+"parameter location must be query or path")
		}
	}
	for name := range request.FixedQuery {
		if strings.TrimSpace(name) == "" {
			problems = append(problems, prefix+"fixed query names must be non-empty")
		}
	}
	if target != nil {
		for _, match := range regexp.MustCompile(`\{([^{}]+)\}`).FindAllStringSubmatch(target.Path, -1) {
			if !seenTargets["path\x00"+match[1]] {
				problems = append(problems, prefix+"URL contains an undeclared path placeholder")
			}
		}
	}
	return problems
}

func validateStudioCommandFixedHeaders(prefix string, request StudioCommandHTTPRequest) []string {
	problems := []string{}
	headerNames := make([]string, 0, len(request.FixedHeaders))
	for name := range request.FixedHeaders {
		headerNames = append(headerNames, name)
	}
	sort.Strings(headerNames)
	seenFoldedNames := map[string]bool{}
	for _, name := range headerNames {
		foldedName := foldStudioCommandHeaderName(name)
		if reason := describeStudioCommandHeaderNameProblem(name); reason != "" {
			problems = append(problems, prefix+"fixed header "+strconv.QuoteToASCII(name)+" "+reason)
		}
		if seenFoldedNames[foldedName] {
			problems = append(problems, prefix+"fixed header names must be unique ignoring case and treating _ as -")
		}
		seenFoldedNames[foldedName] = true
		if request.Credential.Scheme == "header" && foldedName == foldStudioCommandHeaderName(request.Credential.Header) {
			problems = append(problems, prefix+"fixed headers cannot repeat the credential header")
		}
		value := request.FixedHeaders[name]
		if len(value) > maximumStudioCommandFixedHeaderValueLength || !studioCommandHeaderValuePattern.MatchString(value) {
			problems = append(problems, fmt.Sprintf("%sfixed header %s value must be 1-%d printable ASCII characters without surrounding spaces", prefix, strconv.QuoteToASCII(name), maximumStudioCommandFixedHeaderValueLength))
		}
	}
	return problems
}

// describeStudioCommandHeaderNameProblem returns why a manifest cannot declare a
// header name, or an empty string when the name is allowed.
func describeStudioCommandHeaderNameProblem(name string) string {
	foldedName := foldStudioCommandHeaderName(name)
	switch {
	case !httpHeaderTokenPattern.MatchString(name):
		return "must be an RFC 7230 token"
	case foldedName == "authorization":
		return "cannot be Authorization; use the bearer credential scheme"
	case studioCommandReservedHeaders[foldedName], strings.HasPrefix(foldedName, "proxy-"), strings.HasPrefix(foldedName, "x-forwarded-"):
		return "is reserved for Dex Web, the transport, or intermediaries"
	}
	return ""
}

// foldStudioCommandHeaderName lowercases a name and treats "_" as "-", because
// CGI-style servers merge them.
func foldStudioCommandHeaderName(name string) string {
	return strings.ReplaceAll(strings.ToLower(name), "_", "-")
}

func isValidJSONPath(value string) bool {
	parts := strings.Split(value, ".")
	if len(parts) == 0 {
		return false
	}
	for _, part := range parts {
		if !fieldNamePattern.MatchString(part) {
			return false
		}
	}
	return true
}

func validateAuthMethod(prefix string, method AuthMethod, specConfigurationFields []Field) []string {
	var problems []string
	problems = append(problems, validateTokenGrants(prefix, method, specConfigurationFields)...)
	if method.Type != "none" && method.Type != "apiKey" && method.Type != "oauth2" && method.Type != "serviceAccount" {
		problems = append(problems, prefix+" type must be none, apiKey, oauth2, or serviceAccount")
	}
	problems = append(problems, validateFields(prefix, method.Fields, true)...)
	problems = append(problems, rejectFieldStudioUnits(prefix, method.Fields)...)
	if method.Configuration != nil {
		problems = append(problems, validateFields(prefix+" configuration", method.Configuration.Fields, false)...)
		problems = append(problems, rejectFieldStudioUnits(prefix+" configuration", method.Configuration.Fields)...)
	}
	if method.Type == "none" && len(method.Fields) != 0 {
		problems = append(problems, prefix+" none auth cannot declare credential fields")
	}
	if method.Type != "none" && len(method.Fields) == 0 {
		problems = append(problems, prefix+" credential auth requires at least one field")
	}
	if method.Type != "none" && method.ConnectionKind == "" {
		problems = append(problems, prefix+" credential auth requires connectionKind")
	}
	if method.Type != "none" {
		if method.Guide == nil || !isHTTPSURL(method.Guide.StartURL) || len(method.Guide.Steps) == 0 {
			problems = append(problems, prefix+" credential auth requires an HTTPS authorization guide with steps")
		} else {
			for _, step := range method.Guide.Steps {
				if strings.TrimSpace(step) == "" {
					problems = append(problems, prefix+" authorization guide steps must be non-empty")
				}
			}
		}
	} else if method.Guide != nil {
		problems = append(problems, prefix+" authorization guide requires credential auth")
	}
	if method.Type != "oauth2" {
		if method.OAuth2 != nil {
			problems = append(problems, prefix+" oauth2 metadata requires oauth2 auth")
		}
		return problems
	}
	if method.OAuth2 == nil {
		return append(problems, prefix+" oauth2 auth requires oauth2 metadata")
	}
	oauth := method.OAuth2
	if method.ConnectionKind == "" || !isOAuthEndpointSource(oauth.AuthorizationEndpoint) || !isOAuthEndpointSource(oauth.TokenEndpoint) || !isOAuthScopesSource(oauth.Scopes) {
		return append(problems, prefix+" oauth2 auth requires connectionKind, endpoints, and scopes")
	}
	settings := authMethodSettings(specConfigurationFields, method.Configuration)
	problems = append(problems, validateOAuthEndpointSetting(prefix+" oauth2 authorizationEndpoint", oauth.AuthorizationEndpoint, settings)...)
	problems = append(problems, validateOAuthEndpointSetting(prefix+" oauth2 tokenEndpoint", oauth.TokenEndpoint, settings)...)
	if oauth.TokenEndpointNetworkPolicy != "" && (oauth.TokenEndpointNetworkPolicy != "privateNetworkHTTP" || oauth.TokenEndpoint.FromSetting == "") {
		problems = append(problems, prefix+" oauth2 tokenEndpointNetworkPolicy requires privateNetworkHTTP and a setting endpoint")
	}
	problems = append(problems, validateOAuthScopesSetting(prefix+" oauth2 scopes", oauth.Scopes, settings)...)
	if oauth.Protocol != "oauth2" && oauth.Protocol != "oidc" {
		problems = append(problems, prefix+" oauth2 protocol must be oauth2 or oidc")
	}
	reservedAuthorizationParameters := map[string]bool{
		"client_id": true, "redirect_uri": true, "response_type": true, "scope": true,
		"state": true, "code_challenge": true, "code_challenge_method": true,
	}
	for name, value := range oauth.AuthorizationParameters {
		if strings.TrimSpace(name) == "" || strings.TrimSpace(value) == "" || reservedAuthorizationParameters[name] {
			problems = append(problems, prefix+" oauth2 authorizationParameters must be non-empty and cannot override protocol parameters")
		}
	}
	if oauth.Protocol == "oidc" {
		oidc := oauth.OIDC
		if oidc == nil || !isOAuthEndpointSource(oidc.Issuer) || !isOAuthEndpointSource(oidc.DiscoveryEndpoint) || !isOAuthEndpointSource(oidc.UserInfoEndpoint) || !oidc.NonceRequired {
			problems = append(problems, prefix+" oidc auth requires HTTPS issuer, discovery, UserInfo, and nonce")
		} else {
			problems = append(problems, validateOAuthEndpointSetting(prefix+" oidc issuer", oidc.Issuer, settings)...)
			problems = append(problems, validateOAuthEndpointSetting(prefix+" oidc discoveryEndpoint", oidc.DiscoveryEndpoint, settings)...)
			problems = append(problems, validateOAuthEndpointSetting(prefix+" oidc userInfoEndpoint", oidc.UserInfoEndpoint, settings)...)
		}
	} else if oauth.OIDC != nil {
		problems = append(problems, prefix+" oidc metadata requires oidc protocol")
	}
	for scopeKind, scopes := range map[string][]string{"scopes": oauth.Scopes.List, "userScopes": oauth.UserScopes} {
		seenScopes := map[string]bool{}
		for _, scope := range scopes {
			if strings.TrimSpace(scope) == "" || seenScopes[scope] {
				problems = append(problems, prefix+" oauth2 "+scopeKind+" must be non-empty and unique")
			}
			seenScopes[scope] = true
		}
	}
	credentialFields := make(map[string]bool, len(method.Fields))
	credentialFieldTypes := make(map[string]string, len(method.Fields))
	for _, field := range method.Fields {
		credentialFields[field.Name] = true
		credentialFieldTypes[field.Name] = field.Type
	}
	if (oauth.ClientIDCredential == "") != (oauth.ClientSecretCredential == "") ||
		(oauth.ClientIDCredential != "" && (credentialFieldTypes[oauth.ClientIDCredential] == "" || credentialFieldTypes[oauth.ClientIDCredential] == "secretString" || credentialFieldTypes[oauth.ClientSecretCredential] != "secretString")) {
		problems = append(problems, prefix+" oauth2 client credential mappings require a non-secret client ID field and secret client secret field")
	}
	seenMappings := map[string]bool{}
	for _, mapping := range oauth.CredentialMappings {
		if !credentialFields[mapping.Credential] || seenMappings[mapping.Credential] || !isValidJSONPath(mapping.Source) {
			problems = append(problems, prefix+" oauth2 credential mappings require unique credential fields and dotted JSON response paths")
		}
		seenMappings[mapping.Credential] = true
	}
	for _, derivation := range oauth.CredentialDerivations {
		if !credentialFields[derivation.Credential] || seenMappings[derivation.Credential] || !isOAuthEndpointSource(derivation.Endpoint) || !isValidJSONPath(derivation.Source) || (derivation.VerifiedBy != "" && !isValidJSONPath(derivation.VerifiedBy)) {
			problems = append(problems, prefix+" oauth2 credential derivations require unique credential fields, HTTPS endpoints, and dotted JSON response paths")
		}
		problems = append(problems, validateOAuthEndpointSetting(prefix+" oauth2 credential derivation endpoint", derivation.Endpoint, settings)...)
		seenMappings[derivation.Credential] = true
	}
	return problems
}

func rejectFieldStudioUnits(prefix string, fields []Field) []string {
	var problems []string
	for _, field := range fields {
		if field.StudioUnit != nil {
			problems = append(problems, prefix+" field "+field.Name+": studioUnit is allowed only on spec.configuration fields")
		}
	}
	return problems
}

func validateFields(prefix string, fields []Field, allowSecret bool) []string {
	var problems []string
	seen := map[string]bool{}
	seenGoNames := map[string]bool{}
	allowed := map[string]bool{
		"string": true, "url": true, "integer": true, "boolean": true, "duration": true,
		"stringList": true, "stringMap": true, "enum": true, "secretString": allowSecret,
	}
	for _, field := range fields {
		if !fieldNamePattern.MatchString(field.Name) || seen[field.Name] {
			problems = append(problems, prefix+" field names must be non-empty and unique")
		}
		seen[field.Name] = true
		if !goNamePattern.MatchString(field.GoName) || seenGoNames[field.GoName] || !allowed[field.Type] || strings.TrimSpace(field.Description) == "" {
			problems = append(problems, prefix+" fields require goName, supported type, and description")
		}
		seenGoNames[field.GoName] = true
		if field.Type == "enum" && len(field.Enum) == 0 {
			problems = append(problems, prefix+" enum fields require values")
		}
		if field.Default != nil && !isValidDefault(field) {
			problems = append(problems, prefix+" field "+field.Name+" has an invalid default")
		}
	}
	return problems
}

func isValidDefault(field Field) bool {
	switch field.Type {
	case "string", "url", "enum":
		value, ok := field.Default.(string)
		if !ok {
			return false
		}
		if field.Type == "url" {
			return isAbsoluteURL(value)
		}
		if field.Type == "enum" {
			for _, allowed := range field.Enum {
				if value == allowed {
					return true
				}
			}
			return false
		}
		return true
	case "duration":
		value, ok := field.Default.(string)
		if !ok {
			return false
		}
		duration, err := time.ParseDuration(value)
		return err == nil && duration >= 0
	case "integer":
		_, ok := field.Default.(int)
		return ok
	case "boolean":
		_, ok := field.Default.(bool)
		return ok
	case "stringList":
		values, ok := field.Default.([]any)
		if !ok {
			return false
		}
		for _, value := range values {
			if _, ok := value.(string); !ok {
				return false
			}
		}
		return true
	case "stringMap":
		values, ok := field.Default.(map[string]any)
		if !ok {
			return false
		}
		for _, value := range values {
			if _, ok := value.(string); !ok {
				return false
			}
		}
		return true
	default:
		return false
	}
}

func isAbsoluteURL(value string) bool {
	parsed, err := url.Parse(value)
	return err == nil && parsed.Scheme != "" && parsed.Hostname() != ""
}

func isHTTPSURL(value string) bool {
	parsed, err := url.Parse(value)
	return err == nil && parsed.Scheme == "https" && parsed.Hostname() != ""
}

func isSafeStudioAssetPath(value string, suffix string) bool {
	cleaned := filepath.Clean(value)
	return value != "" && value == filepath.ToSlash(value) && cleaned == value &&
		!filepath.IsAbs(value) && value != "." && !strings.HasPrefix(value, "../") &&
		strings.HasSuffix(strings.ToLower(value), suffix)
}

func isSafeStudioIconPath(value string) bool {
	return isSafeStudioAssetPath(value, ".png") || isSafeStudioAssetPath(value, ".svg")
}

func hasValidUniqueStrings(values []string, pattern *regexp.Regexp) bool {
	seen := map[string]bool{}
	for _, value := range values {
		if !pattern.MatchString(value) || seen[value] {
			return false
		}
		seen[value] = true
	}
	return true
}

// mintsAccessToken reports whether any method of auth mints its access token from stored client or key material.
func mintsAccessToken(auth Auth) bool {
	methods := append([]AuthMethod{auth.singleMethod()}, auth.Methods...)
	for _, method := range methods {
		if method.ClientCredentials != nil || method.ServiceAccount != nil {
			return true
		}
	}
	return false
}

// mapsRefreshToken reports whether any OAuth flow of auth stores a provider refresh token.
func mapsRefreshToken(auth Auth) bool {
	flows := []*OAuth2{auth.OAuth2}
	for _, method := range auth.Methods {
		flows = append(flows, method.OAuth2)
	}
	for _, flow := range flows {
		if flow == nil {
			continue
		}
		for _, mapping := range flow.CredentialMappings {
			if mapping.Source == "refresh_token" {
				return true
			}
		}
	}
	return false
}
