# LaTeX 书籍 ZIP 目录规范

## 目录结构

```text
[book_name]_v[version]/
├── main.tex             # XeLaTeX 入口
├── style.tex            # 排版模板
├── math_macros.tex      # 数学宏模板
├── cover.tex            # 封面模板
├── references.bib       # 若有：参考文献
├── chapters/
│   ├── chapter01.tex
│   ├── chapter02.tex
│   └── ...
├── figures/             # 若有：图片
└── codes/               # 若有：核心代码
```

## 规则

1. 打包：ZIP 文件名与唯一顶层目录同名。
2. 命名：使用小写英文、数字和下划线；章节从 `chapter01.tex` 连续编号。
3. 版本：从 `v1.0` 开始，每次递增 `0.1`（`v1.9 → v2.0`）。
4. 模板：从 Skill 的 `assets/templates/` 复制 `style.tex` 、`cover.tex`和 `math_macros.tex`，保留原有功能。
5. 资源：保留全部编译依赖及有效引用路径；已有资源无需强制重命名。
6. 编码：新建文本文件使用 UTF-8。
7. 清理：排除日志、临时文件、缓存及无关副本。
8. 安全：禁止绝对路径、`..` 路径穿越、指向包外的符号链接和设备文件。
9. 验收：解压后可使用 XeLaTeX 及必要辅助工具编译，PDF 内容与排版正常。
