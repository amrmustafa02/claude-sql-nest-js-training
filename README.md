# Claude SQL & NestJS Training

Self-study materials covering database design, SQL, and NestJS — each topic written as a deep-dive with diagrams, real-world examples, and exercises. Open the `.html` files in a browser for the best experience (diagrams are embedded); the `.md` files are the editable sources.

## 📁 Structure

```
sql/        Database design & SQL deep dives + practice
nestjs/     NestJS learning plan & lesson walkthroughs
```

## 🗄️ SQL & Database (`sql/`)

| File | What it covers |
|------|----------------|
| `database_design_summary` | Relationships, participation, keys, ER→table mapping, joins, subqueries, aggregates, grouping, constraints, DB rules, UNION, cascade |
| `normalization_deep_dive` | Anomalies, 1NF→5NF, BCNF, denormalization (architect's view) |
| `sql_statements` | DDL / DML / DQL / DCL / TCL with examples + diagrams |
| `advanced_database_topics` | Indexing & EXPLAIN, transactions & isolation levels, window functions, CTEs, CASE, views, NULL logic, stored procedures |
| `database_exercises` | **12 use-case exercises** (design + query tasks) covering every topic |
| `database_erds` | ERD diagram + `CREATE TABLE` SQL for all 12 use cases (reference solutions) |

Diagrams live in `sql/diagrams/` (concept diagrams + 12 ERDs).

## 🪺 NestJS (`nestjs/`)

| File | What it covers |
|------|----------------|
| `nestjs_learning_plan` | 2-week intensive plan; lesson index with links |
| `nestjs_lesson_01` | What NestJS is & your first app (with under-the-hood deep dives) |
| `nestjs_lesson_02` | Controllers & routing |

Diagrams live in `nestjs/diagrams/`.

## Stack for the NestJS track

NestJS v11 · PostgreSQL · Prisma.

---

*Generated as a personal learning resource.*
