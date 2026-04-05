# WEB数据管理实验项目（Bilibili 版）

这个版本把实验主题统一改成了 `Bilibili 排行榜/热门视频数据`，对应：

- 实验1：基础爬虫，抓取 B 站排行榜视频
- 实验2：反爬处理，补充请求头、Cookie、重试和限速
- 实验3：把抓取结果做成查询与可视化网站

## 快速开始

```powershell
cd D:\teach\webdata\webdata_lab
python scripts\import_csv.py --input data\sample_videos.csv
python app.py
```

默认访问地址：

- [http://127.0.0.1:5000](http://127.0.0.1:5000)

## 抓取 Bilibili 数据

```powershell
python scripts\crawl_bilibili.py --output data\bilibili_ranking.csv --limit 100
```

可选参数：

- `--rid`：分区编号，默认 `0` 表示全站
- `--type`：排行榜类型，默认 `all`
- `--limit`：导出条数，默认 `100`

如果访问被限制，可以配置环境变量 `BILIBILI_COOKIE`。

## 默认存储方式

项目默认使用 `CSV` 作为本地演示数据源，便于在没有 MySQL 的机器上直接运行。
如果后续要切换到数据库版，可以把 `DATABASE_BACKEND` 改为 `mysql`，再执行 `sql/mysql_schema.sql` 建表并导入 CSV。
