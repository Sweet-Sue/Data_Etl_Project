# 单门店多平台经营数据分析与自动化报表系统

English: Multi-platform Store Operation Analytics and Automated Reporting System

## 1. 项目背景

美团与饿了么导出的订单数据在字段名称、订单状态、金额口径、
补贴结构和商品明细粒度上存在差异，人工汇总容易出现字段错位、
重复统计和指标口径不统一等问题。

本项目基于 Python、MySQL、SQL 和 Tableau，构建从原始文件读取、
数据清洗、字段标准化、增量入库、指标计算到经营日报输出的完整流程。

## 2. 项目目标

- 统一美团和饿了么订单数据结构
- 自动完成数据清洗、去重和质量校验
- 构建轻量级 MySQL 经营数据集市
- 建立门店经营指标体系
- 自动生成每日经营报表
- 为 Tableau 经营看板提供统一数据源

## 3. 数据处理流程

```text
美团订单文件 ─┐
              ├──→ Python ETL
饿了么订单文件 ─┘
                     ↓
              数据质量校验
                     ↓
                  MySQL
                     ↓
               SQL 指标计算
                     ↓
      Excel日报 / Tableau看板 / 邮件发送
```

## 4. 技术栈

- Python
- Pandas
- OpenPyXL
- MySQL 8.4
- SQL
- Tableau
- Git / GitHub

## 5. 项目目录

```text
src/          Python ETL代码
sql/          建库、建表和指标SQL
docs/         数据字典、字段映射和指标口径
data/sample/  模拟数据
screenshots/  看板及报表截图
