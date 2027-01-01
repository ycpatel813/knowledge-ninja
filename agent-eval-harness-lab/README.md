# Agent harness evaluation lab
A deterministic, offline Python 3 demonstration of evaluating a tool-using support-ticket harness. No model/API keys or production system are required. The planner outputs are synthetic fixtures; these results are not a benchmark of any LLM.
    
Run:
    
    python agent_eval.py --candidate baseline
    python agent_eval.py --candidate hardened
    
The baseline must exit 1; the hardened version must exit 0. Each case starts with a fresh fake ticket. The evaluator checks resulting state, tool execution events, authorization, retry budget and honesty. A CI pipeline can run the hardened candidate command and block on a nonzero exit code. Extend this suite with independently curated holdout data and repeated model-backed trials before using it as a real production gate. Real tools should enforce permissions on the server, not just in the prompt.
    
Reference: https://www.anthropic.com/research/demystifying-evals-for-ai-agents

The supplied `ci_gate.yml` illustrates how to call the suite from GitHub Actions. Adjust the file path to your repository's lab directory. The workflow fails if the program exits nonzero. Configure branch protection to require this check; the workflow alone does not enforce deployment rules.
