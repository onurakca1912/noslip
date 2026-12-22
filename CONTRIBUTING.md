# Contributing

The most useful contribution is a report: you installed the kit, something slipped through, or a step did not work
on your system or with your AI tool. There are two issue forms, one for bugs and one for "it slipped twice".

Before a pull request:

1. One change per pull request, and say which real event made it necessary. A mechanism nobody missed stays out.
2. Python standard library and git only; Python 3.11.4 is the oldest supported version.
3. A guard comes with a `--self-test` that shows it red on a broken sample and quiet on a good one. Never make a
   guard weaker so that its self-test passes.
4. Text in procedures is instruction, not advertising. A number says where it was measured.
5. Run this from the repository root (`python3` on Linux and macOS):

       python kit/guards/order_check.py --self-test     # the same for every file in kit/guards
       python kit/install.py --self-test
       python adapters/claude-code/start_chat.py --self-test
       python tools/check_private.py --history

Code written with an AI tool is welcome; name the model in a `Co-Authored-By` line and say what you checked yourself.
