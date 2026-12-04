// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package qingcloud

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	credentials := Credentials{AccessKeyID: "REDACTED_QINGCLOUD_ACCESS_KEY", SecretAccessKey: sdkgo.NewSecretString("REDACTED_QINGCLOUD_SECRET")}
	if scenario.Name == "describeZones-defect" {
		credentials = Credentials{}
	}
	if scenario.Name == "describeZones-punctuation-key" {
		credentials.AccessKeyID = "demo*~+/=!"
	}
	config := Config{BaseURL: endpoint}
	if strings.HasPrefix(scenario.Name, "describeZones-oversized-") {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	client.now = conformanceFixedClock(t, scenario)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"describeZones": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.DescribeZones(), testConnection),
	}}
}
