# Context Engineering: Campus Fest

Original synthetic demo. No real college, attendee or event data.

## WHAT IS THE TEST?
The same local model answers the same robotics-show question three times.
1. No schedule. A responsible answer is “Not confirmed.”
2. Draft plus confirmed revision. They disagree on time and hall, but the
   confirmed revision clearly supersedes the draft.
3. Confirmed revision only. The code filters for confirmed status, then
   picks the highest revision. Expected result: 4:00 PM, Hall B.
Bonus: ask about a photography contest that isn't in the confirmed source.
A good result here is “Not confirmed,” not an invented time.

## REPRODUCE
1. Download qwen2.5-0.5b-instruct-q4_k_m.gguf from the official Qwen repo:
   https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF
   Put it in the same folder as context_fest_demo.py.
2. Create a virtual environment with Python 3.12.
   Windows: py -3.12 -m venv .venv
   Linux:   python3.12 -m venv .venv
3. Activate it and install:
   python -m pip install llama-cpp-python==0.3.38
   If no wheel is available for your platform, follow the build guide:
   https://github.com/abetlen/llama-cpp-python#installation
4. Run:
   python context_fest_demo.py --model qwen2.5-0.5b-instruct-q4_k_m.gguf --json-out results.json
5. Change just the confirmed time in FINAL and run again. To run only the
   curated variant, add --case confirmed_only.

No API key is needed for the model. Installing dependencies and downloading
the model do need internet. The Python script does not call an online API.
The video shows real local model responses in a re-created terminal layout.
Reported input tokens include the message template and question. Their
counts are specific to this model and setup. This is a demonstrator, not
an accuracy, latency, or model benchmark. Outputs can vary by build.
Further reading:
https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

## QUICK VERSION (NO INSTALL)
Open a fresh chat for each run. Paste the same instruction and question
from the script, and give it no schedule, both schedules, or just the
confirmed revision. Compare its answer with the printed schedule. A
different model can behave differently; do not compare its token counts
to the numbers shown in this local Python demo.

## OBSERVED RESULTS (Qwen2.5 0.5B, CPU)
No schedule        | 70 input tokens  | Not confirmed
Both schedules     | 156 input tokens | Robotics Show: 4:00 PM, Hall B.
Confirmed only     | 114 input tokens | Robotics Show: 4:00 PM, Hall B.
Missing event      | 114 input tokens | Photography contest: 4:00 PM, Hall B.

Same correct answer with 42 fewer input tokens when the old draft was
left out. The last line is WRONG: the model borrowed the robotics slot
for an event that isn't on the schedule. Context gives the model better
evidence; it does not enforce correctness. For an actual event app, check
that the event exists in structured schedule data before calling the model.
