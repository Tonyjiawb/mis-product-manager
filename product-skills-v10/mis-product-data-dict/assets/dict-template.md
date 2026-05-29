# 《数据字典》文档结构模板（模块化版）

本模板分为两部分：
- **一、00-总览.md 模板**：全局实体清单 + 通用枚举字典 + ER 关系图
- **二、单模块模板**：每个模块一个 .md 文件，每个实体配三类不变式与状态机对齐

---

## 一、00-总览.md 模板（`产品文档/数据字典/00-总览.md`）

### 1. 文档说明
- 关联 SRS / SPEC / 接口 版本号
- 模块清单（与 SRS/00-总览.md 完全一致）

### 2. 全局实体清单

| 实体编号 | 实体英文名 | 中文名 | 归属模块 | 业务定位 |
|---|---|---|---|---|
| ENT-订单-001 | Order | 订单 | 订单 | 用户购买商品的核心交易记录 |

### 3. 通用枚举字典

⚠️ 所有枚举集中在此定义。模块文件只引用枚举名，不重复定义。

| 枚举名 | 枚举值 | 中文含义 | 适用实体.字段 | 备注 |
|---|---|---|---|---|
| OrderStatus | PENDING_PAY | 待支付 | Order.status | 关联 ST-订单-XXX |
| OrderStatus | PAID | 已支付 | Order.status | 关联 ST-订单-XXX |
| OrderStatus | SHIPPED | 已发货 | Order.status | 关联 ST-订单-XXX |
| Gender | M | 男 | User.gender | - |
| Gender | F | 女 | User.gender | - |
| Gender | U | 未指定 | User.gender | 默认值 |

### 4. 跨实体 ER 关系图

```mermaid
erDiagram
    User ||--o{ Order : "下单"
    Order ||--|{ OrderItem : "包含"
    Order ||--o| Payment : "对应"
    Product ||--o{ OrderItem : "出现在"
```

### 5. 全局命名规范

| 项目 | 规范 |
|---|---|
| 实体英文名 | 大驼峰，单数（Order 而非 Orders） |
| 字段英文名 | 小驼峰（orderId、createTime） |
| 主键字段 | id（统一），关联外键 <实体>Id（如 orderId） |
| 时间字段 | createTime / updateTime / deleteTime（软删除） |
| 状态字段 | status，必须配状态机 |
| 金额字段 | amount，类型 Decimal，精度 2 位 |

### 6. 编号规则
- ENT-<模块>-001：实体
- INV-<模块>-001：实体不变式
- FINV-<模块>-001：字段不变式
- 状态机引用：ST-<模块>-XXX（在 SPEC 文档定义）

---

## 二、单模块模板（`产品文档/数据字典/<模块名>.md`）

### 1. 模块概述
- 关联 SRS 模块、SPEC 业务规则范围、接口文档范围
- 包含的实体清单

### 2. 各实体详细定义

每个实体一个独立小节，按以下结构填充：

---

#### ENT-<模块>-001 实体英文名（实体中文名）

##### 2.1 实体基本信息

| 项目 | 内容 |
|---|---|
| 实体编号 | ENT-<模块>-001 |
| 英文名 | Order |
| 中文名 | 订单 |
| 归属模块 | 订单 |
| 业务定位 | 用户购买商品的核心交易记录 |
| 关联 SRS 需求 | REQ-订单-001 ~ REQ-订单-020 |
| 关联 SPEC 规则 | BR-订单-001 ~ BR-订单-030 |

##### 2.2 字段明细表

| 字段名(英文) | 中文名 | 类型 | 长度/精度 | 必填 | 默认值 | 枚举名 | 业务说明 | 关联接口字段 |
|---|---|---|---|---|---|---|---|---|
| id | 订单 ID | String | 32 | 是 | - | - | 系统生成的全局唯一订单标识 | API-订单-001.orderId |
| userId | 用户 ID | String | 32 | 是 | - | - | 下单用户 | API-订单-001.userId |
| status | 订单状态 | String | 20 | 是 | PENDING_PAY | OrderStatus | 见 ST-订单-001 状态机 | API-订单-001.status |
| amount | 订单金额 | Decimal | (12,2) | 是 | 0.00 | - | 实付金额（含税含运费） | API-订单-001.amount |
| createTime | 创建时间 | DateTime | - | 是 | NOW() | - | 订单创建时间 | API-订单-001.createTime |

