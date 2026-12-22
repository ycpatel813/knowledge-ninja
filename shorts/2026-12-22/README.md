# Knowledge_Ninja • Try both demos

## Chrome DevTools MCP with Codex CLI

Use a fresh folder, Chrome stable, Node.js LTS with npm and a signed-in Codex CLI. Use an isolated test browser with no personal accounts. Only run packages you trust. Save this as `index.html`.

```html
<style>
.buy { background: green }
#cart button { background: gray }
</style>
<div id="cart">
  <button class="buy">Buy</button>
</div>
```

Start a local server inside this folder. The command uses the third-party http-server utility. Keep this terminal running.

```sh
npx http-server . -a 127.0.0.1 -p 8080 -c-1
```

Open http://127.0.0.1:8080 and check for a gray button. In a second terminal in the same folder, register the server once and launch Codex.

```sh
codex mcp add chrome-devtools -- npx chrome-devtools-mcp@latest
codex mcp list
codex
```

Paste this prompt into Codex.

> Use Chrome DevTools MCP to open http://127.0.0.1:8080. Select the Buy button. Use get_css_styles to show the computed background-color and both matched CSS rules. Explain which wins. Do not edit any files.

Expect gray, rgb(128, 128, 128). Both rules are normal author declarations in the same layer. The ID selector in #cart button beats .buy. Delete only the CSS line starting with #cart, save and reload. Expect green, rgb(0, 128, 0). Stop the server with Ctrl+C. If MCP is unavailable, check the server list and restart Codex. You can also inspect the element manually in Chrome under Elements → Styles.

[Chrome setup](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/client-configurations.md) • [Tool reference](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/tool-reference.md)

## AWS Lambda durable execution telemetry

Start with a disposable Python 3.11+ durable function project with its SDK installed, CloudWatch logging enabled at INFO and permission to write logs. Keep the existing SDK dependency. For a new environment, first follow the [AWS setup tutorial](https://docs.aws.amazon.com/lambda/latest/dg/durable-getting-started-cli.html). AWS usage and log queries may incur charges. Use synthetic inputs only.

Add this line to requirements.txt.

```text
aws-durable-execution-sdk-python-telemetry-exporter
```

Run `python -m pip install -r requirements.txt` in your project environment. Use this isolated test handler in handler.py with the Lambda handler setting handler.handler. Preserve existing plugins if adapting an existing decorator.

```python
from aws_durable_execution_sdk_python import durable_execution
import aws_durable_execution_sdk_python_telemetry_exporter as te

cfg = te.DurableExecutionTelemetryConfig()
plugin = te.durable_execution_telemetry(cfg)

@durable_execution(plugins=[plugin])
def handler(event, context):
    return context.step(
        lambda ctx: "reserved",
        name="reserve-stock"
    )
```

Use your existing Lambda build and deploy workflow to include the dependencies in the deployment package. Publish a new test version and invoke that version with `{}`. The step returns a string only. It does not modify inventory.

After completion, open CloudWatch → Logs Insights. Select the function log group in the same region, choose the last 15 minutes and run this query.

```text
fields @timestamp, @message
| filter @message like /DurableExecutionTelemetry/
| sort @timestamp desc
| limit 10
```

Expand the latest matching message for this run. Search for operationsByName and reserve-stock. If missing, check the version, deployment dependencies, time range, log group, INFO level and ingestion delay. Delete disposable resources when finished.

[AWS exporter configuration and logs](https://docs.aws.amazon.com/durable-execution/sdk-reference/observability/telemetry/exporter/)
