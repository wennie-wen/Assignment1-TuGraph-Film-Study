# 实验复现

环境为 Ubuntu 22.04 x86-64、Python 3 和 TuGraph 4.5.2。Windows 可使用 WSL 2。以下命令均在仓库根目录执行。

1. 将课程提供的 person.csv、movie.csv 和 produce.csv 放到 lab 目录，保留原始文件头。原始文件不随仓库发布。
2. 执行 `bash run.sh`。脚本用 curl 下载并校验安装包，解压到 tg 目录。prepare.py 生成 UTF-8 数据副本和 import.json，start.sh 在独立临时目录中导入 film 子图并启动服务。预留约 4 GB 磁盘空间。
3. 在浏览器访问 http://127.0.0.1:7070，使用 bolt://127.0.0.1:7687 连接。首次登录参照 [TuGraph 官方说明](https://tugraph-db.readthedocs.io/zh-cn/latest/3.quick-start/1.preparation.html) 修改初始密码。只在本机实验环境运行。
4. 在新建的 film 子图中按顺序运行 [queries.cypher](queries.cypher) 的 13 条语句。第 2、4、6 条会写入测试数据、修改年份和清理测试记录。开始前确认编号 900001 未被占用。第 5 条需要在第 6 条删除之前执行。
5. 在另一个终端执行 `python3 lab/verify.py`，输入本次实验的 admin 密码。脚本只读比对人物、电影、制片关系和聚合结果。核对完成后，在服务终端按 Ctrl+C 关闭实验库。

仅复算制片人组合时，运行 `python3 lab/prepare.py`，查看 lab/data/pairs.csv。绘制合作影片胶片图和制片人关系图可运行 `python3 lab/plot.py`，需要 Matplotlib、Arial 和微软雅黑字体。

## 查询与图表对应关系

| 语句序号 | 报告插图 | 核验内容 |
| --- | --- | --- |
| 01 | 图 4 | 顶点与边的导入记录数 |
| 02、03、04 | 图 5 至 7 | 增加测试人物和制片关系，查回关联电影，对照新旧年份 |
| 05、08 | 图 17、18 | 删除测试边前后使用相同语句统计组合数、累计合作次数和重复合作组合数 |
| 06、07 | 图 8、9 | 删除测试记录并核验图规模 |
| 09 | 图 10 | 电影 641 的图视图 |
| 10、11 | 图 11、12 | 筛选至少两次合作的组合并回查第一组的四部影片 |
| 12、13 | 图 15、16 | 按搭档统计合作频数，按影片统计制片人数 |

[db_results.json](db_results.json) 记录本次实验结果，trial 和 stats 分别对应第 5 条和第 8 条。图视图的 graph 记录仅保留制片人编号、姓名和电影编号。图 13、14 由 [plot.py](plot.py) 从数据表生成。图 14 的范围限定为第 11 条返回的四部影片。

[verify.py](verify.py) 逐行比对完整字段和边端点，并通过两种方法复核 31 次合作。第 13 条只返回存在制片边的影片，按 54 部减去其中的 36 部，可得缺少制片关系的 18 部。

执行 `python3 lab/prepare.py` 后，运行 `python3 lab/compare.py` 可直接对照图 17 和图 18。脚本在内存中分别枚举原表及含测试边的副本，与两次 TuGraph 实测结果比较，不修改源文件或数据库。核验输出保存在 [validation.txt](validation.txt)。
