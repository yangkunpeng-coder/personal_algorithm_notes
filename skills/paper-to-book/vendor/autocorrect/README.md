# AutoCorrect 手动放置说明（仅 Windows x64 / Linux x64）

这个 Skill 的增量 ZIP **不包含 AutoCorrect 二进制文件**，也不会自动下载、升级或安装。你已下载的官方程序按下面路径放置：

```text
paper-to-book/
  vendor/autocorrect/
    windows-x64/autocorrect.exe
    linux-x64/autocorrect
    LICENSE
    README.md
```

- Windows x64 官方包：<https://github.com/huacnlee/autocorrect/releases/download/v2.16.3/autocorrect-windows-amd64.zip>
- Linux x64（glibc）官方包：<https://github.com/huacnlee/autocorrect/releases/download/v2.16.3/autocorrect-linux-amd64.tar.gz>
- 官方发布页：<https://github.com/huacnlee/autocorrect/releases/tag/v2.16.3>
- 许可证：MIT，保留本目录 LICENSE；转载二进制时请遵守原项目的许可证要求。

这里只需放置**解压后的可执行文件**，而不是整个压缩包；不同操作系统互不依赖。Linux 文件需要有执行权限，可在 Linux 运行 `chmod +x paper-to-book/vendor/autocorrect/linux-x64/autocorrect`。glibc 发行版与 musl/Alpine 不保证兼容。

检查命令（从 Skill 根目录执行）：

```bash
python scripts/lint_chinese_prose.py --target /path/to/book --report /path/to/workspace/autocorrect-report.json
python scripts/lint_chinese_prose.py --target /path/to/book/chapters/chapter01.tex --fail-on-issues
```

脚本仅支持 Windows x64 与 Linux x64，从固定的 vendor 目录读取程序，不使用系统 PATH，不自动执行 `--fix`，不修改任何 `.tex`。它将 `.tex` **直接交给 AutoCorrect 的原生 LaTeX 解析能力**，并保留工具返回的原始诊断；对部分尚未识别的 TeX 宏，请人工复核。形式检查不判断分号语义、中文可读性和数学正确性。

可选：从 `assets/templates/autocorrectrc.example` 复制 `.autocorrectrc` 到书稿根目录；该配置不是强制项，也不会由检查脚本自动写入。若本身存在 `.autocorrectrc`，请保留现有设置并按需要人工合并。


## v2.16.3 真实程序回归测试（增量）

本 Skill 的 `scripts/lint_chinese_prose.py` 已按 AutoCorrect **2.16.3** 的 `count`、`messages[].lines[]`、`messages[].error` JSON 结构做严格校验。检查返回码为 0 仍可能有诊断，须查看 JSON `status`；版本不同会标记为检查错误，先测试兼容性再升级脚本。

在已经放好程序的 **Windows x64 / Linux x64** 主机中，从 Skill 根目录执行：

```bash
python -m unittest discover -s tests -p 'test_autocorrect_integration.py' -v
```

这组测试包括可选真实程序验证：如果已放好当前平台的程序，就自动运行包含中文混排、数学模式、`\ref{}` 的 LaTeX 样例；如果没有，真实程序测试会明确 `skip`，模拟测试仍执行。如果需要测试另外一个路径的程序，可显式指定测试专用环境变量 `AUTOCORRECT_TEST_BINARY`；**正式 Skill 调用不使用此变量**，始终只读取上文固定 vendor 位置。Linux 程序在 Linux 上验证，Windows 程序必须在 Windows 环境独立运行。不会把二进制加入增量 ZIP。
