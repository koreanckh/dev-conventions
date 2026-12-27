# Flutter (no stack config snapshot yet)

Companion to [coding-conventions](../SKILL.md) — open it when this stack is in the `stack` value, before writing code for it or deciding its config. The common rules are in the main file.

- With default settings, a widget test that uses drift never ends — the timer used when a drift stream closes does not run on the widget test's fake clock, so `flutter test` hangs. Put this as the default in the shared helper that opens the test DB (sonmat-lab, Flutter 3.47.9, 2026-11-03):
  - Open it with `DatabaseConnection(NativeDatabase.memory(), closeStreamsSynchronously: true)`, and at the end take the widget down and then `tester.runAsync(db.close)`.
  - While a stream is alive, do only one DB write per `runAsync` (use `batch` for several rows). With two, the query on the screen side, woken by the first write, holds the lock while waiting for the fake clock, and it deadlocks.
