# BUG-001 修复前本地证据

仅内存适配器；未启动 HTTP 服务，无生产访问。现有测试通过并不证明契约已满足。

## 命令

```text
['python3', '-m', 'unittest', '-v']
exit=0
test_save (test_notes.NotesTests.test_save) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK
```

## 命令

```text
['python3', '-c', 'from notes import save_note; storage=[]; status,note=save_note({"title":"  Alpha Beta  "}, storage); print({"status":status,"response":note,"storage":storage}, flush=True); assert note["title"] == "Alpha Beta", "contract r1 violated: internal whitespace was lost"']
exit=1
{'status': 200, 'response': {'id': 1, 'title': 'AlphaBeta'}, 'storage': [{'id': 1, 'title': 'AlphaBeta'}]}
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    from notes import save_note; storage=[]; status,note=save_note({"title":"  Alpha Beta  "}, storage); print({"status":status,"response":note,"storage":storage}, flush=True); assert note["title"] == "Alpha Beta", "contract r1 violated: internal whitespace was lost"
                                                                                                                                                                                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: contract r1 violated: internal whitespace was lost
```

