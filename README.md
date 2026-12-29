# P5 · 信号衰减与持仓

当估错预测的有效期限，仓位、换手和净效用会如何变化？

**2026-12-29 · 合成路径**　按零比例费优化后冻结仓位，再收单边 10 bp，固定持仓在本模拟中领先。下一步将比例费直接纳入优化。

[首轮结果与复现命令](RESULTS.md) · [跨组审查](https://github.com/mengmeng12/alpha-research-inputs/blob/main/REVIEW.md)

[研究计划](PLAN.md) · [输入契约](https://github.com/mengmeng12/alpha-research-inputs/blob/main/CONTRACT.md) · [研究协议](https://github.com/mengmeng12/alpha-research-inputs/blob/main/PROTOCOL.md) · [六组进度](https://github.com/mengmeng12/alpha-research-inputs)


## 本地复核

本轮使用 Python 3.13.5，依赖版本见 [requirements.txt](requirements.txt)。运行不依赖真实数据。P6 直接导入本仓库的 synthetic.py。

```sh
python -B -m unittest discover -v
```
