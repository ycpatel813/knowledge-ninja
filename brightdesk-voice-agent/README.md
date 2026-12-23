# BrightDesk: AI appointment voice agent (Knowledge Ninja)

A **fictional, local demonstration** of a voice agent that calls a workflow and writes to SQLite. No real appointments, personal information, calendar, SMS, or charges are created by the test suite.

## Architecture

```text
Verified caller -> Twilio PSTN/SIP -> LiveKit room -> Python Agent + Gemini Live
                                                  |
                                       function tool (HTTP)
                                                  v
                                       local n8n Webhook
                                            |
                                  HTTP Request (retry x3)
                                            v
                                  Python booking service
                                            |
                                          SQLite
```

The local workflow and database run on the same machine as the agent. Only LiveKit connects to the phone network. Do not expose the demo webhook or database to the public internet. Use authentication, rate limits, authorization, TLS, secure secret storage, retention and logging policies, and production-grade calendar/booking integration before deploying a real service.

## Prerequisites

- Python 3.12, Node.js version supported by n8n 2.50.18, npm.
- Twilio account with usable voice-capable number, verified calling number and SIP trunk eligibility for the relevant region. Trial availability differs by country and feature. Do not assume a trial can provision the necessary number.
- LiveKit Cloud project and API credentials, optionally Google Gemini API credentials. The free Build plan has included quotas; verify pricing and availability before using. Do not commit or display actual credentials.
- Use a **new directory**, synthetic caller alias and only a number you own/are authorized to call.
- Local port 5678 and 8766 must be available.

