// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package main

import (
	"bytes"
	"encoding/json"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"testing"

	"github.com/superdurable/dex-connectors-library/internal/codegen/gomodel"
	"github.com/superdurable/dex-connectors-library/schema"
	"gopkg.in/yaml.v3"
)

func TestPythonRefreshDeclarationUsesDecodedManifest(t *testing.T) {
	manifestPath := filepath.Join("..", "..", "connectors", "google", "gmail", "connector.yaml")
	manifest, err := load(manifestPath)
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Auth.Methods[0].OAuth2.Refresh.AdditionalParameters = map[string]string{
		"description": "retained", "protocol": "oauth2",
	}
	manifest.Spec.Auth.Methods[0].OAuth2.TokenEndpoint = schema.ValueSource{
		FromCredential: "oauth_client_id", Values: map[string]string{"description": "https://example.com/token"},
	}
	files, err := generatedPythonFiles(manifestPath, manifest, newConnectorGoPackage(manifestPath))
	if err != nil {
		t.Fatal(err)
	}
	path := filepath.Join("..", "..", "connectors", "google", "gmail", "python", "src", "dex_connectors", "google_gmail", "_generated", "refresh.py")
	declaration := string(files[path])
	for _, expected := range []string{"'defaultMethod': 'google-oauth'", "'requiredScopes'", "'workspace-domain-delegation'", "'oauth_client_id': 'oauth_client_id'", "'description': 'retained'", "'protocol': 'oauth2'", "'values': {'description': 'https://example.com/token'}"} {
		if !strings.Contains(declaration, expected) {
			t.Errorf("generated refresh declaration omits %s", expected)
		}
	}
}

func TestPythonPrivateTokenEndpointProjectConnectionUsesPolicyClient(t *testing.T) {
	manifestPath := filepath.Join("..", "..", "connectors", "superdurable", "oauth2-http", "connector.yaml")
	manifest, err := load(manifestPath)
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{}, Triggers: []string{}}}
	generated, err := renderPythonCodegen(pythonCodegenInput{
		Manifest: manifest, PackageName: "superdurable_oauth2_http", MockPackageName: "oauth2httpmock",
	})
	if err != nil {
		t.Fatal(err)
	}
	connection := generated["connection.py"]
	for _, required := range []string{
		"from dex_connectors.sdk.providerhttp import new_provider_http_client",
		`http_client = new_provider_http_client(config.request_timeout_seconds, address_policy="privateNetworkHTTP")`,
		`refresh_settings['requestTimeout'] = matching[0].configuration.get('requestTimeout') or 12000000000`,
		`(request_timeout / 1_000_000_000 if request_timeout != 0 else 12000000000 / 1_000_000_000)`,
		"if http_client is not None:",
		"private token endpoint does not accept a custom HTTP client",
	} {
		if !strings.Contains(connection, required) {
			t.Errorf("generated private endpoint connection omits %q", required)
		}
	}
	if strings.Contains(connection, "http_client = http_client or httpx.AsyncClient()") {
		t.Error("generated private endpoint connection constructs an unrestricted HTTP client")
	}
}

func TestPythonRequiredSourcedTimeoutAndGoDurationForms(t *testing.T) {
	manifest, err := load(filepath.Join("..", "..", "connectors", "superdurable", "oauth2-http", "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{}, Triggers: []string{}}}
	for index := range manifest.Spec.Configuration.Fields {
		field := &manifest.Spec.Configuration.Fields[index]
		if field.Name == "requestTimeout" {
			field.Default = "+.5s"
			break
		}
	}
	generated, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "superdurable_oauth2_http", MockPackageName: "oauth2httpmock"})
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(generated["connection.py"], "or 500000000") {
		t.Fatal("leading plus and fractional Go duration must compile to nanoseconds")
	}
	for index := range manifest.Spec.Configuration.Fields {
		field := &manifest.Spec.Configuration.Fields[index]
		if field.Name == "requestTimeout" {
			field.Default = nil
			field.Required = true
			break
		}
	}
	generated, err = renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "superdurable_oauth2_http", MockPackageName: "oauth2httpmock"})
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(generated["connection.py"], "matching[0].configuration['requestTimeout']") {
		t.Fatal("required sourced timeout must use the supplied duration")
	}
}

func TestPythonSalesforceBlankStoredMethodUsesDeclaredDefault(t *testing.T) {
	manifest, err := load(filepath.Join("..", "..", "connectors", "salesforce", "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{}, Triggers: []string{}}}
	generated, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "salesforce", MockPackageName: "salesforcemock"})
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(generated["connection.py"], `method = selected_method or "salesforce-oauth"`) {
		t.Fatal("blank Salesforce auth_method must select the production OAuth method")
	}
}

func TestPythonCodegenGoldenBitbucketMockUsesProviderIdentity(t *testing.T) {
	manifestPath := filepath.Join("..", "..", "connectors", "atlassian", "bitbucket", "connector.yaml")
	manifest, err := load(manifestPath)
	if err != nil {
		t.Fatal(err)
	}
	files, err := generatedPythonFiles(manifestPath, manifest, newConnectorGoPackage(manifestPath))
	if err != nil {
		t.Fatal(err)
	}
	for _, name := range []string{"models.py", "definitions.py", "steps.py", "connection.py", "mock.py"} {
		path := filepath.Join(filepath.Dir(manifestPath), "python", "src", "dex_connectors", "atlassian_bitbucket", "_generated", name)
		want, err := os.ReadFile(path)
		if err != nil {
			t.Fatal(err)
		}
		if !bytes.Equal(files[path], want) {
			t.Errorf("%s differs from generated golden output", name)
		}
	}
	mockPath := filepath.Join(filepath.Dir(manifestPath), "python", "src", "dex_connectors", "atlassian_bitbucket", "_generated", "mock.py")
	mockSource := string(files[mockPath])
	if !strings.Contains(mockSource, `connection_name: str = "bitbucket"`) {
		t.Error("mock default connection name must use metadata.name")
	}
	if !strings.Contains(mockSource, `dex_connectors.atlassian_bitbucket.bitbucketmock`) {
		t.Error("mock helpers must name the real public mock module")
	}
}

func TestPythonCodegenJiraServiceManagementProviderGolden(t *testing.T) {
	manifestPath := filepath.Join("..", "..", "connectors", "atlassian", "jira-service-management", "connector.yaml")
	manifest, err := load(manifestPath)
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{"getTicket"}}}
	generated, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "atlassian_jira_service_management", MockPackageName: "jiraservicemanagementmock"})
	if err != nil {
		t.Fatal(err)
	}
	for _, name := range []string{"connection.py", "mock.py", "refresh.py"} {
		goldenPath := filepath.Join("testdata", "jira-service-management-golden", name)
		if os.Getenv("UPDATE_JIRA_SERVICE_MANAGEMENT_GOLDEN") == "1" {
			if err := os.MkdirAll(filepath.Dir(goldenPath), 0o755); err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(goldenPath, []byte(generated[name]), 0o644); err != nil {
				t.Fatal(err)
			}
		}
		want, err := os.ReadFile(goldenPath)
		if err != nil {
			t.Fatal(err)
		}
		if generated[name] != string(want) {
			t.Errorf("%s differs from Jira Service Management golden output", name)
		}
	}
	for _, expected := range []string{"ConnectionRef(PROVIDER, connection_name)", "reference.provider != PROVIDER", "matching[0].provider != PROVIDER", "ConnectionKey(CONNECTOR_ID, connection_name)"} {
		if !strings.Contains(generated["connection.py"]+generated["mock.py"], expected) {
			t.Errorf("Jira Service Management generated wiring omits %s", expected)
		}
	}
	if !strings.Contains(generated["refresh.py"], "'storedMissingExpiry': 'refresh'") {
		t.Error("Jira Service Management refresh declaration must preserve stored expiry policy")
	}
	if !strings.Contains(generated["refresh.py"], "'acceptedScopeSets': [['read:servicedesk-request', 'write:servicedesk-request', 'manage:servicedesk-customer', 'read:jira-work', 'write:jira-work']]") {
		t.Error("Jira Service Management refresh declaration must require the resource scopes without offline_access")
	}
}

func TestPythonCodegenDocuSignOptionalSecretsGolden(t *testing.T) {
	manifestPath := filepath.Join("..", "..", "connectors", "docusign", "connector.yaml")
	manifest, err := load(manifestPath)
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{"getEnvelope"}}}
	generated, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "docusign_fixture", MockPackageName: "docusignmock"})
	if err != nil {
		t.Fatal(err)
	}
	for _, name := range []string{"config.py", "connection.py"} {
		goldenPath := filepath.Join("testdata", "docusign-golden", name)
		if os.Getenv("UPDATE_DOCUSIGN_GOLDEN") == "1" {
			if err := os.MkdirAll(filepath.Dir(goldenPath), 0o755); err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(goldenPath, []byte(generated[name]), 0o644); err != nil {
				t.Fatal(err)
			}
		}
		want, err := os.ReadFile(goldenPath)
		if err != nil {
			t.Fatal(err)
		}
		if generated[name] != string(want) {
			t.Errorf("%s differs from DocuSign golden output", name)
		}
	}
	if !strings.Contains(generated["connection.py"], "credentials.oauth_client_secret.reveal() if credentials.oauth_client_secret is not None") {
		t.Error("DocuSign encoding must guard a missing method secret before reveal")
	}
	if !strings.Contains(generated["connection.py"], "credentials.connect_hmac_key.reveal() if credentials.connect_hmac_key is not None") {
		t.Error("DocuSign encoding must guard optional Connect HMAC secret before reveal")
	}
}

