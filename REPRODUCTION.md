# GraphLab 3.0 · 度量与征服、团划分下界及编号敏感性

先打开 GraphLab3.html，在浏览器中切换编号。下方的 GraphLab2.html 保留前两阶段研究快照。先前测试日志 test.txt 为 2.0 版，test3.txt 对应当前 33 个配置，覆盖 34,108 张图、7,859,313 次判定，另测第 128 位。

## 复现第三阶段

- 全流程用 python run.py，含旧版实验，可能需要数分钟。请从项目根目录运行，不用 Python -O。新实验每个子进程超时 30 秒。
- 快速检查权重用 python weights.py 和 python certificate.py。后者读取 C++ 中的权重及 q，用精确分数核验，CSV 的 score 为显示用浮点值。
- 编译后依次用 python study.py 和 python dashboard.py 可仅重做新增实验。results/study.csv 为明细，comparison.csv 的 spread 为逐图编号极差比的中位数。order=0 表示原编号。复跑仅刷新 HTML 交互数据，正文为初次测量。
- 新命令模式 measure、clique、both 与 max 使用相同接口。证明限定 rules=7。例子用 ./graph clique 25 7 7 < study_graphs/WS_306_0.txt ，再将文件末尾 0 换为 2。PowerShell 请用 Get-Content study_graphs/WS_306_0.txt | ./graph.exe clique 25 7 7 。原编号 1 个节点，重排 2 为 55 个。
- 最佳阅读顺序为交互案例、src/measure.inc、certificate.py、study.py。编译环境为 Linux x86_64 GCC，未实测 Windows。源码、分析和实验由 AI 辅助生成，展示时按实际情况描述自己的验证和修改。

# GraphLab · 参数化图算法实验

先打开离线报告 GraphLab2.html。按左右方向键翻页，打印可导出十页 PDF。报告为随包实验快照，重跑会更新 results 下 CSV 和 SVG，不改报告。

## 一键复现

解压后在本目录打开终端。需要 Python 3.9+ 和支持 __uint128_t 的 64 位 GCC（Windows 可用 x86_64 MinGW-w64 的 g++），无需 pip。不要开启 Python 的 -O 选项，审计使用 assert。

- Windows 终端执行 `py run.py`，如果已配置 python 也可用 `python run.py`。
- Linux / macOS 执行 `python3 run.py`。也可设置环境变量 CXX=clang++。依赖 128 位整数扩展和 GCC/Clang 位操作内建函数，不支持原生 MSVC。
- 依次编译、差分测试、生成数据并运行实验、独立核对最优解。测试打印 PASS。重跑前若要保留原始计时，请备份 results。每个实验子进程限时 15 秒，超时直接中止，不剔除失败样本。
- 可选 CMake 只构建求解器及单元测试。基准脚本从项目根目录寻找 graph 或 graph.exe，推荐直接运行 run.py。

## 命令行示范

在 Bash 或 Windows cmd 中使用以下命令。PowerShell 用 `Get-Content graphs/VC_ER_101.txt | ./graph.exe max min`。

```sh
g++ -O3 -std=c++17 src/main.cpp -o graph
./graph max min < graphs/VC_ER_101.txt
./graph max 13 7 5 < graphs/VC_WS_102.txt
./graph look 13 7 5 < graphs/VC_WS_102.txt
./graph cvd 7 < graphs/CVD_WS_105.txt
./graph pair 7 < graphs/CVD_WS_105.txt
python3 tests/audit.py
```

首例最优值为 13。第二、三例都应返回 yes=0，节点数分别为 21、15。最后两次求解都应返回 yes=1。自定义图用首行 n m、接着 m 行 u v，顶点从 1 到 n，简单无向图，不允许环、重复边、注释或多余输入。最多 128 点，指数搜索可能在远小于 128 点时就很慢。先用小图。

## 接口

