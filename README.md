<div align="center">

# ⚡ GrindForge: 6-Month Hypertrophy & B2 English CLI

**Train your body. Upgrade your English. Zero wasted rest time.**

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-success?style=for-the-badge)
![Architecture](https://img.shields.io/badge/Architecture-OOP%20%2B%20JSON-orange?style=for-the-badge)
![Level](https://img.shields.io/badge/English%20Target-B2%20Upper--Intermediate-blueviolet?style=for-the-badge)

</div>

---

## 🎯 What is GrindForge?

**GrindForge** is a lightweight, zero-dependency Python CLI engine built for disciplined self-improvement. Instead of scrolling mindlessly between workout sets, GrindForge turns every rest interval into an active **B2 English grammar & vocabulary drill**, while dynamically calculating a **6-month hypertrophy and nutrition blueprint** tailored to your body metrics.

---

## 🚀 Key Features

| Module | What It Does |
| :--- | :--- |
| **🏋️ Body & 6-Month Planner** | Calculates BMR/TDEE, daily calorie surplus, macro split (Protein / Fats / Carbs), target 6-month weight gain, and weekly training split based on height, weight, and training frequency. |
| **⏱ Active Rest Engine** | Logs workout sets and reps, then launches a recovery countdown paired with an instant English challenge. |
| **📘 B2 Grammar & Vocab Trainer** | Covers core-to-advanced topics (*Present Simple/Continuous, Present Perfect, Conditionals, Passive Voice, Modals of Deduction, Negative Inversion, Wish/If only*) plus curated B2 vocabulary cards. |
| **🧠 Spaced Error Loop** | Tracks weak grammar IDs in `profile_data.json` and prioritizes missed rules until mastered. |
| **💾 Local JSON Persistence** | Automatically saves user metrics, workout logs, learned vocabulary, and accuracy stats with zero external database setup. |

---

## 🏗 Architecture

The codebase follows clean Object-Oriented Programming (OOP) principles using only Python's standard library (`json`, `os`, `random`, `time`, `datetime`):

- **`BodyPlanner`** — Stateless calculation engine for 6-month transformation phases, macro targets, and split selection (*Full Body*, *Upper/Lower*, or *PPL*).
- **`B2Curriculum`** — Structured bank of multi-level grammar questions and B2 lexical items with rule explanations and adaptive question selection.
- **`GrindForgeApp`** — Main CLI controller managing state persistence, workout logging, active rest timers, and progress analytics.

---

## 🖥 Terminal Preview

```text
=== GRINDFORGE B2 & HYPERTROPHY ENGINE ===
1. Показать план на 6 месяцев (рост/вес/дни/КБЖУ)
2. Обновить рост, вес и кол-во дней в неделю
3. Записать подход + B2-тренировка в паузе
4. Отдельный тренажер грамматики и слов B2
5. Показать статистику
6. Выход

📘 [GRAMMAR | B2+ (Advanced) — Negative Inversion]
Not only ___ (improve) his stamina, but he also mastered complex grammar.
  1) he improved
  2) did he improve
  3) he did improve
Ответ (1/2/3): 2
✅ Верно! После 'Not only' в начале предложения используется обратный порядок слов.