func TestPythonCodegenDocuSignTriggerGolden(t *testing.T) {
	manifestPath := filepath.Join("..", "..", "connectors", "docusign", "connector.yaml")
	manifest, err := load(manifestPath)
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{"getEnvelope"}, Triggers: []string{"envelopeEventReceived"}}}
	graph, err := newConnectorGoPackage(manifestPath).graph([]string{"GetEnvelopeInput", "Envelope", "EnvelopeEvent", "EnvelopeEventReceivedTriggerConfiguration"})
	if err != nil {
		t.Fatal(err)
	}
	input := pythonCodegenInput{Manifest: manifest, Models: graph.Models, PackageName: "docusign_fixture", MockPackageName: "docusignmock"}
	generated, err := renderPythonCodegen(input)
	if err != nil {
		t.Fatal(err)
	}
	for _, name := range []string{"definitions.py", "triggers.py", "models.py"} {
		goldenPath := filepath.Join("testdata", "docusign-trigger-golden", name)
		if os.Getenv("UPDATE_DOCUSIGN_GOLDEN") == "1" {
			if err := os.MkdirAll(filepath.Dir(goldenPath), 0o755); err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(goldenPath, []byte(generated[name]), 0o644); err != nil {
				t.Fatal(err)
			}
		}
		want, err := os.ReadFile(goldenPath)
		if err != nil {
			t.Fatal(err)
		}
		if generated[name] != string(want) {
			t.Errorf("%s differs from DocuSign Trigger golden output", name)
		}
	}
	// A facade alias replaces the generated configuration model in the strict decoder.
	input.ModelAliases = map[string]string{"EnvelopeEventReceivedTriggerConfiguration": "EnvelopeFilter"}
	aliased, err := renderPythonCodegen(input)
	if err != nil {
		t.Fatal(err)
	}
	for _, fragment := range []string{
		"from ..models import EnvelopeFilter\n",
		"def decode_envelope_event_received_trigger_configuration(value: dict[str, Any]) -> EnvelopeFilter:",
		"CodecRegistry().resolve(EnvelopeFilter)",
	} {
		if !strings.Contains(aliased["triggers.py"], fragment) {
			t.Errorf("aliased triggers.py lacks %q", fragment)
		}
	}
	// Packages without Python Triggers keep definitions unchanged and get no triggers.py.
	manifest.Spec.Languages.Python.Triggers = []string{}
	withoutTriggers, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, Models: graph.Models, PackageName: "docusign_fixture", MockPackageName: "docusignmock"})
	if err != nil {
		t.Fatal(err)
	}
	if _, exists := withoutTriggers["triggers.py"]; exists {
		t.Error("a package without Python Triggers must not generate triggers.py")
	}
	if strings.Contains(withoutTriggers["definitions.py"], "Trigger") {
		t.Error("definitions.py must not mention Triggers when none are declared")
	}
}

func TestPythonTriggerConfigurationDecoderIsStrict(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("testdata", "docusign-trigger-golden", "triggers.py"))
	if err != nil {
		t.Fatal(err)
	}
	command := exec.Command("python3", "-c", triggerConfigurationRuntimeTest)
	command.Stdin = bytes.NewReader(source)
	if output, err := command.CombinedOutput(); err != nil {
		t.Fatalf("generated Trigger configuration decoder: %v\n%s", err, output)
	}
}

// triggerConfigurationRuntimeTest runs the generated checker against shapes Go strictJSON rejects.
const triggerConfigurationRuntimeTest = `
import ast, json, sys, types
from dataclasses import MISSING, dataclass, field, fields, is_dataclass
from datetime import datetime
from types import NoneType, UnionType
from typing import Any, Union, get_args, get_origin, get_type_hints
tree = ast.parse(sys.stdin.read())
wanted = {'_allows_none', '_strict_configuration', 'decode_envelope_event_received_trigger_configuration'}
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
assert len(functions) == 3, [node.name for node in functions]
@dataclass(frozen=True, slots=True)
class Header:
    name: str
    value: str | None = None
@dataclass(frozen=True, slots=True)
class EnvelopeEventReceivedTriggerConfiguration:
    events: tuple[str, ...] = ()
    match_pointer: str = field(default='', metadata={'dex_json_name': 'matchPointer'})
    limit: int = 0
    ratio: float = 0.0
    enabled: bool = False
    since: datetime | None = None
    headers: tuple[Header, ...] = ()
    labels: dict[str, str] = field(default_factory=dict)
    nested: 'Header | None' = None
class Registry:
    error = None
    def resolve(self, model):
        return self
    def decode(self, value):
        if Registry.error:
            raise Registry.error
        data = json.loads(value)
        return EnvelopeEventReceivedTriggerConfiguration(events=tuple(data.get('events', ())))
generated_models = types.ModuleType('generated_models')
generated_models.Header = Header
namespace = {
    'Any': Any, 'MISSING': MISSING, 'fields': fields, 'is_dataclass': is_dataclass, 'datetime': datetime,
    'NoneType': NoneType, 'UnionType': UnionType, 'Union': Union, 'get_args': get_args, 'get_origin': get_origin,
    'get_type_hints': get_type_hints, 'json': json, '_generated_models': generated_models,
    'CodecRegistry': Registry, 'Value': lambda kind, text: text, 'WireKind': types.SimpleNamespace(JSON='json'),
    'EnvelopeEventReceivedTriggerConfiguration': EnvelopeEventReceivedTriggerConfiguration,
}
exec(compile(ast.Module(body=functions, type_ignores=[]), '<generated-triggers>', 'exec'), namespace)
decode = namespace['decode_envelope_event_received_trigger_configuration']
check = namespace['_strict_configuration']
def rejects(value, message):
    try:
        decode(value)
    except ValueError as error:
        assert str(error) == message, (str(error), message)
    else:
        raise AssertionError(f'{value!r} decoded')
assert decode({'events': ['envelope-completed']}).events == ('envelope-completed',)
rejects({'events': 'opened'}, 'envelopeEventReceived configuration.events must be a list')
rejects({'events': [1]}, 'envelopeEventReceived configuration.events[0] must be a string')
rejects({'other': 1}, "envelopeEventReceived configuration has unknown field 'other'")
rejects({'headers': [{'name': 'a', 'extra': 1}]}, "envelopeEventReceived configuration.headers[0] has unknown field 'extra'")
rejects({'headers': [{'value': 'a'}], 'nested': {'name': None}}, 'envelopeEventReceived configuration.nested.name must not be null')
rejects({'limit': True}, 'envelopeEventReceived configuration.limit must be an integer')
rejects({'limit': 1.5}, 'envelopeEventReceived configuration.limit must be an integer')
rejects({'ratio': 'x'}, 'envelopeEventReceived configuration.ratio must be a number')
rejects({'enabled': 1}, 'envelopeEventReceived configuration.enabled must be a boolean')
rejects({'labels': {'a': 1}}, 'envelopeEventReceived configuration.labels.a must be a string')
rejects({'since': 5}, 'envelopeEventReceived configuration.since must be a string')
rejects([], 'envelopeEventReceived configuration must be an object')
# Null keeps a field's default, as Go leaves the zero value; Optional fields keep the null.
assert check('t', {'events': None, 'matchPointer': None, 'since': None, 'ratio': 2}, EnvelopeEventReceivedTriggerConfiguration, 'configuration') == {'since': None, 'ratio': 2}
assert check('t', {'nested': {'name': 'n', 'value': None}}, EnvelopeEventReceivedTriggerConfiguration, 'configuration') == {'nested': {'name': 'n', 'value': None}}
Registry.error = TypeError("'NoneType' object is not iterable")
rejects({}, 'envelopeEventReceived configuration did not decode')
`

func TestPythonCodegenMultiAuthGolden(t *testing.T) {
	manifestPath := filepath.Join("..", "..", "schema", "testdata", "multi-auth.yaml")
	manifest, err := load(manifestPath)
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{"getThing"}}}
	manifest.Spec.Configuration.Fields = []schema.Field{
		{Name: "region", GoName: "Region", Type: "string", Description: "Optional region.", Required: false},
		{Name: "accountId", GoName: "AccountID", Type: "string", Description: "Required account ID.", Required: true},
	}
	manifest.Spec.Auth.Methods[0].Configuration = &schema.Configuration{Fields: []schema.Field{{Name: "workspaceId", GoName: "WorkspaceID", Type: "string", Description: "Workspace for the selected method.", Required: true}}}
	manifest.Spec.Auth.Methods[1].Fields = append(manifest.Spec.Auth.Methods[1].Fields, schema.Field{Name: "session_note", GoName: "SessionNote", Type: "string", Description: "Optional session note.", Required: false})
	manifest.Spec.Auth.Methods[0].Fields = append(manifest.Spec.Auth.Methods[0].Fields, schema.Field{Name: "webhook_signing_key", GoName: "WebhookSigningKey", Type: "secretString", Description: "Optional webhook signing key.", Required: false})
	manifest.Spec.Auth.Methods[1].Fields = append(manifest.Spec.Auth.Methods[1].Fields, schema.Field{Name: "environment", GoName: "Environment", Type: "enum", Enum: []string{"production", "sandbox"}, Description: "Login environment.", Required: false}, schema.Field{Name: "login_url", GoName: "LoginURL", Type: "url", Description: "Login URL.", Required: false})
	manifest.Spec.Auth.Methods = append(manifest.Spec.Auth.Methods, schema.AuthMethod{ID: "typed", Fields: []schema.Field{
		{Name: "request_count", GoName: "RequestCount", Type: "integer", Required: true},
		{Name: "wait_duration", GoName: "WaitDuration", Type: "duration", Required: true},
		{Name: "labels", GoName: "Labels", Type: "stringList", Required: false},
		{Name: "headers", GoName: "Headers", Type: "stringMap", Required: false},
		{Name: "optional_count", GoName: "OptionalCount", Type: "integer", Required: false},
	}})
	manifest.Spec.Auth.Methods = append(manifest.Spec.Auth.Methods, schema.AuthMethod{ID: "optional-only", Fields: []schema.Field{{Name: "optional_note", GoName: "OptionalNote", Type: "string", Required: false}}})
	grantManifest, err := load(filepath.Join("..", "..", "schema", "testdata", "token-grants.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Auth.Methods = append(manifest.Spec.Auth.Methods, grantManifest.Spec.Auth.Methods[2])
	generated, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "multi_auth_fixture", MockPackageName: "multiauthfixturemock"})
	if err != nil {
		t.Fatal(err)
	}
	for _, name := range []string{"config.py", "connection.py"} {
		goldenPath := filepath.Join("testdata", "multi-auth-golden", name)
		if os.Getenv("UPDATE_MULTI_AUTH_GOLDEN") == "1" {
			if err := os.MkdirAll(filepath.Dir(goldenPath), 0o755); err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(goldenPath, []byte(generated[name]), 0o644); err != nil {
				t.Fatal(err)
			}
		}
		want, err := os.ReadFile(goldenPath)
		if err != nil {
			t.Fatal(err)
		}
		if generated[name] != string(want) {
			t.Errorf("%s differs from multi-auth golden output", name)
		}
	}
	pythonSources, err := json.Marshal(map[string]string{"config.py": generated["config.py"], "connection.py": generated["connection.py"]})
	if err != nil {
		t.Fatal(err)
	}
	command := exec.Command("python3", "-c", multiAuthPythonRuntimeTest)
	command.Stdin = bytes.NewReader(pythonSources)
	if output, err := command.CombinedOutput(); err != nil {
		t.Fatalf("generated multi-auth credential behavior: %v\n%s", err, output)
	}
}

