// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package taosdata

import (
	"encoding/json"
	"net/http"
	"os"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

type conformanceEnvironment struct {
	URL   string `json:"url"`
	Token string `json:"token"`
}

func scenarioEnvironment(t *testing.T, name string) conformanceEnvironment {
	t.Helper()
	contents, err := os.ReadFile("../../../conformance/connectors/taosdata/test-environments.json")
	require.NoError(t, err)
	var environments map[string]conformanceEnvironment
	require.NoError(t, json.Unmarshal(contents, &environments))
	return environments[name]
}

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	credentials := Credentials{CloudURL: sdkgo.NewSecretString("https://gw.us-central-1.gcp.cloud.tdengine.com"), CloudToken: sdkgo.NewSecretString("secret-cloud-token")}
	environment := scenarioEnvironment(t, scenario.Name)
	if environment.URL != "" {
		credentials.CloudURL = sdkgo.NewSecretString(environment.URL)
	}
	if environment.Token != "" {
		credentials.CloudToken = sdkgo.NewSecretString(environment.Token)
	}
	if scenario.Name == "listDatabases-defect" {
		credentials.CloudURL = sdkgo.NewSecretString("")
	}
	config := Config{}
	if strings.HasSuffix(scenario.Name, "-small-limit") {
		config.MaxResponseBytes = 32
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listDatabases": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListDatabases(), testConnection),
	}}
}