Install in the repository directory:

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
npm install --prefix n8n-runtime n8n@2.50.18 --no-audit --no-fund
python -m unittest discover -s tests -v
```

## Step 1: booking service

```bash
python src/booking_service.py --db demo/bookings.sqlite --fault none
```

The service is loopback-only. It returns available appointment slots for the next seven dates (Asia/Kolkata), accepts confirmed bookings, and enforces uniqueness for slots and idempotency keys. Database transactions prevent two callers from booking the same slot. No real name is needed: use a fictional alias.

For a controlled transient failure, stop the service and re-run with `--fault once` (first booking attempt per key returns HTTP 503, before any write). Use `--fault always` to illustrate exhaustion. Never turn on fault injection in production.

## Step 2: n8n

In a separate terminal, set local environment variables, then start n8n:

```bash
export N8N_LISTEN_ADDRESS=127.0.0.1
export N8N_PORT=5678
export N8N_DIAGNOSTICS_ENABLED=false
export N8N_USER_FOLDER="$PWD/.n8n-data"
n8n-runtime/node_modules/.bin/n8n start
```

On Windows PowerShell set `$env:N8N_LISTEN_ADDRESS='127.0.0.1'`, similarly for other environment variables, and use `n8n-runtime\node_modules\.bin\n8n.cmd start`.

Open http://localhost:5678, complete the local owner setup, then import `workflows/brightdesk-booking.json` and publish it. If using the CLI, with the same user folder:

```bash
n8n-runtime/node_modules/.bin/n8n import:workflow --input=workflows/brightdesk-booking.json
n8n-runtime/node_modules/.bin/n8n publish:workflow --id=BrightDeskBooking
```

The workflow calls the local Python service using the JSON webhook body. Retry On Fail is enabled (three total tries, 500 ms intervals). Success and logical business denials use the normal response output; an exhausted network/service failure reaches a separate 503 response node. HTTP 200 with `ok:false` is a business decision and must not be retried blindly. For production, configure webhook Header Auth plus authenticated backend calls (n8n credentials), HTTPS and appropriate network isolation; do not use the demo's unauthenticated loopback configuration outside the local lab.

## Step 3: test n8n integration

Stop your manual booking backend first: the test script starts each backend on port 8766 using a *new temporary database*. Keep n8n running and published.

```bash
python demo/e2e.py
```

The script exercises a **real HTTP webhook**, not an AI model or phone call. It checks successful booking, explicit confirmation, exact idempotent replay, slot collision, transient failure recovery, and persistent outage with no reservation. Inspect the n8n executions and backend log for retries. If the workflow or setup fails, don't claim success.

## Step 4: LiveKit voice agent

Create a LiveKit Cloud project. Copy `.env.example` to `.env.local` and place the actual LiveKit project URL, API key, secret in that local file. Keep the credentials hidden and never commit them. Default inference model is `google/gemini-3.8-live`. Optional direct Google mode uses your own API key. The exact model must be offered by your account.

Start the normal booking service, keep n8n published, then:

```bash
python src/voice_agent.py dev
```

Use LiveKit's Agent Console (or a compatible web client) to test your microphone and agent dispatch. Named agent: **brightdesk-demo**. The agent calls `get_available_slots`, repeats back the booking date/time and alias, requests explicit consent, then calls `book_appointment`. A booking is confirmed only when the webhook returns a booking ID. Verify the actual SQLite row.

## Step 5: Twilio phone call

Follow the provider's official setup steps: a Twilio voice number, SIP termination/origination configuration for your intended direction, inbound trunk and dispatch rule in LiveKit. Exact credentials/number depend on your account. Configure **inbound** call route toward the LiveKit inbound SIP endpoint, then in LiveKit create an inbound trunk with the exact Twilio number and a dispatch rule for the named agent `brightdesk-demo`. Restrict permitted numbers to your verified test caller where supported and enable appropriate trunk security. Do not accept calls from arbitrary callers during the lab.

- Twilio setup: https://docs.livekit.io/telephony/start/providers/twilio/
- Inbound trunk: https://docs.livekit.io/telephony/accepting-calls/inbound-trunk/
- Workflow: https://docs.livekit.io/telephony/accepting-calls/workflow-setup/
- Verify call: https://docs.livekit.io/telephony/testing/
- Trial limits: https://www.twilio.com/docs/usage/trials
- India SIP pricing/availability: https://www.twilio.com/en-us/sip-trunking/pricing/in

From your verified/authorized test phone, call the assigned number after provider permissions and costs are verified. On the call say: "I want a demo appointment tomorrow. Which slots are available?" Pick an available time, provide a fictional alias, confirm yes. Then check n8n execution, booking ID, and SQLite row. Do not record a real caller without permission. End call and stop worker; release any *newly created paid* resource after review and authorization if no longer needed.

**Status:** This is a setup guide and implementation, not proof of a successful phone call. Each lab demonstration must be separately verified. The free trial is available in India, but geographic, caller and number availability rules can prevent the complete SIP setup from being tested without an eligible account or paid resources.

## Sources

- https://docs.livekit.io/agents/start/voice-ai/
- https://docs.livekit.io/agents/models/realtime/gemini/
- https://docs.n8n.io/hosting/cli-commands/
- https://docs.n8n.io/flow-logic/error-handling/
- https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/

## Verified standalone voice test (optional)

A real cloud-inference voice session was exercised with three synthetic caller recordings on 22 December 2026. The worker registered, but the WebRTC client could not connect in the restricted test environment, so the session used LiveKit's standalone audio input/output instead. The model listened to audio and executed the actual n8n workflow, including a deliberate first-attempt HTTP 503. SQLite contained exactly one booking after the retry. The full Twilio-to-LiveKit SIP call was not tested.

To repeat with your own synthetic/authorized recordings, create three WAV inputs using the following sample phrases (adjust the date/time if needed):

1. “Hi, English please. What appointment times are available tomorrow?”
2. “I would like ten A.M. tomorrow. My demo name is Alex.”
3. “Yes, confirm the ten A.M. appointment for Alex.”

Convert each to 48 kHz mono signed 16-bit PCM, e.g. `ffmpeg -i caller0.wav -ar 48000 -ac 1 -c:a pcm_s16le demo/caller0_48.wav` and similarly for `caller1_48.wav` and `caller2_48.wav`. Keep the .env.local credentials private. With the published n8n workflow and a fresh booking service database using `--fault once`, run `python demo/standalone_voice_test.py`. Inspect the actual transcripts, tool outcomes, generated reply WAVs and database. The AI's wording and timing can differ on subsequent runs. Test-only fault injection is not production behavior.