func TestPythonCalendlyOptionalSecretRefreshRoundTrip(t *testing.T) {
	manifest, err := load(filepath.Join("..", "..", "connectors", "calendly", "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{"listScheduledEvents"}}}
	generated, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "calendly_fixture", MockPackageName: "calendlymock"})
	if err != nil {
		t.Fatal(err)
	}
	sources, err := json.Marshal(map[string]string{"config.py": generated["config.py"], "connection.py": generated["connection.py"]})
	if err != nil {
		t.Fatal(err)
	}
	command := exec.Command("python3", "-c", calendlyOptionalSecretRuntimeTest)
	command.Stdin = bytes.NewReader(sources)
	if output, err := command.CombinedOutput(); err != nil {
		t.Fatalf("Calendly optional secret refresh round-trip: %v\n%s", err, output)
	}
}

const calendlyOptionalSecretRuntimeTest = `
import ast, json, sys
from dataclasses import dataclass, replace
from typing import Any
sources = json.load(sys.stdin)
class SecretString:
    def __init__(self, value): self.value = value
    def reveal(self): return self.value
namespace = {'__name__': '__main__', 'dataclass': dataclass, 'SecretString': SecretString, 'Any': Any}
config = ast.parse(sources['config.py'])
credentials = next(node for node in config.body if isinstance(node, ast.ClassDef) and node.name == 'Credentials')
exec(compile(ast.Module(body=[credentials], type_ignores=[]), '<credentials>', 'exec'), namespace)
connection = ast.parse(sources['connection.py'])
codec = [node for node in connection.body if isinstance(node, ast.FunctionDef) and node.name in ('decode_credentials', 'encode_credentials')]
exec(compile(ast.Module(body=codec, type_ignores=[]), '<codec>', 'exec'), namespace)
decode, encode = namespace['decode_credentials'], namespace['encode_credentials']
oauth = {'auth_method': 'calendly-oauth', 'oauth_client_id': 'client', 'oauth_client_secret': 'secret', 'access_token': 'access', 'refresh_token': 'refresh'}
pat = {'auth_method': 'personal-access-token', 'access_token': 'token'}
for material in (oauth, pat):
    resolved = decode(material)
    assert resolved.webhook_signing_key.reveal() == ''
    assert encode(resolved) == material
    assert decode(encode(resolved)).webhook_signing_key.reveal() == ''
    assert encode(replace(resolved, webhook_signing_key=SecretString('key')))['webhook_signing_key'] == 'key'
`

const multiAuthPythonRuntimeTest = `
import ast, asyncio, json, sys
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit
sources = json.load(sys.stdin)
config_tree = ast.parse(sources['config.py'])
config_class = next(node for node in config_tree.body if isinstance(node, ast.ClassDef) and node.name == 'Config')
config_namespace = {'__name__': '__main__', 'dataclass': dataclass}
exec(compile(ast.Module(body=[config_class], type_ignores=[]), '<generated-config>', 'exec'), config_namespace)
assert config_namespace['Config'](account_id='account').region == ''
source = sources['connection.py']
tree = ast.parse(source)
credential_decoder = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'decode_credentials')
shared_decoder = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'decode_shared_credentials')
credential_encoder = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'encode_credentials')
url_validator = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == '_is_absolute_credential_url')
config_decoder = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == '_decode_config')
material_error = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'CredentialMaterialError')
material_predicate = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'is_credential_material_error')
class SecretString:
    def __init__(self, value): self.value = value
    def reveal(self): return self.value
class Credentials:
    def __init__(self, **values): self.__dict__.update(values)
class Config:
    def __init__(self, **values): self.__dict__.update(values)
from re import search
namespace = {'Any': Any, 'Call': object, 'LoadedProject': object, 'ConnectionKey': object, 'Credentials': Credentials, 'Config': Config, 'SecretString': SecretString, 'urlsplit': urlsplit, 'search': search}
exec(compile(ast.Module(body=[material_error, material_predicate, url_validator, credential_decoder, shared_decoder, credential_encoder, config_decoder], type_ignores=[]), '<generated>', 'exec'), namespace)
try: namespace['decode_credentials']({'unknown': 'value'})
except ValueError as error: assert namespace['is_credential_material_error'](error), repr(error)
else: raise AssertionError('unknown credential key accepted')
def wrap_like_sdk(values):
    try: namespace['decode_credentials'](values)
    except ValueError: raise ValueError('project credential decoding failed') from None
try: wrap_like_sdk({'unknown': 'value'})
except ValueError as error: assert namespace['is_credential_material_error'](error), 'SDK decoding wrapper hides the material error'
assert not namespace['is_credential_material_error'](ValueError('project credential decoding failed'))
def wrap_shared_like_sdk(values):
    try: namespace['decode_credentials'](values)
    except ValueError: raise ValueError('shared project credential decoding failed') from None
try: wrap_shared_like_sdk({'unknown': 'value'})
except ValueError as error: assert namespace['is_credential_material_error'](error), 'SDK shared decoding wrapper hides the material error'
class ObjectConflictError(ValueError): pass
def wrap_in_transient(error_type, message):
    try: namespace['decode_credentials']({'unknown': 'value'})
    except ValueError: raise error_type(message)
for error_type, message in ((ObjectConflictError, 'project credential decoding failed'), (ValueError, 'credential object changed concurrently')):
    try: wrap_in_transient(error_type, message)
    except ValueError as error: assert not namespace['is_credential_material_error'](error), 'transient error behind a material error classified as terminal: ' + repr(error)
assert namespace['_decode_config']({'accountId':'account'}).workspace_id == ''
assert namespace['_decode_config']({'accountId':'account', 'workspaceId':'workspace'}).workspace_id == 'workspace'
def resolve(values, shared=False):
    return namespace['decode_shared_credentials'](values) if shared else namespace['decode_credentials'](values)
default = resolve({'auth_method':None, 'oauth_client_id':'id', 'oauth_client_secret':'secret', 'access_token':'access', 'refresh_token':'refresh'})
assert default.auth_method_id == 'google-oauth' and not hasattr(default, 'service_account_key')
assert namespace['encode_credentials'](default)['auth_method'] == 'google-oauth'
assert default.webhook_signing_key.reveal() == ''
assert 'webhook_signing_key' not in namespace['encode_credentials'](default)
assert resolve(namespace['encode_credentials'](default)).webhook_signing_key.reveal() == ''
shared = resolve({'oauth_client_id':'id', 'access_token':'access'}, shared=True)
assert shared.access_token.value == 'access' and not hasattr(shared, 'oauth_client_secret')
app_only = resolve({'auth_method':'app-only', 'tenant_id':'tenant', 'client_id':'id', 'access_token':'access'}, shared=True)
assert app_only.access_token.value == 'access' and not hasattr(app_only, 'client_secret')
alternate = resolve({'auth_method':'workspace-service-account', 'service_account_key':'key', 'delegated_user':'user', 'session_note':'note', 'environment':'sandbox', 'login_url':'https://example.com/login', 'oauth_client_id':'other'})
assert alternate.auth_method_id == 'workspace-service-account' and alternate.service_account_key.value == 'key'
assert alternate.session_note == 'note'
assert not hasattr(alternate, 'oauth_client_id')
for invalid_url in (' https://example.com', 'https://example.com\n', 'https://exa mple.com', 'https://%zz', 'https://example.com/%zz', 'https://u:p@[secretish]/'):
    try: resolve({'auth_method':'workspace-service-account', 'service_account_key':'key', 'delegated_user':'user', 'login_url':invalid_url})
    except ValueError as error: assert str(error) == 'Multi Auth Fixture credential login_url must be an absolute URL', str(error)
    else: raise AssertionError('invalid URL accepted')
assert resolve({'auth_method':'workspace-service-account', 'service_account_key':'key', 'delegated_user':'user', 'login_url':'https://example.com:99999'}).login_url.endswith(':99999')
typed = resolve({'auth_method':'typed', 'request_count':1, 'wait_duration':2, 'labels':[None, 'x'], 'headers':{'empty':None, 'filled':'x'}, 'optional_count':0})
assert typed.labels == ['', 'x'] and typed.headers == {'empty':'', 'filled':'x'} and not hasattr(typed, 'optional_count')
assert resolve({'auth_method':'optional-only'}, shared=True).auth_method_id == 'optional-only'
for invalid_collection in ({'labels':[1]}, {'headers':{'bad':1}}):
    try: resolve({'auth_method':'typed', 'request_count':1, 'wait_duration':2, **invalid_collection})
    except ValueError as error: assert 'has an invalid type' in str(error), str(error)
    else: raise AssertionError('invalid collection element accepted')
for field in ('request_count', 'wait_duration'):
    for invalid_value in (0, -1):
        values = {'auth_method':'typed', 'request_count':1, 'wait_duration':2, field:invalid_value}
        try: resolve(values)
        except ValueError as error: assert str(error) == 'Multi Auth Fixture credential ' + field + ' must be positive', str(error)
        else: raise AssertionError('nonpositive required number accepted')
try: resolve({'auth_method':'typed', 'request_count':1, 'wait_duration':2, 'optional_count':-1})
except ValueError as error: assert str(error) == 'Multi Auth Fixture credential optional_count cannot be negative', str(error)
else: raise AssertionError('negative optional number accepted')
optional_null = resolve({'auth_method':'workspace-service-account', 'service_account_key':'key', 'delegated_user':'user', 'session_note':None})
assert optional_null.session_note == ''
for values, message in (
    ({'auth_method':'workspace-service-account', 'service_account_key':None, 'delegated_user':'user'}, 'credential service_account_key is required'),
    ({'auth_method':'unknown'}, 'credential auth_method is invalid'),
    ({'auth_method':0}, 'credential auth_method is invalid'),
    ({'auth_method':'google-oauth', 'oauth_client_id':'id', 'access_token':'access', 'oauth_client_secret':'secret', 'refresh_token':'refresh', 'service_account_key':17}, 'credential service_account_key has an invalid type'),
    ({'auth_method':'google-oauth', 'oauth_client_id':'id', 'access_token':'access', 'oauth_client_secret':'secret', 'refresh_token':'refresh', 'unknown':'value'}, 'stored credential does not match'),
    ({'auth_method':'workspace-service-account', 'service_account_key':'key', 'delegated_user':'user', 'environment':'staging'}, 'credential environment is invalid'),
    ({'auth_method':'workspace-service-account', 'service_account_key':'key', 'delegated_user':'user', 'login_url':'relative'}, 'credential login_url must be an absolute URL'),
):
    try: resolve(values)
    except ValueError as error: assert message in str(error), str(error)
    else: raise AssertionError('invalid selected method was accepted')
for values in ({'oauth_client_id':'id'}, {'access_token':'access'}):
    try: resolve(values, shared=True)
    except ValueError: pass
    else: raise AssertionError('incomplete shared credential was accepted')
try: resolve({'auth_method':'app-only', 'tenant_id':'tenant', 'client_id':'id'}, shared=True)
except ValueError as error: assert 'credential access_token is required' in str(error)
else: raise AssertionError('shared minted token was optional')
`

