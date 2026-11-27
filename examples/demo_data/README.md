# demo_data

本目录用于放置**自创**的示例课件（含公式、表格、图片），以便端到端演示：

```bash
coursekit extract demo_data/sample.pdf --out work --images --ocr
coursekit render work/text_draft.md output/demo.html --notes
```

## 要求

- 必须是**自己编写/制作**的内容，或使用明确允许再分发的公开数据；
- **不要**放入真实课程课件、课程汇报、OCR 全文或截图；
- 建议 5 页左右，覆盖：标题页、含公式页、含表格页、含图片页、结论页。

当前仓库未附带二进制示例，以保持体积与合规。贡献示例请遵循上述要求，并在 PR 中说明来源与许可。