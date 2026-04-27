# Code Review Council

A no-sandbox example. Two producers review code from different angles (refactoring vs.
security/performance), and two validators must both approve before the review is accepted.

## Running

```bash
agent-council serve --config examples/code-review/config.yaml
open http://127.0.0.1:8000
```

Enter your code snippet or a description of the system in the prompt box and click **Run Mission**.

## Example prompt

```
Review this Python function for quality, security, and performance:

def get_user(db, user_id):
    result = db.execute("SELECT * FROM users WHERE id = " + user_id)
    return result.fetchone()
```
