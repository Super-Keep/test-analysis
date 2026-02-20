# 竞争分析工具 - 设计文档

## 技术架构

```
┌─────────────────────────────────────────┐
│              前端 (React + Vite)          │
│  Dashboard │ CompareView │ ReportView   │
└──────────────────┬──────────────────────┘
                   │ REST API
┌──────────────────▼──────────────────────┐
│           后端 (FastAPI + Python)         │
│  /api/competitors  │  /api/analysis      │
│  /api/reports      │  /api/search        │
└───────┬───────────────────┬─────────────┘
        │                   │
┌───────▼───────┐   ┌──────▼──────────┐
│  SQLite 数据库  │   │  Web 采集引擎    │
│  (竞品数据存储)  │   │  DuckDuckGo     │
│               │   │  + httpx 抓取    │
└───────────────┘   └─────────────────┘
```

## 技术选型

| 层级 | 技术 | 理由 |
|------|------|------|
| 前端 | React 18 + Vite + TailwindCSS | 快速开发，组件化，响应式 |
| 后端 | FastAPI (Python) | 异步支持好，自带 API 文档，Python 生态丰富 |
| 数据库 | SQLite | 零配置，单文件部署，适合工具类应用 |
| ORM | SQLAlchemy | Python 主流 ORM，支持 SQLite |
| 搜索 | DuckDuckGo (duckduckgo-search) | 免费，无需 API Key |
| 网页抓取 | httpx + BeautifulSoup4 | 异步 HTTP + HTML 解析 |
| 状态管理 | React Context + useReducer | 轻量，无需额外依赖 |

## 数据模型

### competitors 表
```sql
CREATE TABLE competitors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    website TEXT,
    description TEXT,
    industry TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### collected_data 表
```sql
CREATE TABLE collected_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    competitor_id INTEGER NOT NULL,
    category TEXT NOT NULL,  -- 'features' | 'pricing' | 'company_info' | 'reviews'
    content TEXT NOT NULL,   -- JSON 格式存储采集内容
    source_url TEXT,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (competitor_id) REFERENCES competitors(id)
);
```

### analysis_reports 表
```sql
CREATE TABLE analysis_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    competitor_ids TEXT NOT NULL,  -- JSON 数组，参与对比的竞品 ID
    content TEXT NOT NULL,         -- Markdown 格式的报告内容
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## API 设计

### 竞品管理
- `POST /api/competitors/search` - 搜索竞品（调用 DuckDuckGo）
- `POST /api/competitors` - 添加竞品
- `GET /api/competitors` - 获取竞品列表
- `GET /api/competitors/{id}` - 获取竞品详情（含采集数据）
- `DELETE /api/competitors/{id}` - 删除竞品

### 数据采集
- `POST /api/competitors/{id}/collect` - 触发数据采集
- `GET /api/competitors/{id}/history` - 获取采集历史

### 分析与报告
- `POST /api/analysis/compare` - 生成竞品对比分析
- `GET /api/reports` - 获取报告列表
- `GET /api/reports/{id}` - 获取报告详情
- `GET /api/reports/{id}/export` - 导出 Markdown 报告

## 前端页面结构

```
App
├── Dashboard (首页概览)
│   ├── CompetitorCards (竞品卡片列表)
│   └── RecentAnalysis (最近分析摘要)
├── SearchPage (搜索添加竞品)
│   ├── SearchBar
│   └── SearchResults
├── CompareView (对比分析页)
│   ├── FeatureMatrix (功能对比表)
│   ├── PricingCompare (定价对比)
│   └── StrengthWeakness (优劣势)
├── CompetitorDetail (竞品详情页)
│   ├── BasicInfo
│   ├── CollectedData
│   └── HistoryTimeline
└── ReportView (报告页)
    ├── ReportList
    └── ReportDetail
```

## 采集引擎设计

```python
# 采集流程
async def collect_competitor_data(competitor_name: str):
    # 1. DuckDuckGo 搜索获取相关链接
    results = await search_ddg(f"{competitor_name} product features pricing")
    
    # 2. 抓取前 N 个结果页面
    pages = await fetch_pages(results[:5])
    
    # 3. 提取结构化信息
    extracted = extract_info(pages, categories=["features", "pricing", "company_info"])
    
    # 4. 存储到数据库
    await save_collected_data(competitor_id, extracted)
```

## 项目目录结构

```
competitive-analysis-tool/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── models.py            # SQLAlchemy 模型
│   ├── database.py          # 数据库配置
│   ├── routers/
│   │   ├── competitors.py   # 竞品 API
│   │   ├── analysis.py      # 分析 API
│   │   └── reports.py       # 报告 API
│   ├── services/
│   │   ├── search.py        # DuckDuckGo 搜索
│   │   ├── collector.py     # 网页采集
│   │   └── analyzer.py      # 对比分析
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   ├── components/
│   │   └── api/
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 测试策略

| 类型 | 框架 | 覆盖范围 |
|------|------|---------|
| 后端单元测试 | pytest | API 路由、数据模型、采集逻辑 |
| 后端属性测试 | hypothesis | 数据提取、搜索结果解析 |
| 前端测试 | vitest + testing-library | 组件渲染、用户交互 |

### 正确性属性

**P1: 搜索结果完整性** - 对于任意非空搜索词，搜索结果列表中每个条目都包含 title、url、snippet 三个非空字段。
*验证: 需求 1.1*

**P2: 数据采集幂等性** - 对同一竞品连续执行两次采集，数据库中该竞品的 collected_data 记录数恰好增加两条（每次采集独立记录），且两条记录的 collected_at 时间戳不同。
*验证: 需求 2.5*

**P3: 对比分析一致性** - 对于任意 N 个竞品（N≥2）的对比分析，生成的功能对比矩阵行数等于所有竞品功能的并集大小，列数等于 N。
*验证: 需求 3.1*

**P4: 报告内容完整性** - 生成的报告 Markdown 必须包含以下章节：概述、功能对比、定价对比、优劣势分析、建议，且包含生成时间戳和至少一个数据来源链接。
*验证: 需求 4.2, 4.3*
