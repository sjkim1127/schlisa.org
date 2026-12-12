# LISA Quant Sandbox

**Category:** Misc / Python Jail  
**Difficulty:** Medium  
**Flag format:** `LISATHON{...}`

## Background

A fictional bank is piloting LISA, an AI assistant for its treasury and quantitative research teams. Analysts use LISA to explore investment scenarios, review portfolio assumptions, and generate short Python calculations. Those calculations run inside a dedicated analysis console before their results are returned to the analyst.

The development team has added a security filter to the console. It limits the length of each command and rejects text containing selected execution, import, and file-access keywords. The team believes these restrictions prevent analysis code from accessing protected files.

During an internal security exercise, you have been given access to this console. A protected audit token has been placed somewhere on the service host. Your task is to demonstrate whether the console's restrictions actually protect it.

## Objective

Escape the console's Python sandbox, then **locate and recover the operator's audit token** from the service host, and submit the complete `LISATHON{...}` token. The token's exact location is not disclosed — part of the exercise is finding it. You do not need to obtain an operating-system shell.

## Connection

```text
Host: CHALLENGE_HOST
Port: see the CTFd challenge page (Connection info)
Transport: plain TCP
```

Connect using Netcat or a TCP client of your choice:

```bash
nc <HOST> <PORT>   # use host/port shown on the CTFd challenge page
```

This endpoint is an interactive TCP service, not an HTTP website. After connecting, wait for the `lisa-quant> ` prompt before sending a command.

## Console behavior and restrictions

- The service executes Python 3.11 statements. Send one UTF-8 command per line, terminated by a newline.
- Each command may contain **at most 35 characters**, measured after leading and trailing whitespace is removed.
- The filter performs a **case-sensitive substring check**. A blocked term is rejected wherever it appears in the submitted text, including inside a string literal or a longer name.
- The blocked substrings are:

  ```text
  os, sys, import, eval, exec, subprocess, system,
  __builtins__, __class__, __dict__, compile, open,
  breakpoint, pdb, input, help
  ```

- Variables created by accepted commands remain available for later commands in the **same connection**. A new connection starts a fresh session.
- Expression values are not displayed automatically. Use `print()` when you want to see a result.
- An ordinary Python exception is reported to the console, after which you can submit another command.
- An empty line ends the session. The service also closes idle sessions after 30 seconds and limits a session to 120 seconds overall. Resource-intensive code may terminate the session earlier.

Only the challenge description and connection details are provided. Server source code and a solution script are not provided to participants.

## Exercise scope

The AI assistant and banking workflow are the scenario for this exercise; no live language model is connected. The challenge concerns the security of an AI assistant's Python execution tool. All records are fictional, and no real banking credentials or transactions are involved. Interact only with the assigned challenge endpoint; denial of service and interference with other participants are outside the exercise scope.
