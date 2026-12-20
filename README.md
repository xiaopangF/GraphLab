# GraphLab · Exact Vertex Cover

研究顶点覆盖精确算法中分支选点、团划分剪枝和顶点编号对搜索成本的影响。另含聚类点删除的对照实验。

[复现说明](REPRODUCTION.md) · [实验数据](results/study.csv)

## 主要结果

30 张 40 点合成图，每图五种编号、两个预算、四种配置。相较最大度分支，加入团剪枝后总节点减少 52.0%，累计耗时减少 24.3%。小图计时受机器影响，结论仅限本组实验。

## 运行

需要 Python 3.9+ 和支持 128 位整数的 GCC / Clang。运行 python run.py 完成构建、测试与实验。下载 GraphLab3.html 后用浏览器打开可查看交互报告。

reproduce/analysis.py 使用 NumPy 2.3.5 复核论文统计区间，读取 reproduce 目录中的原始快照。代码、测试和研究报告使用 AI 辅助完成。