func TestPythonCodegenSingleAuthGolden(t *testing.T) {
	manifest, err := load(filepath.Join("..", "..", "connectors", "spotify", "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Auth.Fields[1].Required = true
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{"listPlaylistTracks"}}}
	generated, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "spotify_fixture", MockPackageName: "spotifymock"})
	if err != nil {
		t.Fatal(err)
	}
	goldenPath := filepath.Join("testdata", "single-auth-golden", "connection.py")
	if os.Getenv("UPDATE_SINGLE_AUTH_GOLDEN") == "1" {
		if err := os.MkdirAll(filepath.Dir(goldenPath), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(goldenPath, []byte(generated["connection.py"]), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	want, err := os.ReadFile(goldenPath)
	if err != nil {
		t.Fatal(err)
	}
	if generated["connection.py"] != string(want) {
		t.Fatal("single-auth Python connection differs from golden output")
	}
	pythonSources, err := json.Marshal(map[string]string{"config.py": generated["config.py"], "connection.py": generated["connection.py"]})
	if err != nil {
		t.Fatal(err)
	}
	command := exec.Command("python3", "-c", singleAuthPythonRuntimeTest)
	command.Stdin = bytes.NewReader(pythonSources)
	if output, err := command.CombinedOutput(); err != nil {
		t.Fatalf("generated single-auth credential behavior: %v\n%s", err, output)
	}
}

func TestPythonCodegenJWTBearerGolden(t *testing.T) {
	manifest, err := load(filepath.Join("..", "..", "schema", "testdata", "token-grants.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Auth.Methods = []schema.AuthMethod{manifest.Spec.Auth.Methods[len(manifest.Spec.Auth.Methods)-1]}
	manifest.Spec.Auth.DefaultMethod = "jwt-bearer"
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{"getThing"}}}
	generated, err := renderPythonCodegen(pythonCodegenInput{Manifest: manifest, PackageName: "jwt_bearer_fixture", MockPackageName: "jwtbearermock"})
	if err != nil {
		t.Fatal(err)
	}
	for _, name := range []string{"connection.py", "refresh.py"} {
		goldenPath := filepath.Join("testdata", "jwt-bearer-golden", name)
		if os.Getenv("UPDATE_JWT_BEARER_GOLDEN") == "1" {
			if err := os.MkdirAll(filepath.Dir(goldenPath), 0o755); err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(goldenPath, []byte(generated[name]), 0o644); err != nil {
				t.Fatal(err)
			}
		}
		want, err := os.ReadFile(goldenPath)
		if err != nil {
			t.Fatal(err)
		}
		if generated[name] != string(want) {
			t.Errorf("%s differs from JWT bearer golden output", name)
		}
	}
	if !strings.Contains(generated["connection.py"], "decode_shared_credentials") ||
		!strings.Contains(generated["connection.py"], "RefreshingCredentialProvider") {
		t.Error("JWT bearer connection omits renewable shared credentials")
	}
}

const singleAuthPythonRuntimeTest = `
import ast, asyncio, json, sys
from dataclasses import dataclass
sources = json.load(sys.stdin)
class SecretString:
    def __init__(self, value): self.value = value
    def reveal(self): return self.value
config_tree = ast.parse(sources['config.py'])
credentials_class = next(node for node in config_tree.body if isinstance(node, ast.ClassDef) and node.name == 'Credentials')
namespace = {'__name__':'__main__', 'dataclass':dataclass, 'SecretString':SecretString, 'Call':object, 'LoadedProject':object, 'ConnectionKey':object}
exec(compile(ast.Module(body=[credentials_class], type_ignores=[]), '<generated-config>', 'exec'), namespace)
tree = ast.parse(sources['connection.py'])
credential_decoder = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'decode_credentials')
shared_decoder = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'decode_shared_credentials')
credential_encoder = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'encode_credentials')
credential_source = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == '_ProjectCredentialSource')
material_error = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'CredentialMaterialError')
exec(compile(ast.Module(body=[material_error, credential_decoder, shared_decoder, credential_encoder], type_ignores=[]), '<generated-connection>', 'exec'), namespace)
def resolve(values, shared=False):
    return namespace['decode_shared_credentials'](values) if shared else namespace['decode_credentials'](values)
complete = resolve({'oauth_client_id':'id', 'oauth_client_secret':'secret', 'access_token':'access', 'refresh_token':'refresh'})
assert complete.oauth_client_id == 'id' and complete.oauth_client_secret.reveal() == 'secret' and complete.refresh_token.reveal() == 'refresh'
assert namespace['encode_credentials'](complete) == {'oauth_client_id':'id', 'oauth_client_secret':'secret', 'access_token':'access', 'refresh_token':'refresh'}
shared = resolve({'access_token':'access'}, shared=True)
assert shared.oauth_client_id == '' and shared.oauth_client_secret.reveal() == '' and shared.refresh_token.reveal() == '' and shared.access_token.reveal() == 'access'
absent_optional = resolve({'oauth_client_secret':'secret', 'access_token':'access'})
assert absent_optional.oauth_client_id == '' and absent_optional.oauth_client_secret.reveal() == 'secret' and absent_optional.refresh_token.reveal() == ''
try: resolve({'access_token':'access'})
except ValueError as error: assert str(error) == 'Spotify credential oauth_client_secret is required'
else: raise AssertionError('private host-kept secret was optional')
for shared_flag in (False, True):
    try: resolve({'access_token':'access', 'unknown':'value'}, shared=shared_flag)
    except ValueError as error: assert str(error) == 'Spotify stored credential does not match the connector credential fields'
    else: raise AssertionError('unknown key accepted')
class RefreshDriver:
    def __class_getitem__(cls, item): return cls
    def __init__(self, *args, **kwargs): self.args = args; self.kwargs = kwargs
class RefreshProvider:
    def __init__(self, *args): self.args = args; self.calls = []
    async def resolve_with_refresh(self, call, driver):
        self.calls.append(('resolve', driver)); return complete
    async def resolve_after_rejection(self, call, driver):
        self.calls.append(('rejection', driver)); return complete
class Project:
    connections = object()
from types import SimpleNamespace
namespace.update({'RefreshingCredentialProvider':RefreshProvider, 'ManifestCredentialRefreshDriver':RefreshDriver,
                  'AUTHORIZATION':{'type':'oauth2'}, 'CREDENTIAL_FIELDS':{'access_token':'access_token'},
                  'httpx':SimpleNamespace(AsyncClient=object), 'CredentialRefreshDriver':RefreshDriver})
exec(compile(ast.Module(body=[credential_source], type_ignores=[]), '<generated-source>', 'exec'), namespace)
source = namespace['_ProjectCredentialSource'](Project(), object(), object(), {'tenant':'example'})
assert source.provider.args[2:] == (namespace['decode_credentials'], namespace['encode_credentials'], namespace['decode_shared_credentials'])
assert source.driver.args[1:3] == (namespace['AUTHORIZATION'], namespace['CREDENTIAL_FIELDS'])
assert source.driver.kwargs['settings'] == {'tenant':'example'}
assert asyncio.run(source.resolve(object())) is complete
assert asyncio.run(source.resolve_after_rejection(object())) is complete
assert [kind for kind, _ in source.provider.calls] == ['resolve', 'rejection']
`

func TestPythonCodegenKeepsMockScenariosDistinctFromBranchHelpers(t *testing.T) {
	connectorDirectory := filepath.Join("..", "..", "connectors", "google", "calendar")
	manifest, err := load(filepath.Join(connectorDirectory, "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	operationNames := make([]string, 0, len(manifest.Spec.Operations))
	modelNames := make([]string, 0, len(manifest.Spec.Operations)*2)
	for _, operation := range manifest.Spec.Operations {
		operationNames = append(operationNames, operation.Name)
		modelNames = append(modelNames, operation.InputType, operation.OutputType)
	}
	if manifest.Spec.Languages == nil {
		manifest.Spec.Languages = &schema.Languages{}
	}
	manifest.Spec.Languages.Python = &schema.LanguagePackage{Operations: operationNames, Triggers: []string{}}
	graph, err := gomodel.Load(filepath.Join(connectorDirectory, "go"), modelNames)
	if err != nil {
		t.Fatal(err)
	}
	generated, err := renderPythonCodegen(pythonCodegenInput{
		Manifest: manifest, Models: graph.Models, PackageName: "google_calendar", MockPackageName: "calendarmock",
	})
	if err != nil {
		t.Fatal(err)
	}
	mockSource := generated["mock.py"]
	for _, functionName := range []string{"update_event_not_found", "update_event_not_found_mock"} {
		if strings.Count(mockSource, "def "+functionName+"(") != 1 {
			t.Errorf("expected one %s helper", functionName)
		}
	}
}

func TestPythonCodegenAcceptsOpenEnumsAndMissingMockKeys(t *testing.T) {
	connectorDirectory := filepath.Join("..", "..", "connectors", "atlassian", "bitbucket")
	manifest, err := load(filepath.Join(connectorDirectory, "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	graph, err := gomodel.Load(filepath.Join(connectorDirectory, "go"), []string{
		"ListRepositoriesInput", "RepositoryPage", "ListPullRequestsInput", "PullRequestPage",
	})
	if err != nil {
		t.Fatal(err)
	}
	for index := range graph.Models {
		if graph.Models[index].Name == "RepositoryPage" {
			graph.Models[index].Fields = append(graph.Models[index].Fields, gomodel.Field{
				Name: "state", Type: gomodel.Type{Kind: gomodel.Enum, EnumBase: gomodel.String, EnumValues: []string{"open", "closed"}},
			}, gomodel.Field{
				Name: "from", Type: gomodel.Type{Kind: gomodel.Enum, EnumBase: gomodel.String, EnumValues: []string{"source"}},
			})
		}
	}
	generated, err := renderPythonCodegen(pythonCodegenInput{
		Manifest: manifest, Models: graph.Models, PackageName: "atlassian_bitbucket", MockPackageName: "bitbucketmock",
	})
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(generated["models.py"], "state: str = _dataclass_field(kw_only=True)") {
		t.Error("required open enum must retain its Go field order as a keyword-only string")
	}
	if strings.Contains(generated["models.py"], "Literal[") {
		t.Error("provider enums are open sets")
	}
	if !strings.Contains(generated["mock.py"], "state=''") {
		t.Error("mock output must supply the Go zero value for an omitted required enum")
	}
	if !strings.Contains(generated["mock.py"], "from_=''") {
		t.Error("mock output must escape a missing required field whose wire name is a Python keyword")
	}
	command := exec.Command("python3", "-c", "import ast, sys; ast.parse(sys.stdin.read())")
	command.Stdin = strings.NewReader(generated["mock.py"])
	if output, err := command.CombinedOutput(); err != nil {
		t.Fatalf("generated mock syntax: %v: %s", err, output)
	}
}

func TestPythonCodegenPreservesOptionalPointerPresence(t *testing.T) {
	connectorDirectory := filepath.Join("..", "..", "connectors", "atlassian", "bitbucket")
	manifest, err := load(filepath.Join(connectorDirectory, "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	graph, err := gomodel.Load(filepath.Join(connectorDirectory, "go"), []string{
		"ListRepositoriesInput", "RepositoryPage", "ListPullRequestsInput", "PullRequestPage",
	})
	if err != nil {
		t.Fatal(err)
	}
	for index := range graph.Models {
		if graph.Models[index].Name != "ListRepositoriesInput" {
			continue
		}
		graph.Models[index].Fields = append(graph.Models[index].Fields,
			gomodel.Field{Name: "isCompleted", Type: gomodel.Type{Kind: gomodel.Bool}, Optional: true, HasPresence: true},
			gomodel.Field{Name: "waitTimeSeconds", Type: gomodel.Type{Kind: gomodel.Int}, Optional: true, HasPresence: true},
			gomodel.Field{Name: "items", Type: gomodel.Type{Kind: gomodel.List, Elem: &gomodel.Type{Kind: gomodel.String}, Nullable: true}, Optional: true, HasPresence: true},
		)
	}
	generated, err := renderPythonCodegen(pythonCodegenInput{
		Manifest: manifest, Models: graph.Models, PackageName: "atlassian_bitbucket", MockPackageName: "bitbucketmock",
	})
	if err != nil {
		t.Fatal(err)
	}
	for _, expected := range []string{
		"is_completed: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isCompleted', 'dex_json_omit_default': True})",
		"wait_time_seconds: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'waitTimeSeconds', 'dex_json_omit_default': True})",
		"items: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})",
	} {
		if !strings.Contains(generated["models.py"], expected) {
			t.Errorf("missing pointer presence model field %q", expected)
		}
	}
}

func TestPythonGenerateCheckDetectsModelDrift(t *testing.T) {
	_, manifestPath, packageDirectory := writePythonGenerationFixture(t)
	if err := generate([]string{"--lang", "python", manifestPath}); err != nil {
		t.Fatal(err)
	}
	if err := generate([]string{"--check", "--lang", "python", manifestPath}); err != nil {
		t.Fatal(err)
	}
	modelPath := filepath.Join(packageDirectory, "_generated", "models.py")
	if err := os.WriteFile(modelPath, []byte("# drift\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := generate([]string{"--lang", "python", "--check", manifestPath}); err == nil || !strings.Contains(err.Error(), "stale") {
		t.Fatalf("expected Python model drift, got %v", err)
	}
}

// writePythonGenerationFixture copies the Bitbucket connector with only its Python package declared.
// It returns the connector directory, manifest path, and Python import package directory.
func writePythonGenerationFixture(t *testing.T) (string, string, string) {
	t.Helper()
	manifestSource := filepath.Join("..", "..", "connectors", "atlassian", "bitbucket", "connector.yaml")
	manifestContents, err := os.ReadFile(manifestSource)
	if err != nil {
		t.Fatal(err)
	}
	var manifestDocument map[string]any
	if err := yaml.Unmarshal(manifestContents, &manifestDocument); err != nil {
		t.Fatal(err)
	}
	manifestSpecification, ok := manifestDocument["spec"].(map[string]any)
	if !ok {
		t.Fatal("Bitbucket manifest has no spec")
	}
	languageDeclarations, ok := manifestSpecification["languages"].(map[string]any)
	if !ok {
		t.Fatal("Bitbucket manifest has no language declarations")
	}
	pythonDeclaration, ok := languageDeclarations["python"]
	if !ok {
		t.Fatal("Bitbucket manifest has no Python declaration")
	}
	// Keep the Python drift fixture independent of the real connector's other language packages.
	manifestSpecification["languages"] = map[string]any{"python": pythonDeclaration}
	manifestContents, err = yaml.Marshal(manifestDocument)
	if err != nil {
		t.Fatal(err)
	}
	projectContents, err := os.ReadFile(filepath.Join(filepath.Dir(manifestSource), "python", "pyproject.toml"))
	if err != nil {
		t.Fatal(err)
	}
	repository := t.TempDir()
	connectorDirectory := filepath.Join(repository, "connectors", "atlassian", "bitbucket")
	manifestPath := filepath.Join(connectorDirectory, "connector.yaml")
	packageDirectory := filepath.Join(connectorDirectory, "python", "src", "dex_connectors", "atlassian_bitbucket")
	fixtureFiles := map[string][]byte{
		filepath.Join(repository, "catalog.yaml"): []byte("directories: []\n"),
		manifestPath: manifestContents,
		filepath.Join(packageDirectory, "__init__.py"):                []byte(""),
		filepath.Join(connectorDirectory, "python", "pyproject.toml"): projectContents,
	}
	for path, contents := range fixtureFiles {
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, contents, 0o644); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.CopyFS(filepath.Join(connectorDirectory, "go"), os.DirFS(filepath.Join(filepath.Dir(manifestSource), "go"))); err != nil {
		t.Fatal(err)
	}
	return connectorDirectory, manifestPath, packageDirectory
}

func TestPythonGenerateOwnsSharedDataCopiesFromConnectorRoot(t *testing.T) {
	connectorDirectory, _, packageDirectory := writePythonGenerationFixture(t)
	writeFixtureFile(t, filepath.Join(connectorDirectory, "table.json"), "[1]\n")
	// A root file with a reserved package name must not replace the package's own metadata.
	writeFixtureFile(t, filepath.Join(connectorDirectory, "dex-connector.json"), "{}\n")
	packageMetadata := filepath.Join(packageDirectory, "dex-connector.json")
	writeFixtureFile(t, packageMetadata, "{\"connectorId\":\"bitbucket\"}\n")
	t.Chdir(connectorDirectory)

	if err := generate([]string{"--lang", "python", "connector.yaml"}); err != nil {
		t.Fatal(err)
	}
	if err := generate([]string{"--check", "--lang", "python", "connector.yaml"}); err != nil {
		t.Fatal(err)
	}
	dataDirectory := filepath.Join(packageDirectory, "_generated", "data")
	for name, expected := range map[string]string{"table.json": "[1]\n", "dex-connector.json": "{}\n"} {
		if contents, err := os.ReadFile(filepath.Join(dataDirectory, name)); err != nil || string(contents) != expected {
			t.Fatalf("generated copy %s = %q, %v", name, contents, err)
		}
	}
	if contents, err := os.ReadFile(packageMetadata); err != nil || string(contents) != "{\"connectorId\":\"bitbucket\"}\n" {
		t.Fatalf("package metadata changed: %q, %v", contents, err)
	}

	if err := os.Remove(filepath.Join(connectorDirectory, "table.json")); err != nil {
		t.Fatal(err)
	}
	orphan := filepath.Join("python", "src", "dex_connectors", "atlassian_bitbucket", "_generated", "data", "table.json")
	if err := generate([]string{"--check", "--lang", "python", "connector.yaml"}); err == nil || !strings.Contains(err.Error(), "stale: "+orphan) {
		t.Fatalf("expected orphaned copy to be stale, got %v", err)
	}
	orphanSubtree := filepath.Join(dataDirectory, "orphan")
	writeFixtureFile(t, filepath.Join(orphanSubtree, "nested", "asset.json"), "{}\n")
	if err := generate([]string{"--check", "--lang", "python", "connector.yaml"}); err == nil || !strings.Contains(err.Error(), "stale") {
		t.Fatalf("expected orphaned subtree to be stale, got %v", err)
	}
	if err := generate([]string{"--lang", "python", "connector.yaml"}); err != nil {
		t.Fatal(err)
	}
	for _, path := range []string{orphan, orphanSubtree} {
		if _, err := os.Lstat(path); !os.IsNotExist(err) {
			t.Fatalf("orphaned path %s was not removed: %v", path, err)
		}
	}
	if err := generate([]string{"--check", "--lang", "python", "connector.yaml"}); err != nil {
		t.Fatal(err)
	}
}

func TestPythonGenerateRejectsUnpackagedEntriesFromConnectorRoot(t *testing.T) {
	const outsideSentinel = "outside bytes\n"
	for _, test := range []struct {
		name    string
		path    string
		create  func(t *testing.T, path, outsideDirectory string)
		problem string
	}{
		{name: "generated copy link", path: "_generated/data/table.json", problem: "cannot contain symlinks",
			create: func(t *testing.T, path, _ string) { symlinkFixture(t, "../../../../../../table.json", path) }},
		{name: "unowned file link", path: "other.json", problem: "cannot contain symlinks",
			create: func(t *testing.T, path, _ string) { symlinkFixture(t, "../../../../table.json", path) }},
		{name: "hidden directory resource link", path: ".custom/asset.json", problem: "cannot contain symlinks",
			create: func(t *testing.T, path, _ string) { symlinkFixture(t, "../../../../../table.json", path) }},
		{name: "parent directory link", path: "_generated/data", problem: "cannot contain symlinks",
			create: func(t *testing.T, path, outsideDirectory string) { symlinkFixture(t, outsideDirectory, path) }},
		{name: "named pipe", path: "_generated/data/table.json", problem: "must be regular files",
			create: func(t *testing.T, path, _ string) {
				if err := syscall.Mkfifo(path, 0o644); err != nil {
					t.Fatal(err)
				}
			}},
	} {
		t.Run(test.name, func(t *testing.T) {
			_, packageDirectory := writeRegisteredPythonGenerationFixture(t)
			// A stale-looking file outside the package proves generation neither removes nor writes through links.
			outsideDirectory := t.TempDir()
			writeFixtureFile(t, filepath.Join(outsideDirectory, "stale.json"), outsideSentinel)
			path := filepath.Join(packageDirectory, filepath.FromSlash(test.path))
			if err := os.RemoveAll(path); err != nil {
				t.Fatal(err)
			}
			if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
				t.Fatal(err)
			}
			test.create(t, path, outsideDirectory)
			for _, arguments := range [][]string{
				{"--check", "--lang", "python", "connector.yaml"},
				{"--lang", "python", "connector.yaml"},
				{"--check", "connector.yaml"},
				{"connector.yaml"},
			} {
				err := generate(arguments)
				if err == nil || !strings.Contains(err.Error(), test.problem) {
					t.Fatalf("generate %v accepted %s: %v", arguments, test.name, err)
				}
			}
			entries, err := os.ReadDir(outsideDirectory)
			if err != nil || len(entries) != 1 {
				t.Fatalf("generation changed the outside directory: %v, %v", entries, err)
			}
			if contents, err := os.ReadFile(filepath.Join(outsideDirectory, "stale.json")); err != nil || string(contents) != outsideSentinel {
				t.Fatalf("outside sentinel changed: %q, %v", contents, err)
			}
		})
	}
}

func TestGenerateRejectsUndeclaredPythonDirectoryLink(t *testing.T) {
	connectorDirectory, _ := writeRegisteredPythonGenerationFixture(t)
	manifestContents, err := os.ReadFile("connector.yaml")
	if err != nil {
		t.Fatal(err)
	}
	var manifestDocument map[string]any
	if err := yaml.Unmarshal(manifestContents, &manifestDocument); err != nil {
		t.Fatal(err)
	}
	delete(manifestDocument["spec"].(map[string]any), "languages")
	manifestContents, err = yaml.Marshal(manifestDocument)
	if err != nil {
		t.Fatal(err)
	}
	writeFixtureFile(t, filepath.Join(connectorDirectory, "connector.yaml"), string(manifestContents))
	outsidePackage := t.TempDir()
	outsideMetadata := filepath.Join(outsidePackage, "src", "dex_connectors", "atlassian_bitbucket", "dex-connector.json")
	writeFixtureFile(t, outsideMetadata, "outside metadata\n")
	if err := os.RemoveAll(filepath.Join(connectorDirectory, "python")); err != nil {
		t.Fatal(err)
	}
	symlinkFixture(t, outsidePackage, filepath.Join(connectorDirectory, "python"))
	for _, arguments := range [][]string{{"--check", "connector.yaml"}, {"connector.yaml"}} {
		if err := generate(arguments); err == nil || !strings.Contains(err.Error(), "cannot contain symlinks") {
			t.Fatalf("generate %v accepted a linked python directory: %v", arguments, err)
		}
	}
	if contents, err := os.ReadFile(outsideMetadata); err != nil || string(contents) != "outside metadata\n" {
		t.Fatalf("outside metadata changed: %q, %v", contents, err)
	}
}

// writeRegisteredPythonGenerationFixture registers the Python fixture in its catalog, enters the
// connector directory, and proves every generation entry point succeeds before a test breaks it.
func writeRegisteredPythonGenerationFixture(t *testing.T) (connectorDirectory, packageDirectory string) {
	t.Helper()
	connectorDirectory, _, packageDirectory = writePythonGenerationFixture(t)
	writeFixtureFile(t, filepath.Join(connectorDirectory, "table.json"), "[1]\n")
	// The full generation entry point resolves the connector through the catalog.
	writeFixtureFile(t, filepath.Join(connectorDirectory, "..", "..", "..", "catalog.yaml"),
		"apiVersion: connectors.dex.dev/catalog-source/v1alpha1\nkind: ConnectorCatalogSource\ndirectories:\n  - connectors/atlassian/bitbucket\n")
	scenarios, err := os.ReadFile(filepath.Join("..", "..", "conformance", "connectors", "atlassian", "bitbucket", "scenarios.json"))
	if err != nil {
		t.Fatal(err)
	}
	writeFixtureFile(t, filepath.Join(connectorDirectory, "..", "..", "..", "conformance", "connectors", "atlassian", "bitbucket", "scenarios.json"), string(scenarios))
	t.Chdir(connectorDirectory)
	for _, arguments := range [][]string{
		{"--lang", "python", "connector.yaml"},
		{"connector.yaml"},
		{"--check", "connector.yaml"},
		{"--check", "--lang", "python", "connector.yaml"},
	} {
		if err := generate(arguments); err != nil {
			t.Fatalf("generate %v: %v", arguments, err)
		}
	}
	return connectorDirectory, packageDirectory
}

func symlinkFixture(t *testing.T, target, path string) {
	t.Helper()
	if err := os.Symlink(target, path); err != nil {
		t.Fatal(err)
	}
}

func writeFixtureFile(t *testing.T, path, contents string) {
	t.Helper()
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, []byte(contents), 0o644); err != nil {
		t.Fatal(err)
	}
}

func TestPythonGenerateWritesAndRemovesTriggerBindings(t *testing.T) {
	manifestSource := filepath.Join("..", "..", "connectors", "atlassian", "bitbucket", "connector.yaml")
	manifestContents, err := os.ReadFile(manifestSource)
	if err != nil {
		t.Fatal(err)
	}
	var manifestDocument map[string]any
	if err := yaml.Unmarshal(manifestContents, &manifestDocument); err != nil {
		t.Fatal(err)
	}
	specification := manifestDocument["spec"].(map[string]any)
	python := specification["languages"].(map[string]any)["python"].(map[string]any)
	python["operations"] = []any{"listRepositories", "listPullRequests"}
	specification["languages"] = map[string]any{"python": python}
	specification["triggers"] = []any{map[string]any{
		"name": "repositoryPushed", "goName": "RepositoryPushed", "eventType": "RepositoryPushedEvent",
		"configurationType": "RepositoryPushedConfiguration", "description": "Receive a repository push.",
	}}
	writeManifest := func(declared []any) string {
		python["triggers"] = declared
		contents, err := yaml.Marshal(manifestDocument)
		if err != nil {
			t.Fatal(err)
		}
		return string(contents)
	}
	projectContents, err := os.ReadFile(filepath.Join(filepath.Dir(manifestSource), "python", "pyproject.toml"))
	if err != nil {
		t.Fatal(err)
	}
	repository := t.TempDir()
	connectorDirectory := filepath.Join(repository, "connectors", "atlassian", "bitbucket")
	manifestPath := filepath.Join(connectorDirectory, "connector.yaml")
	packageDirectory := filepath.Join(connectorDirectory, "python", "src", "dex_connectors", "atlassian_bitbucket")
	goModels := "package bitbucket\ntype ListRepositoriesInput struct{}\ntype RepositoryPage struct{}\ntype ListPullRequestsInput struct{}\ntype PullRequestPage struct{}\n" +
		"type RepositoryPushedEvent struct{ Ref string `json:\"ref\"` }\ntype RepositoryPushedConfiguration struct{ Branches []string `json:\"branches,omitempty\"` }\n"
	write := func(path, contents string) {
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, []byte(contents), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	write(filepath.Join(repository, "catalog.yaml"), "directories: []\n")
	write(manifestPath, writeManifest([]any{"repositoryPushed"}))
	write(filepath.Join(connectorDirectory, "go", "go.mod"), "module example.com/bitbucket\n\ngo 1.24\n")
	write(filepath.Join(connectorDirectory, "go", "models.go"), goModels)
	write(filepath.Join(packageDirectory, "__init__.py"), "")
	write(filepath.Join(connectorDirectory, "python", "pyproject.toml"), string(projectContents))
	generatedTriggers := filepath.Join(packageDirectory, "_generated", "triggers.py")
	run := func() {
		t.Helper()
		if err := generate([]string{"--lang", "python", manifestPath}); err != nil {
			t.Fatal(err)
		}
		if err := generate([]string{"--check", "--lang", "python", manifestPath}); err != nil {
			t.Fatal(err)
		}
	}
	run()
	triggers, err := os.ReadFile(generatedTriggers)
	if err != nil {
		t.Fatal(err)
	}
	for _, fragment := range []string{"def define_repository_pushed_trigger_binding(", "def decode_repository_pushed_trigger_configuration(", `_strict_configuration("repositoryPushed", value, RepositoryPushedConfiguration, 'configuration')`} {
		if !strings.Contains(string(triggers), fragment) {
			t.Errorf("generated triggers.py lacks %q", fragment)
		}
	}
	models, err := os.ReadFile(filepath.Join(packageDirectory, "_generated", "models.py"))
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(models), "class RepositoryPushedEvent:") || !strings.Contains(string(models), "class RepositoryPushedConfiguration:") {
		t.Error("generated models.py lacks the Trigger event and configuration models")
	}
	// A handwritten facade opts out of the generated factories, as steps.py does.
	write(filepath.Join(packageDirectory, "triggers.py"), "# connectorctl: handwritten facade\n")
	run()
	if _, err := os.Stat(generatedTriggers); !os.IsNotExist(err) {
		t.Fatalf("handwritten triggers.py must suppress generated triggers.py, got %v", err)
	}
	if err := os.Remove(filepath.Join(packageDirectory, "triggers.py")); err != nil {
		t.Fatal(err)
	}
	run()
	if _, err := os.Stat(generatedTriggers); err != nil {
		t.Fatal(err)
	}
	// Emptying the Trigger list removes the generated module.
	write(manifestPath, writeManifest([]any{}))
	run()
	if _, err := os.Stat(generatedTriggers); !os.IsNotExist(err) {
		t.Fatalf("generated triggers.py must be removed when no Python Trigger is declared, got %v", err)
	}
}

func TestPythonCodegenDecodesOptionalAndTypedConfiguration(t *testing.T) {
	for _, testCase := range []struct {
		name string
		path string
	}{
		{"postgresql", filepath.Join("..", "..", "connectors", "postgresql", "connector.yaml")},
		{"oauth2", filepath.Join("..", "..", "connectors", "superdurable", "oauth2-http", "connector.yaml")},
		{"sqs", filepath.Join("..", "..", "connectors", "amazon", "sqs", "connector.yaml")},
		{"mixpanel", filepath.Join("..", "..", "connectors", "mixpanel", "connector.yaml")},
	} {
		t.Run(testCase.name, func(t *testing.T) {
			manifest, err := load(testCase.path)
			if err != nil {
				t.Fatal(err)
			}
			operationNames := make([]string, 0, len(manifest.Spec.Operations))
			for _, operation := range manifest.Spec.Operations {
				operationNames = append(operationNames, operation.Name)
			}
			if manifest.Spec.Languages == nil {
				manifest.Spec.Languages = &schema.Languages{}
			}
			manifest.Spec.Languages.Python = &schema.LanguagePackage{Operations: operationNames}
			generated, err := renderPythonCodegen(pythonCodegenInput{
				Manifest: manifest, Models: []gomodel.Model{}, PackageName: "configuration_fixture", MockPackageName: "fixturemock",
			})
			if err != nil {
				t.Fatal(err)
			}
			payload, err := json.Marshal(map[string]string{
				"case": testCase.name, "config": generated["config.py"], "connection": generated["connection.py"],
			})
			if err != nil {
				t.Fatal(err)
			}
			const script = `import ast, dataclasses, json, sys, typing
sources = json.load(sys.stdin)
config = next(node for node in ast.parse(sources["config"]).body if isinstance(node, ast.ClassDef) and node.name == "Config")
decode = next(node for node in ast.parse(sources["connection"]).body if isinstance(node, ast.FunctionDef) and node.name == "_decode_config")
namespace = {"dataclass": dataclasses.dataclass, "Any": typing.Any}
exec(compile(ast.Module(body=[config, decode], type_ignores=[]), "generated.py", "exec"), namespace)
decode_config = namespace["_decode_config"]
if sources["case"] == "postgresql":
    required = {"host": "db.example", "database": "app", "user": "dex_app"}
    assert decode_config(required).ssl_mode == "require"
    assert decode_config({**required, "sslMode": "verify-full"}).ssl_mode == "verify-full"
    try:
        decode_config({**required, "sslMode": "unknown"})
    except ValueError:
        pass
    else:
        raise AssertionError("invalid PostgreSQL enum was accepted")
elif sources["case"] == "oauth2":
    required = {"authorizationEndpoint": "https://auth.example", "tokenEndpoint": "https://auth.example/token", "apiBaseUrl": "https://api.example", "scopes": ["openid", "profile"]}
    value = decode_config(required)
    assert value.scopes == ("openid", "profile")
    assert value.token_endpoint_auth_method == "client_secret_post"
    try:
        decode_config({**required, "scopes": "openid"})
    except ValueError:
        pass
    else:
        raise AssertionError("stringList accepted a string")
elif sources["case"] == "sqs":
    value = decode_config({})
    assert value.region == "us-east-1"
    assert value.endpoint == ""
    assert value.default_queue_url == ""
    assert decode_config({"endpoint": "https://sqs.example"}).endpoint == "https://sqs.example"
else:
    assert decode_config({}).project_id == 0
`
			command := exec.Command("python3", "-c", script)
			command.Stdin = bytes.NewReader(payload)
			if output, err := command.CombinedOutput(); err != nil {
				t.Fatalf("generated configuration failed: %v: %s", err, output)
			}
		})
	}
}

func TestPythonCodegenAcceptsAbsentAndBlankOptionalCredentials(t *testing.T) {
	manifestPath := filepath.Join("..", "..", "connectors", "amazon", "s3", "connector.yaml")
	manifest, err := load(manifestPath)
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages = &schema.Languages{Python: &schema.LanguagePackage{Operations: []string{manifest.Spec.Operations[0].Name}, Triggers: []string{}}}
	generated, err := renderPythonCodegen(pythonCodegenInput{
		Manifest: manifest, PackageName: "amazon_s3", MockPackageName: "s3mock",
	})
	if err != nil {
		t.Fatal(err)
	}
	payload, err := json.Marshal(map[string]string{"config": generated["config.py"], "connection": generated["connection.py"]})
	if err != nil {
		t.Fatal(err)
	}
	const script = `import ast, asyncio, dataclasses, json, sys, types, typing
sources = json.load(sys.stdin)
config_nodes = [node for node in ast.parse(sources["config"]).body if isinstance(node, ast.ClassDef) and node.name in ("Config", "Credentials")]
connection_nodes = [node for node in ast.parse(sources["connection"]).body if isinstance(node, ast.ClassDef) and node.name in ("CredentialMaterialError", "_ProjectCredentialSource") or isinstance(node, ast.FunctionDef) and node.name == "_decode_config"]
class SecretString:
    def __init__(self, value): self.value = value
namespace = {"dataclass": dataclasses.dataclass, "Any": typing.Any, "SecretString": SecretString}
module = ast.Module(body=[ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0), *config_nodes, *connection_nodes], type_ignores=[])
exec(compile(ast.fix_missing_locations(module), "generated.py", "exec"), namespace)
decode = namespace["_decode_config"]
assert decode({"region": "", "listPageSize": "", "endpoint": ""}).region == "us-east-1"
assert decode({"region": "", "listPageSize": ""}).list_page_size == 100
assert decode({"endpoint": ""}).endpoint == ""
class Project:
    def __init__(self, material): self.material = material
    async def resolve_credential(self, key, call_id): return self.material
source = namespace["_ProjectCredentialSource"]
required = {"access_key_id": "key", "secret_access_key": "secret"}
for material in (required, {**required, "session_token": ""}):
    credentials = asyncio.run(source(Project(material), object()).resolve(types.SimpleNamespace(id="call")))
    assert credentials.session_token.value == ""
credentials = asyncio.run(source(Project({**required, "session_token": "temporary"}), object()).resolve(types.SimpleNamespace(id="call")))
assert credentials.session_token.value == "temporary"
for material in ({"secret_access_key": "secret"}, {**required, "session_token": 42}):
    try:
        asyncio.run(source(Project(material), object()).resolve(types.SimpleNamespace(id="call")))
    except ValueError:
        pass
    else:
        raise AssertionError("invalid credential material was accepted")
`
	command := exec.Command("python3", "-c", script)
	command.Stdin = bytes.NewReader(payload)
	if output, err := command.CombinedOutput(); err != nil {
		t.Fatalf("generated optional credential behavior failed: %v: %s", err, output)
	}
}

func TestPythonCodegenCreatesRealNestedMockFacades(t *testing.T) {
	for _, connectorDirectory := range []string{
		"365api",
		filepath.Join("amazon", "sqs"),
		filepath.Join("google", "calendar"),
		filepath.Join("microsoft", "outlook-calendar"),
		filepath.Join("superdurable", "oauth2-http"),
	} {
		t.Run(connectorDirectory, func(t *testing.T) {
			manifest, err := load(filepath.Join("..", "..", "connectors", connectorDirectory, "connector.yaml"))
			if err != nil {
				t.Fatal(err)
			}
			if manifest.Spec.Languages == nil {
				manifest.Spec.Languages = &schema.Languages{}
			}
			operationNames := make([]string, 0, len(manifest.Spec.Operations))
			modelNames := make(map[string]bool)
			for _, operation := range manifest.Spec.Operations {
				operationNames = append(operationNames, operation.Name)
				modelNames[operation.InputType] = true
				modelNames[operation.OutputType] = true
			}
			manifest.Spec.Languages.Python = &schema.LanguagePackage{Operations: operationNames}
			repository := t.TempDir()
			if err := os.WriteFile(filepath.Join(repository, "catalog.yaml"), []byte("directories: []\n"), 0o644); err != nil {
				t.Fatal(err)
			}
			fixtureDirectory := filepath.Join(repository, "connectors", connectorDirectory)
			goDirectory := filepath.Join(fixtureDirectory, "go")
			if err := os.MkdirAll(goDirectory, 0o755); err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(filepath.Join(goDirectory, "go.mod"), []byte("module example.com/mockfixture\n\ngo 1.24\n"), 0o644); err != nil {
				t.Fatal(err)
			}
			models := "package mockfixture\n"
			for name := range modelNames {
				models += "type " + name + " struct{}\n"
			}
			if err := os.WriteFile(filepath.Join(goDirectory, "models.go"), []byte(models), 0o644); err != nil {
				t.Fatal(err)
			}
			packageName := pythonImportPackageName(filepath.ToSlash(filepath.Join("connectors", connectorDirectory)))
			packageDirectory := filepath.Join(fixtureDirectory, "python", "src", "dex_connectors", packageName)
			if err := os.MkdirAll(packageDirectory, 0o755); err != nil {
				t.Fatal(err)
			}
			if err := os.WriteFile(filepath.Join(packageDirectory, "__init__.py"), []byte(""), 0o644); err != nil {
				t.Fatal(err)
			}
			files, err := generatedPythonFiles(filepath.Join(fixtureDirectory, "connector.yaml"), manifest, newConnectorGoPackage(filepath.Join(fixtureDirectory, "connector.yaml")))
			if err != nil {
				t.Fatal(err)
			}
			mockPackageName := manifest.Spec.Codegen.Go.Package + "mock"
			facadePath := filepath.Join(packageDirectory, mockPackageName, "__init__.py")
			if !bytes.Contains(files[facadePath], []byte("from .._generated.mock import *")) {
				t.Errorf("missing generated public mock module %s", facadePath)
			}
			generatedMockPath := filepath.Join(packageDirectory, "_generated", "mock.py")
			modulePath := "dex_connectors." + packageName + "." + mockPackageName
			if !bytes.Contains(files[generatedMockPath], []byte(modulePath)) {
				t.Errorf("mock helpers do not name the real %s module", modulePath)
			}
		})
	}
}

func TestPythonCodegenUsesHistoricalInlineModelNames(t *testing.T) {
	for _, testCase := range []struct {
		connector   string
		packageName string
		publicName  string
		goName      string
	}{
		{"cloudflare", "cloudflare", "PurgeRequest", "CachePurgeResult"},
		{"vercel", "vercel", "Pagination", "DeploymentsPagePagination"},
	} {
		t.Run(testCase.connector, func(t *testing.T) {
			manifestPath := filepath.Join("..", "..", "connectors", testCase.connector, "connector.yaml")
			manifest, err := load(manifestPath)
			if err != nil {
				t.Fatal(err)
			}
			files, err := generatedPythonFiles(manifestPath, manifest, newConnectorGoPackage(manifestPath))
			if err != nil {
				t.Fatal(err)
			}
			mockPath := filepath.Join(filepath.Dir(manifestPath), "python", "src", "dex_connectors", testCase.packageName, "_generated", "mock.py")
			source := string(files[mockPath])
			if !strings.Contains(source, testCase.publicName+"(") {
				t.Errorf("mock output does not construct %s", testCase.publicName)
			}
			if strings.Contains(source, "from ..models import "+testCase.goName) {
				t.Errorf("mock exposes Go inline name %s", testCase.goName)
			}
		})
	}
}

func TestPythonPublishedModelNamesPreventExternalNameCollision(t *testing.T) {
	modelPath := filepath.Join(t.TempDir(), "models.py")
	if err := os.WriteFile(modelPath, []byte("class ExternalFirstItem:\n    pass\n\nclass v1Item:\n    pass\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	publishedNames, err := publishedPythonModelNames(modelPath)
	if err != nil {
		t.Fatal(err)
	}
	goDirectory := filepath.Join("..", "..", "internal", "codegen", "gomodel", "testdata", "models")
	_, err = gomodel.Load(goDirectory, []string{"ExternalFirstItem", "ExternalSameName"}, publishedNames...)
	if err == nil || !strings.Contains(err.Error(), `Go model name "v1Item" conflicts`) {
		t.Fatalf("published Python model name was renamed: %v", err)
	}
}

func TestPythonNanosecondTimestampFieldsKeepStringWireValues(t *testing.T) {
	manifest, err := load(filepath.Join("..", "..", "connectors", "newsapi", "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	manifest.Spec.Languages.Python.TimestampFormat = "rfc3339Nano"
	generated, err := renderPythonCodegen(pythonCodegenInput{
		Manifest: manifest,
		Models: []gomodel.Model{{Name: "TimestampFixture", Fields: []gomodel.Field{
			{Name: "submittedAt", Type: gomodel.Type{Kind: gomodel.Time}, Optional: true},
			{Name: "updatedAt", Type: gomodel.Type{Kind: gomodel.Time, Nullable: true}, Optional: true},
		}}},
		PackageName: "newsapi", MockPackageName: "newsapimock",
	})
	if err != nil {
		t.Fatal(err)
	}
	models := generated["models.py"]
	for _, want := range []string{
		"submitted_at: str = _dataclass_field(default='0001-01-01T00:00:00Z'",
		"updated_at: str | None = _dataclass_field(default=None",
		"canonical_go_timestamp(timestamp, 'submitted_at')",
		"format_rfc3339_nano(timestamp)",
	} {
		if !strings.Contains(models, want) {
			t.Errorf("nanosecond model omits %q:\n%s", want, models)
		}
	}
	if strings.Contains(models, "dex_json_format") {
		t.Error("Dex datetime codec would truncate a nine-digit timestamp")
	}
}

func TestPythonTimestampInputMatchesGoJSONFixture(t *testing.T) {
	command := exec.Command("python3", filepath.Join("..", "..", "script", "python_timestamp_parity_test.py"))
	output, err := command.CombinedOutput()
	if err != nil {
		t.Fatalf("Go timestamp fixture replay failed: %v\n%s", err, output)
	}
}

func TestPythonDatetimeTimestampFieldsParseGoInputsBeforeInvoke(t *testing.T) {
	manifest, err := load(filepath.Join("..", "..", "connectors", "newsapi", "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	generated, err := renderPythonCodegen(pythonCodegenInput{
		Manifest: manifest,
		Models: []gomodel.Model{{Name: "TimestampInput", Fields: []gomodel.Field{
			{Name: "updatedSince", Type: gomodel.Type{Kind: gomodel.Time}},
		}}},
		PackageName: "newsapi", MockPackageName: "newsapimock",
	})
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(generated["models.py"], "parse_go_datetime(self.updated_since, 'updated_since')") {
		t.Fatal("generated datetime input does not parse Go timestamp strings")
	}
	if !strings.Contains(generated["timestamps.py"], "cannot be represented exactly as datetime") {
		t.Fatal("generated datetime parser does not reject lost precision")
	}
}

func TestPythonGeneratedModelCommentsDoNotEndInWhitespace(t *testing.T) {
	manifest, err := load(filepath.Join("..", "..", "connectors", "newsapi", "connector.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	generated, err := renderPythonCodegen(pythonCodegenInput{
		Manifest: manifest,
		Models: []gomodel.Model{{
			Name:    "SearchArticlesInput",
			Comment: "First line\n\nSecond line",
			Fields: []gomodel.Field{{
				Name: "query", Type: gomodel.Type{Kind: gomodel.String},
				Comment: "Field first line\n\nField second line",
			}},
		}},
		PackageName: "newsapi", MockPackageName: "newsapimock",
	})
	if err != nil {
		t.Fatal(err)
	}
	models := generated["models.py"]
	if !strings.Contains(models, "# First line\n#\n# Second line") || !strings.Contains(models, "    # Field first line\n    #\n    # Field second line") {
		t.Fatalf("blank model comment lines were not preserved without trailing whitespace:\n%s", models)
	}
	for _, line := range strings.Split(models, "\n") {
		if strings.TrimRight(line, " \t") != line {
			t.Fatalf("generated Python model comment ends in whitespace: %q", line)
		}
	}
}
