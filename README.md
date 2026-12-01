# Open Research Harness

GPT 驱动的开放问题研究工作流：筛选有研究价值的问题、核查开放状态和已有成果、推导或计算、验证、生成文稿与复现材料，然后自动发布到本仓库。

**当前没有发布新定理论文。首轮交付是研究基础设施、可复现实验和明确标注的研究记录。** 有限搜索没有找到反例，不等于问题已被解决。

当前主攻已转到 [super-Narayana 行的逐项 q-log-concavity 猜想](research/super-narayana-row-log-concavity/round-003.md)，来自 arXiv:2505.09821v1 Conjecture 2。第三轮核查排除了同文已被后续论文解决的 Conjecture 3，停放了缺少新路线的 CH 局部搜索，并完成新问题的精确校准。完整原题仍未解决；[选题裁决](research/intake/round-003-selection.md)记录了依据。

第四轮给出了 [m=2、m=3 的边界差分正性恒等式](research/super-narayana-row-log-concavity/round-004-boundary-identities.md)，书面论证覆盖这些固定 m 下的全部宽度与 k=1，24 组精确恒等式检查通过。这是范围有限且新颖性未认证的内部进展，尚未进入成果论文目录。

[研究协议](docs/PROTOCOL.md) · [当前进度与下一步](docs/CONTINUATION.md) · [首轮研究记录](research/ch-triangle/notes/round-001/note.md) · [PDF](research/ch-triangle/notes/round-001/note.pdf) · [论文目录](papers/README.md)

## 如何运行

需要 Python 3.11+。研究、推导、查重和审稿由发起本项目的同一条 GPT 对话承担；该对话下的 Codex heartbeat 每小时继续一轮工作。Python 程序负责保存状态、执行精确计算、核对证据和发布检查。代码本身不会凭空证明开放问题。

```console
python -m unittest discover -s tests -v
python harness.py check
python harness.py status
python harness.py next
python harness.py verify
```

首轮实验已经保存。通常直接验证已保存证据；需要复现时运行：

```console
python harness.py reproduce ch-20261201T132416Z-3586baf8
```

新实验必须对应新的可检验目标，保存新种子、参数和代码快照：

```console
python harness.py experiment --seeds 12 --steps 2500 --seed-offset 12
python harness.py diagnose
```

`check` 将实际测试输出绑定到当前代码哈希；代码未变时复用通过记录，发布前强制核对。Git 属性保留文件原始字节，发布时另外核对 Git 索引中的字节与已审核文件一致，避免 Windows/Linux 换行转换破坏证据哈希。

`experiment --baseline` 另外穷举一至五个顶点的全部带标签有向图，仅用于程序校准。首轮已经完成，不应在每次唤醒时重复。

## 已完成的首轮工作

| 项目 | 实际状态 |
| --- | --- |
| 主研究目标 | Caccetta-Haggkvist 猜想的有向三角形问题 |
| 查重排除 | Seymour 原第二邻域猜想：找到已有完整证明及后续证明稿 |
| 待核查候选 | Bai-Li-Park 的强 Seymour 顶点匹配猜想：需检查近期证明是否已蕴含它 |
| 小图穷举校准 | 59,809 个图，两种整数三角形计数实现一致 |
| 启发式搜索 | n=18,21,24，各 12 个固定种子，每种子 2,500 次迭代；未发现反例 |
| 搜索诊断 | 完整检查 2,766 种合法单弧替换；初始循环图都是该邻域下的严格局部最优点 |
| 数学判断 | 已知构造与局部搜索诊断；没有解决原猜想，没有新的全局下界 |

完整输入、邻接矩阵、参数、来源和 SHA-256 在 [runs/](runs/) 中。这里的 GPT 复核来自同一对话，不是独立专家审稿。

第二轮已完成[双弧替换诊断](research/ch-triangle/round-002-two-arc.md)：包括协同反转在内，证明了该循环图族在完整双弧邻域下仍是严格局部最优点。四组有限检查覆盖 17,613 种按平移固定一个尾点的变更，最小三角形增量均为 1。它明确限定为搜索方法诊断，尚未解决原猜想；该轮回归测试共 35 项。备用匹配猜想因新出现的未核验反例声明而继续[保留待查状态](research/strong-seymour/round-002-status.md)。

## 发布约定

- `registry/`：原问题、准确量词、原始出处、有日期的检索和选题判断。
- `research/`：推导、失败路线和清楚标注的研究记录；记录不自动成为成果论文。
- `runs/`：真实运行结果及冻结的代码和输入；不覆盖历史证据。
- `papers/`：通过新颖性、意义、语义、证明与 PDF 复核的成果；部分结果必须明确标注范围。
- `.local/`：本机租约、控制状态、编译中间文件、发布记录；不上传。

发布新论文前先运行 `python harness.py gate PROBLEM_ID`，通过后运行 `release`，最后运行 `publish --message "..."`。程序核对候选哈希，拒绝缺失的审查、数值扫描冒充证明、未标注的部分结论和未经检查的论文目录。它检查证据结构与一致性，数学正确性仍需实质审查。[详细规则与审查格式](docs/RELEASE.md)。

用户已经授权向 `DrEli7/open-research-harness` 自动公开本项目经过检查的文件。`publish` 仅允许该仓库的 `main` 分支，不强推，不发布到 arXiv，不联系第三方。首次建仓使用本机已登录的 GitHub CLI；后续正常 `git` 推送复用现有登录，不把凭据放入代码、日志或提示词。

当前 GitHub 登录未授予 `workflow` 权限，因此云端 Actions 未启用，配置仅保存在 [CI 模板](docs/ci-template.yml)。每次发布由本地自动测试、证据核验和索引字节检查把关；不能声称远端 CI 已通过。流程不自行扩展账号授权。

## 持续运行的范围

用户已将本轮运行的停止时间设为 **2026 年 12 月 2 日 08:00（Asia/Shanghai，北京时间）**。届时停止研究和自动发布，保留成果。停止时间同时写入本机控制文件、命令入口检查和自动任务设置；后续恢复或延长需要用户的新指令。

使用当前 ChatGPT/Codex 订阅中的 GPT；不启动额外的 Codex 会话，不调用付费模型 API，不调用 Go 或本地 Qwen 推理，也不修改它们的全局模式。Heartbeat 依赖本机和 Codex 调度可用；关机、休眠、额度用尽或调度暂停期间不会继续计算。运行状态以该对话和实际记录为准，仓库快照本身不是在线状态证明。

一轮最多聚焦两个问题，遇到重复成果立即排除；连续三轮没有实质进展时记录缺口并换题。新问题可来自数学、理论计算机科学、密码学和理论物理，但必须有人类公开提出的明确问题、可靠开放状态证据和可审查的贡献目标。不能为了“出论文”自造容易的弱题。

本项目原始代码和文字使用 MIT 许可。第三方论文只记录链接、引用与必要摘要，不默认转载全文。引用本工具可使用 [CITATION.cff](CITATION.cff)；将来每篇研究成果单独保存完整引用信息。
