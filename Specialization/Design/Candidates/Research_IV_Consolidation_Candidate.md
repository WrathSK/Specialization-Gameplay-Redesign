# 科研四级：能力合并（已由 D0069 吸收）

> 2026-12-05：负责人以设计交接把本合并写入 Design（[D0069](../Design_ChangeLog.md#accepted-d0069--2026-12-05)），现行规则见[科研四级](../Research.md#科研基础设施合并能力最终名称待定)。本文以下内容保留为接收时的记录，不再是现行依据。

2026-12-01 接收。负责人已决定把“科研基础设施”和“学术主持”合并为一项四级能力。这份整理写于洞见突破可行性调查之前；负责人决定先实现洞见突破，确认没有问题后再把合并写入 Design。在此之前，现行 Design（D0068）的四项四级能力不变，本文不是正式规则，也不授权实施。

## 接收时的核对

- 表中数值已核对无误：S×D＋每座建筑S 与 S×(4＋D) 在一至四级建筑、专家满员时分别为 4/10、15/21、36/40、70/70，仅有区域时为 0/4。
- 前提是每级一座合格建筑、专家满员。学术主持按每座合格建筑分别计算且不受 D 上限限制；若 HD 同级有多座可建学院建筑或有被掠夺建筑，差值会与表不同，尚未核查 HD 学院建筑链。
- 专家不满员时新公式相对更强（例：一级建筑 1 名专家，旧 2、新 5）。
- 写入时需同步修改 D0068：四级由四项变为三项（合并能力、学术传统、洞见突破），原文中“不定下洞见突破”的措辞已被 D0068 取代。
- 学术主持已在运行包中实现；合并是运行改动，不只是文档改动。
- 待定：合并能力名称；+4 为当前平衡候选。

## 负责人提交原文

# Research ACTIVE IV — Ability Consolidation

## 1. Existing Abilities

- 科研基础设施 (Research Infrastructure):
  Each working Campus specialist receives +D Science.

- 学术主持 (Academic Chair):
  Each eligible ordinary Campus building receives +S Science, where S is the number of working Campus specialists.

The two abilities have substantially overlapping gameplay incentives: developing Campus infrastructure and employing specialists.

## 2. Proposed Consolidated Ability

Merge both abilities into a single Research ACTIVE IV ability.

Each working Campus specialist receives:

- +4 base Science.
- +D additional Science, based on Campus infrastructure depth.

Formula:

Science = S × (4 + D)

Where:
- S = number of working Campus specialists.
- D = existing Campus infrastructure depth, capped at 10.

Campus buildings no longer receive additional Science directly from working specialists through Academic Chair. Their native yields remain unchanged.

## 3. Balance Comparison

Assuming full specialist occupancy under HD, with one base district specialist slot and one additional slot per building:

| Campus Development | D | Specialists | Previous Combined | New | Difference |
|---|---:|---:|---:|---:|---:|
| District only | 0 | 1 | 0 | 4 | +4 |
| T1 | 1 | 2 | 4 | 10 | +6 |
| T2 | 3 | 3 | 15 | 21 | +6 |
| T3 | 6 | 4 | 36 | 40 | +4 |
| T4 | 10 | 5 | 70 | 70 | 0 |

All values are additional base Science before percentage modifiers.

The consolidation improves early-stage effectiveness while preserving the previous combined late-game output under the standard four-tier building chain.

## 4. Design Rationale

A mature research institution provides researchers with both:

- Fundamental research capability through institutional organization and professional expertise.
- Additional research capability through increasingly developed scientific infrastructure.

The consolidation also frees an ACTIVE IV ability slot for a mechanically distinct ability.

洞见突破 (Insight Breakthrough) is the preferred candidate for that slot and is undergoing separate technical feasibility investigation.

## 5. Scope

- Preserve Academic Tradition without modification.
- Preserve existing D calculation and specialist eligibility.
- Remove Academic Chair as an independent ability.
- The consolidated ability's final name remains undecided.
- The +4 base Science value is the current balance candidate.
- Do not finalize Insight Breakthrough as part of this consolidation.

No implementation is authorized by this summary.
