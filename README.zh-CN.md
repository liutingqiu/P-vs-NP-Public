# P vs NP：选编研究笔记与精确核验

[English](README.md) · [成果与边界](docs/STATUS.md) ·
[复现方法](docs/REPRODUCING.md) · [参考文献](docs/REFERENCES.md)

本仓库选编信息读取、多项式译码及 SAT 仿射结构中的明确命题、证明、证书和核验程序。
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
- **多数块 SAT 归约。** 宽度至多 6 的 CNF 即使承诺解集为空或具有完整
  仿射包，SAT 仍 NP-hard。较大多数块在每块少量任意坐标固定后仍保留完整
  仿射包；这不构成一般算法的时间下界。
- **Fresh 仿射候选列表的条件搜索。** 每轮若有统一多项式生成器返回满足
  指定语义保证的候选列表，就能确定性地找模型；该生成假设与 P=NP 等价。
  没有实现一般生成器，有限测试通过指数真值表提供候选。
- **Mazor–Pass 固定模块复现。** 对附录稀疏化轨迹、§6 有界出现接口及
  从给定整数线性 GIR 输入开始的 §4 计数作有限复现。稀疏化例穷举
  65,536 个赋值，GIR 样例核对 2,304 张截断系数表。未复现完整 §4–§5
  算法链，不据此声称推出 ETH 或 SAT 结论。
- **布尔点值与形式部分的边界。** 一个固定三块例子在全部 4,096 个布尔
  输入上取值相同，但逐块线性部分和低次数截断不同。这只说明该有限例中的
  点值不足以确定指定形式部分，不说明一般转换不存在。
- **有限 NOT 构造与依赖边界。** 两个分别编写的程序复现 TR26-354 指定小实例、
  图限制和排序求补 DAG。所引下界只采用稀疏长度量词；部分依赖审查撤回了未经
  支持的渐近推导，未认证外部核心、Markov 原文或完整一般转换器。

阅读入口：[Q1 定义](research/first-question.zh-CN.md)、
[Q1 结果](research/q1/result.zh-CN.md)、
[Q2 次数证明](research/q2/degree-tradeoff.zh-CN.md)、
[Q2 投影证明](research/q2/geometric-obstruction.zh-CN.md)、
[多数块归约](research/candidate-screening/affine-hull-lift.zh-CN.md)、
[候选列表条件搜索](research/candidate-screening/candidate-hull-search.zh-CN.md)、
[布尔点值有限例子](research/arithmetic-boolean/boolean-fiber.zh-CN.md)、
[有限 NOT 复现与依赖边界](research/negation-bounds/finite-negation.zh-CN.md)。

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
