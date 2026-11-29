// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package sns

import (
	"context"
	"crypto/x509"
	"encoding/json"
	"errors"
	"net/http"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo/webhooktrigger"
)

func TestNotificationSignatureFixtures(t *testing.T) {
	var fixture struct {
		VerifiedAt              time.Time
		RootPEM, CertificatePEM string
		AlternateRootPEM        string
		AlternateCertificates   map[string]string
		Messages                map[string]map[string]string
		Cases                   []struct {
			Name, Message, Outcome, Region, CertificateBody string
			Status, CertificateStatus, ConfirmationStatus   int
			Fields, Headers                                 map[string]string
			Requests                                        []string
			Inactive, Untrusted, Expired                    bool
		}
	}
	data, err := os.ReadFile("testdata/notification_signatures.json")
	require.NoError(t, err)
	require.NoError(t, json.Unmarshal(data, &fixture))
	require.NotEmpty(t, fixture.Cases)
	for _, scenario := range fixture.Cases {
		t.Run(scenario.Name, func(t *testing.T) {
			message := map[string]string{}
			for key, value := range fixture.Messages[scenario.Message] {
				message[key] = value
			}
			for key, value := range scenario.Fields {
				message[key] = value
			}
			header := http.Header{}
			for key, field := range map[string]string{"X-Amz-Sns-Message-Id": "MessageId", "X-Amz-Sns-Topic-Arn": "TopicArn", "X-Amz-Sns-Message-Type": "Type"} {
				header.Set(key, message[field])
			}
			for key, value := range scenario.Headers {
				header.Set(key, value)
			}
			body, err := json.Marshal(message)
			require.NoError(t, err)
			request := webhooktrigger.Request{Header: header, Body: body}
			roots := x509.NewCertPool()
			if !scenario.Untrusted {
				require.True(t, roots.AppendCertsFromPEM([]byte(fixture.RootPEM)))
				require.True(t, roots.AppendCertsFromPEM([]byte(fixture.AlternateRootPEM)))
			}
			now := fixture.VerifiedAt
			if scenario.Expired {
				now = now.Add(48 * time.Hour)
			}
			calls := []string{}
			send := notificationRoundTripFunc(func(request *http.Request) (*http.Response, error) {
				require.Equal(t, "GET", request.Method)
				var status int
				response := ""
				headers := http.Header{}
				if request.URL.String() == message["SigningCertURL"] {
					calls = append(calls, "certificate")
					status = scenario.CertificateStatus
					response = fixture.CertificatePEM
					if alternate, ok := fixture.AlternateCertificates[scenario.CertificateBody]; ok {
						response = alternate
					}
					if scenario.CertificateBody == "invalid" {
						response = "invalid"
					}
					if scenario.CertificateBody == "oversized" {
						response = strings.Repeat("x", 65537)
					}
					if status == 302 {
						headers.Set("Location", "https://example.invalid/redirect")
					}
				} else {
					require.Equal(t, message["SubscribeURL"], request.URL.String())
					calls = append(calls, "confirmation")
					status = scenario.ConfirmationStatus
				}
				if status == 0 {
					status = 200
				}
				return &http.Response{StatusCode: status, Header: headers, Body: ioNopCloser(response)}, nil
			})
			region := scenario.Region
			if region == "" {
				region = "eu-west-1"
			}
			client := &Client{region: region, certificateRoots: roots, now: func() time.Time { return now }, httpClient: &http.Client{Transport: send}}
			endpoint := snsNotificationEndpoint{client: client, activeTopics: map[string]int{}}
			if !scenario.Inactive {
				endpoint.activeTopics[message["TopicArn"]] = 1
			}
			err = endpoint.verifyRequest(context.Background(), request, Credentials{})
			status := 200
			if errors.Is(err, webhooktrigger.ErrVerificationUnavailable) {
				status = 503
			} else if err != nil {
				status = 400
			}
			require.Equal(t, scenario.Status, status)
			require.Equal(t, scenario.Requests, calls)
			if status == 200 {
				event, accepted, err := decodeSNSNotification(request)
				require.NoError(t, err)
				require.Equal(t, scenario.Outcome == "notification", accepted)
				if accepted {
					require.Equal(t, message["MessageId"], event.ID)
					require.Equal(t, message["TopicArn"], event.Payload.TopicARN)
					require.Equal(t, message["Message"], event.Payload.Message)
					require.Equal(t, message["Subject"], event.Payload.Subject)
					require.Equal(t, "2026-01-02T02:04:05.123456789Z", event.Payload.PublishedAt.Format(time.RFC3339Nano))
				}
			}
		})
	}
}
