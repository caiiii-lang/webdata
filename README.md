# WEB数据管理实验项目

这个项目对应 `实验1 + 实验2 + 实验3` 的统一实现：

- 实验1：基础爬虫，抓取豆瓣 Top250 电影榜单
- 实验2：在实验1基础上补充反爬处理策略
- 实验3：将抓取结果导入数据库，构建查询与可视化网站

## 目录结构

```text
webdata_lab/
├─ app.py
├─ config.py
├─ crawler/
├─ data/
├─ docs/
├─ scripts/
├─ sql/
└─ webapp/
```

## 快速开始

```powershell
cd D:\teach\webdata\webdata_lab
python scripts\import_csv.py --input data\sample_movies.csv
python app.py
```

默认访问地址：

- [http://127.0.0.1:5000](http://127.0.0.1:5000)

## 爬虫使用

```powershell
python scripts\crawl_douban.py --output data\douban_top250.csv --max-pages 10
```

如果站点访问受到限制，可以补充 `DOUBAN_COOKIE` 再执行抓取。

## 默认存储方式

当前项目默认使用 `CSV` 作为本地演示数据源，这样在没有 MySQL 的机器上也能直接运行。
如果你需要按课程要求展示数据库设计，可以：

1. 本地演示阶段继续使用 CSV
2. 报告里说明最终部署数据库结构
3. 后续切换到 MySQL 运行同一套字段设计

## MySQL 切换

1. 安装 `PyMySQL`
2. 配置环境变量
3. 将 `DATABASE_BACKEND` 改为 `mysql`
4. 执行 [mysql_schema.sql](D:\teach\webdata\webdata_lab\sql\mysql_schema.sql)
5. 用 [import_csv.py](D:\teach\webdata\webdata_lab\scripts\import_csv.py) 导入 CSV

## 对应实验

- 实验1：使用爬虫脚本抓取榜单并导出 CSV
- 实验2：重点说明请求头、限速、重试、Cookie 和异常处理
- 实验3：导入数据库并启动 Flask 网站

## 提交参考

- [report_outlines.md](D:\teach\webdata\webdata_lab\docs\report_outlines.md)
- [submission_checklist.md](D:\teach\webdata\webdata_lab\docs\submission_checklist.md)
> Bilibili version: see [README_BILIBILI.md](D:\teach\webdata\webdata_lab\README_BILIBILI.md)
