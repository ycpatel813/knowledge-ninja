import json
import unittest
import httpx
from openai import OpenAI
from agent import run, validate, URL, new_page, sync_playwright


class TestDemo(unittest.TestCase):
    def test_policy(self):
        for name, args in [("upload", {}), ("open_page", {"url": URL+"other"}),
                           ("open_page", {"url": URL, "extra": True}), ("read_title", {})]:
            with self.assertRaises(ValueError):
                validate(name, args, 0)

    def test_sdk(self):
        # Real browser and SDK. Replace only the OpenAI endpoint.
        def reply(request):
            body = json.loads(request.content)
            self.assertEqual(body["model"], "gpt-6.1-terra")
            n = len(body["input"])
            if n == 5:
                self.assertEqual(json.loads(body["input"][-1]["output"])["title"], "Example Domain")
                item = dict(type="message", role="assistant", id="msg_demo", status="completed",
                            content=[dict(type="output_text", text="Example Domain", annotations=[])])
            else:
                self.assertIn(n, (1, 3))
                item = dict(type="function_call", name="open_page" if n == 1 else "read_title",
                            call_id=f"call_{n}", arguments=json.dumps({"url": URL} if n == 1 else {}))
            return httpx.Response(200, json=dict(id="resp_demo", object="response", output=[item]))

        with OpenAI(api_key="mock", http_client=httpx.Client(transport=httpx.MockTransport(reply))) as client:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                self.assertEqual(run(new_page(browser), client.responses.create), "Example Domain")
                browser.close()
