# Writing Your Own Example

An example is just a folder with two files:

```
examples/
  my-example/
    config.yaml    ← mission configuration
    README.md      ← what it does, how to run it
```

Optionally add a `prompt.txt` as the default prompt when none is given in the UI.

## Step-by-step

### 1. Choose your use case

Pick a problem that benefits from multiple perspectives:
- Two angles of analysis (breadth vs. depth)
- Draft + critique loop (writer + editor)
- Code + security review

### 2. Design your agents

Start with 2 producers and 2 validators. More agents = more cost and latency.

For each producer, answer:
- What persona should they have?
- What output format should they produce?

For each validator, answer:
- What criteria matter most to them?
- **Their output must always be JSON**: `{"approved": bool, "critique": "..."}`

### 3. Write the config

Copy `examples/research-synthesis/config.yaml` as a starting point (it uses
`noop` executor — simplest to get running). Replace the names, models, and
system prompts.

### 4. Test it

```bash
agent-council serve --config examples/my-example/config.yaml
```

Start with a simple prompt. Watch the agent cards in the dashboard. If validators
never approve, look at their critique and adjust their system prompts.

### 5. Share it

Open a PR adding your `examples/my-example/` folder. No core code changes needed.
