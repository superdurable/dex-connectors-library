// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package huaweicloud

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, _ string, transport *http.Client) conformanceInvoker {
	t.Helper()
	credentials := Credentials{
		AccountName: sdkgo.NewSecretString("example-account"),
		IAMUsername: sdkgo.NewSecretString("example-user"),
		IAMPassword: sdkgo.NewSecretString("synthetic-test-password"),
	}
	if scenario.Name == "listAccessibleProjects-defect" {
		credentials = Credentials{}
	}
	if scenario.Name == "listAccessibleProjects-wide-credential" {
		credentials.AccountName = sdkgo.NewSecretString(strings.Repeat("界", 171))
	}
	config := Config{}
	if strings.HasSuffix(scenario.Name, "-oversizedAuth") {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"listAccessibleProjects": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListAccessibleProjects(), testConnection),
	}}
}