graph MODE K [rules] [reps]。K 是 0 到 n 之间的预算或 min（二分最优值）。判定模式只保证返回合法解。rules 默认 7，位 1 去孤立点，位 2 选叶子邻居，位 4 使用高度数强制和边数界。每次扫描按编号，先检查叶规则再检查高度数规则，选点后重新扫描。CVD 忽略这些位。reps 默认 1，推荐奇数。

|MODE|分支规则|
|---|---|
|edge|取最高度点与首个邻居形成的边，依次选两端之一|
|max / min / random|最大度、最小正度、按编号蓄水池抽样（固定种子 42，取模有微小偏差）|
|neighbor|最大化自身度数加邻居度数总和|
|look|试算选点和选全部邻居，最小化两边约简后顶点数之和，失败分支计 0|
|cvd / pair|单条诱导路径分支 / 重叠路径分支及不相交终止|

除 edge 外 VC 策略在最大度 ≤2 时直接求解。并列优先小编号。JSON 的 yes 表示可行性，vertices 是解，k 为实际预算。nodes 含根、失败及终止调用，depth 从零开始。forced 为全树约简选点数，排除低度直接解与前瞻。probes 单列前瞻试算次数。root_n、root_k 为根约简后规模和预算，-1 表示根约简已判失败。us 为排序后下标 reps/2（下取整）的微秒耗时，包含求解状态初始化，不含解析、进程启动、输出和 min 的二分过程。

## 阅读顺序

1. src/solver.hpp 的 Graph 用 128 位整数保存集合。search 中 s 是剩余图，take 是已选解，k 是剩余预算。branch 按值传递掩码，兄弟分支无需回滚。
2. 先看 reduce 与 max，再看 paths 和 pair。tests/check.cpp 按剩余连通分量验证，tests/audit.py 独立核对实验输出。
3. bench.py 生成全部实例。results/runs.csv 每行一个配置和预算，summary.csv 的 us 是各实例计时中位数之和，median_us 是它们的中位数。图表分列独立刻度，横向仅比较同一列。原测试日志 test.txt 与 audit.txt 为随包快照。
4. 面试前尝试独立手推一个五点环，解释为何不选某顶点时要选其全部邻居，再复现上述两个 WS 例子。按实际完成情况说明 AI 辅助和自己的复核工作。

## 2.0 新增模式与结果复核

- tie 在最高度点并列时才调用前瞻。lp 先执行指定的普通约简，再在根调用 src/lp.inc，二分图最大匹配生成半整数解。root_n 和 root_k 此时为匹配核化后结果，若被 2k 界拒绝仍可读。forced 包括核化选点。普通约简先判失败时根字段仍为 -1。
- CVD 四组按“重叠分支、无重叠时直接终止”排列，single 是关关，raw 是开关，pack 是关开，pair 是开开。它们按同一顺序找重叠，cvd 是独立的首路径基线。所有 CVD 模式均忽略 rules。
- 主实验共 120 图、2040 行。ER 独立边概率 4/(n-1)，BA 初始一条边，每次按度选两个不同顶点，WS 四正则环格重连率 0.25。图名末三位是种子，101–110 和 201–210 分别为两批。运行 python review.py 输出第二批汇总和四组对照。计时合计单位为微秒。
- 结构测试独立保存在 results/scale.csv。127 点奇环覆盖为 64，完全二分图 K48,80 的 48 条独立匹配边给出下界，选小侧达界。42 条分离三点路径加两孤立点，两种问题均需 42 点。跨高低位四环加孤立点，两种问题均需 2 点。
- karate.txt 取自 Zachary (1977)，数据转自 [NetworkX social.py](https://networkx.org/documentation/stable/_modules/networkx/generators/social.html)，按正权项取无向并集，去权重，编号加一。tests/scale.py 用残余边集 DP 和逐边检验复核。可用 ./graph lp 13 < graphs/karate.txt 复现根节点拒绝，改 14 查看证书。
- 自检包含 0–6 点全部标号图，执行需一定时间。若在 Windows 上编译时报告 __uint128_t 未定义，请检查 g++ -dumpmachine 的目标是否为 x86_64。仅在 Linux 实测，原生 MSVC 不支持本实现。
