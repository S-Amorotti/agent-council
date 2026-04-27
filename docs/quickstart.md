# Quickstart

## Option A — Docker Compose (easiest)

```bash
git clone https://github.com/yourusername/agent-council.git
cd agent-council
cp .env.example .env          # add your GROQ_API_KEY
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000), type a prompt, and click **Run Mission**.

---

## Option B — pip install

```bash
pip install agent-council
cp .env.example .env          # add your GROQ_API_KEY
agent-council serve --config examples/quant-research/config.yaml
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

---

## Picking an example

```bash
agent-council examples
```

Output:
```
quant-research          Autonomous AI quantitative research — producers write strategies...
code-review             Two-perspective code review council
research-synthesis      Breadth/depth research synthesis, no code execution
```

Run any of them:
```bash
agent-council serve --config examples/code-review/config.yaml
```

---

## Providing a prompt

**Via the dashboard** — type in the prompt box before clicking Run.

**Via prompt.txt** — place a `prompt.txt` in the directory where you run the server:
```bash
echo "Explain the Black-Scholes model." > prompt.txt
agent-council serve --config examples/research-synthesis/config.yaml
```

**Via the API** directly:
```bash
curl -X POST "http://127.0.0.1:8000/start?prompt=Write+a+bubble+sort+in+Python"
```

---

## Outputs

| File | Contents |
|------|----------|
| `mission_log.txt` | Full agent debate: every producer and validator turn |
| `final_result.txt` | Final approved output (or best draft if consensus failed) |
