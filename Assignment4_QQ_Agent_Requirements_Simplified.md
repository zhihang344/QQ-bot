# Assignment 4: Build a QQ/WeChat Free-Chat LLM Agent

## 1. Goal

In this assignment, you must build or configure an LLM-based Agent that can communicate with users directly through **QQ or WeChat**.

“Free-chat” means that a user can send natural-language messages to the Agent in QQ/WeChat and receive useful replies in the same chat interface.

This assignment evaluates whether you can:

1. Build a runnable Agent system;
2. Connect it to QQ or WeChat;
3. Complete real multi-turn interactions in the chat app;
4. Provide clear evidence that the system was actually deployed and tested by you.

---

## 2. Allowed Implementations

You may choose one of the following approaches:

1. Use an existing open-source Agent framework, such as **DeepScientist** or **OpenClaw**;
2. Modify an existing framework;
3. Build your own Agent from scratch.

Regardless of the approach, the final system must work through **QQ or WeChat**, not only through a local webpage, terminal, or IDE.

Useful references:

- DeepScientist: <https://github.com/ResearAI/DeepScientist>
- OpenClaw QQ Bot Plugin: <https://github.com/tencent-connect/openclaw-qqbot/blob/main/README.zh.md>
- QQ Bot Platform: <https://bot.q.qq.com/>

---

## 3. Required Tasks

You must complete **at least 2** real QQ/WeChat interaction tasks from the list below.


Available tasks:

1. Search for information;
2. Check the weather;
3. Write and return executable code;
4. Send a PDF and ask the Agent to summarize it;
5. Download a specific repository;
6. Debate with the user;
7. Plan the best transportation route from SUSTech to the Forbidden City.

A task is counted as completed only if:

1. It is performed through QQ or WeChat;
2. The Agent receives the user message correctly;
3. The Agent returns a useful result;
4. The interaction is shown with screenshot evidence;
5. You briefly explain why the test is considered passed.

---

## 4. Minimum Completion Requirements

Your submission must prove that you have completed the full process:

1. The Agent can run on your own computer;
2. The Agent is connected to QQ or WeChat;
3. The Agent can receive user messages;
4. The Agent can return replies;
5. At least 2 multi-turn QQ/WeChat tests are completed;
6. Deployment and testing steps are clearly documented.

---

## 5. Submission Materials

Submit one compressed folder containing the following materials.

### 5.1 Report

The report should include:

1. Which solution you used: DeepScientist / OpenClaw / self-developed / other;
2. Running environment: OS, Python/Node version if relevant, key dependencies;
3. QQ or WeChat connection method;
4. Basic capabilities of your Agent;
5. Installation, configuration, startup, and testing steps;
6. Results of the 5 completed tasks;
7. Explanation of your own configuration or development work.

### 5.2 Evidence Folder

The evidence folder must include:

1. Screenshot showing the Agent running on your computer, together with Task Manager / Activity Monitor / terminal logs;
2. Screenshot showing QQ or WeChat connection or binding status;
3. At least 5 QQ/WeChat dialogue screenshots, one for each completed task;
4. Startup commands, running logs, or key configuration screenshots;
5. Short explanations of why each task passed.

### 5.3 Code or Configuration Files

If you modified code, submit the modified source files.

If you only configured an existing framework, submit the key configuration files, commands, and screenshots showing what you actually did.

Do not submit only a repository link.

---

## 6. Evidence Rules

Evidence is required. A claimed feature without valid evidence will not be counted.

Good evidence should show the following chain:

**Installation → Configuration → Binding → QQ/WeChat Interaction → Task Result**

Screenshots should preserve enough context, such as time, interface, bot name, account name, command output, or chat history.

Do not submit screenshots that are forged, misleadingly cropped, or spliced.

---

## 7. Optional Quick Notes for DeepScientist

A possible startup path is:

```bash
npm install -g @researai/deepscientist
codex login
ds --here
```

If `codex` is missing:

```bash
npm install -g @openai/codex
codex login
```

Default local address:

```text
http://127.0.0.1:20999
```

For QQ connection, configure:

```text
Settings > Connectors > QQ
```

Recommended fields:

| Field | Setting |
| --- | --- |
| Enabled | On |
| Transport | gateway_direct |
| App ID | AppID from QQ Bot Platform |
| App secret | AppSecret from QQ Bot Platform |
| Detected OpenID | Leave blank before the first private chat |

For WeChat, follow the QR-code binding process in the DeepScientist interface or documentation.

---

## 8. Deduction and Zero-Score Cases

The assignment may receive a very low score or 0 if any of the following occurs:

1. No real QQ/WeChat interaction is shown;
2. Only local webpages, terminals, IDEs, or logs are shown;
3. Only installation is shown, but no successful connection or task test is provided;
4. Only help pages or static screenshots are shown;
5. Screenshots, logs, or test results are forged or tampered with;
6. Another person’s configured system, code, report, or screenshots are submitted as your own;
7. Official documentation is copied without showing your actual deployment and testing process.

To pass this assignment, you must complete and prove at least **2 real QQ/WeChat tasks**.

## 9. Submission and Deadline

The deadline of the submission is: 2026.05.30.
Any late submissions will be penalized.