# P vs NP：选编研究笔记与精确核验

[English](README.md) · [成果与边界](docs/STATUS.md) ·
[复现方法](docs/REPRODUCING.md) · [参考文献](docs/REFERENCES.md)

本仓库公开两个定义明确的局部课题及其证明、证书和核验程序。
**目前没有解决一般 P vs NP，没有给出一般电路下界或新的 SAT 时间界。**
研究不预设 P = NP 或 P ≠ NP。

- **Q1：指定整数逐行编码类的精确最优值。** k=4、5 各 265 组规范化
  参数，最优分别为 70、252 位，全部最优矩阵为 I、I−C、I+C；未优于
  直接发送数据库。另有所有 k≥4 的解析下界，但仅适用于规定成本模型。
- **Q2：固定二元线性提示后的最低有理多项式次数。** 给出每个非空提示
  纤维上的准确公式及 r(d+1)≥L。中层读取关系的仿射提示率准确为 1/2。
- **Q2：局部几何加权次数。** 平均归一化加权次数至少为
  max(0,1−2r/L)，并处理有效地址坐标。它不能直接成为最终计数多项式
  的次数下界，也没有排除全部有限域算法。

阅读入口：[Q1 定义](research/first-question.zh-CN.md)、
[Q1 结果](research/q1/result.zh-CN.md)、
[Q2 次数证明](research/q2/degree-tradeoff.zh-CN.md)、
[Q2 投影证明](research/q2/geometric-obstruction.zh-CN.md)。

```bash
python3 -B scripts/validate_release.py
```

需要 Python 3.11 以上、标准库及系统 IANA 时区数据。证书验证使用精确整数、有理数和有限域
运算；有限检查用于发现错误，一般参数结论仍依赖书面证明。本次发布没有
Lean 形式化。已记录的独立复核属于项目内自动化复核，不是外部专家评审；
不主张谱方法、字符方法或局部结果的原创性。

公开版本单独保存 Git 历史、选编来源指纹、复现证据和发布日志。
每天北京时间 16:00 审查研究更新，完成核验与脱敏后才发布；待审材料持续
保留在本地待审清单。发布规则见[公开整理政策](docs/PUBLICATION_POLICY.md)。

GitHub 归属与署名：[liutingqiu](https://github.com/liutingqiu)。
本次没有添加开源许可证，详见[使用与署名说明](docs/RIGHTS.md)。