##### 2.3 实体不变式 INV-<模块>-XXX

⚠️ 每个实体**至少 2 条**。实体不变式 = 实体级业务事实，任何时候都成立。

| INV 编号 | 不变式描述 | 转写为约束的提示 | 关联商业不变式 |
|---|---|---|---|
| INV-订单-001 | 订单总金额始终等于明细金额之和减去优惠金额 | 触发器 / 应用层校验：amount = SUM(items.price × items.qty) - discount | BI-订单-002 |
| INV-订单-002 | 订单必须属于且只属于一个用户 | 外键约束 + userId NOT NULL | BI-订单-001 |
| INV-订单-003 | 已支付订单的金额不可修改 | 应用层校验：status IN (PAID, SHIPPED, COMPLETED) 时 amount 不可变 | BI-订单-002 |

##### 2.4 字段不变式 FINV-<模块>-XXX

| FINV 编号 | 涉及字段 | 约束类型 | 约束描述 | 违反时处理 |
|---|---|---|---|---|
| FINV-订单-001 | amount | 取值范围 | amount > 0 且 amount ≤ 999999.99 | 拒绝写入，返回 ERR-订单-100 |
| FINV-订单-002 | id | 唯一性 | 全局唯一 | 主键冲突，返回 ERR-订单-200 |
| FINV-订单-003 | userId, status | 跨字段约束 | 同一 userId 同时存在的 PENDING_PAY 订单不超过 10 个 | 拒绝创建，返回 ERR-订单-101 |
| FINV-订单-004 | createTime, updateTime | 关联约束 | updateTime ≥ createTime | 应用层校验 |

##### 2.5 状态机合法跳转

⚠️ 完全引用 SPEC 的 ST-<模块>-XXX，再补字段变更对照表。

引用 SPEC 状态机：见 `产品文档/SPEC/订单.md` 的 ST-订单-001 ~ ST-订单-010。

**状态-允许的字段变更**对照表：

| 当前状态 | 允许变更的字段 | 禁止变更的字段 | 备注 |
|---|---|---|---|
| PENDING_PAY | items, amount, address | userId, id | 用户可修改订单内容 |
| PAID | address（仅未发货前） | items, amount, userId | 已支付不可改金额 |
| SHIPPED | - | 所有字段 | 已发货后只读 |
| COMPLETED | - | 所有字段 | 已完成只读 |
| CANCELLED | - | 所有字段 | 已取消只读 |

##### 2.6 数据生命周期

| 阶段 | 触发条件 | 业务规则 |
|---|---|---|
| 创建 | 用户提交订单 | status = PENDING_PAY，30 分钟未支付自动取消 |
| 变更 | 用户编辑 / 系统状态推进 | 受字段不变式 FINV 和状态机 ST 双重约束 |
| 软删除 | 用户主动删除 / 系统自动 | 仅 CANCELLED / COMPLETED 状态可软删除，保留 7 年 |
| 硬删除 | 不允许 | 商业系统订单数据永不硬删 |
| 归档 | COMPLETED 满 2 年 | 迁移到冷存储，仍可查询 |

##### 2.7 关联实体

| 关联实体 | 关系类型 | 关联字段 | 业务含义 |
|---|---|---|---|
| User | 多对一 | Order.userId → User.id | 订单归属用户 |
| OrderItem | 一对多 | OrderItem.orderId → Order.id | 订单包含的商品明细 |
| Payment | 一对一 | Payment.orderId → Order.id | 订单的支付记录 |

---

（每个实体重复 2.1 ~ 2.7 结构）

### 3. 模块内数据校验规则汇总

将上述各实体的 INV 和 FINV 汇总为一张表，便于开发实现时查阅。

| 编号 | 类型 | 涉及实体 | 涉及字段 | 描述 |
|---|---|---|---|---|
| INV-订单-001 | 实体不变式 | Order | - | 订单总金额等于明细之和减优惠 |
| FINV-订单-001 | 字段不变式 | Order | amount | amount > 0 且 ≤ 999999.99 |
