#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GrindForge B2 — тренировки + английский B2 в паузах между подходами.
Чистый Python 3.8+, без сторонних библиотек.
Данные хранятся в profile_data.json рядом с этим файлом.
"""

import json
import os
import random
import sys
import time
from datetime import date, datetime
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "profile_data.json"

# Чтобы эмодзи и кириллица не ломались в консоли Windows
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass


# ======================================================================
#  ХРАНИЛИЩЕ
# ======================================================================
class Storage:
    """Читает и пишет profile_data.json (запись атомарная)."""

    def __init__(self, path):
        self.path = Path(path)
        self.data = self._load()

    @staticmethod
    def _default():
        return {
            "profile": {},
            "sets": [],
            "b2": {
                "answered": 0,
                "correct": 0,
                "topics": {},
                "mistakes": [],
                "weak_words": [],
                "seen_words": [],
            },
        }

    @classmethod
    def _merge(cls, base, raw):
        for key, value in raw.items():
            if isinstance(value, dict) and isinstance(base.get(key), dict):
                cls._merge(base[key], value)
            else:
                base[key] = value
        return base

    def _load(self):
        if not self.path.exists():
            return self._default()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if not isinstance(raw, dict):
                raise ValueError("bad structure")
            return self._merge(self._default(), raw)
        except (json.JSONDecodeError, OSError, ValueError):
            backup = self.path.with_name("profile_data.broken.json")
            try:
                os.replace(self.path, backup)
            except OSError:
                pass
            print("⚠️  Файл данных был повреждён — сохранил копию как "
                  "profile_data.broken.json и начал с чистого профиля.")
            return self._default()

    def save(self):
        tmp = self.path.with_name(self.path.name + ".tmp")
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, self.path)
        except OSError as exc:
            print("⚠️  Не удалось сохранить данные: {}".format(exc))


# ======================================================================
#  ПЛАНИРОВЩИК ТЕЛА
# ======================================================================
class BodyPlanner:
    SURPLUS_KCAL = 300
    ACTIVITY = {3: 1.375, 4: 1.46, 5: 1.55, 6: 1.65}

    SPLITS = {
        3: ("Full Body", ["Full Body A", "Full Body B", "Full Body C"],
            ["Пн", "Ср", "Пт"]),
        4: ("Upper / Lower", ["Upper A", "Lower A", "Upper B", "Lower B"],
            ["Пн", "Вт", "Чт", "Пт"]),
        5: ("PPL + Upper/Lower", ["Push", "Pull", "Legs", "Upper", "Lower"],
            ["Пн", "Вт", "Ср", "Пт", "Сб"]),
        6: ("PPL x2", ["Push", "Pull", "Legs", "Push", "Pull", "Legs"],
            ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб"]),
    }

    STAGES = [
        ("Этап 01: Фундамент", "Месяцы 1–2",
         "Техника, рост повторений, привычка держать профицит калорий"),
        ("Этап 02: Нагрузка", "Месяцы 3–4",
         "Рост объёма, контроль темпа и пауз, стабильность по дням"),
        ("Этап 03: Шлифовка", "Месяцы 5–6",
         "Закрепление массы и силовых показателей"),
    ]

    @staticmethod
    def calculate(height, weight, days, age=25, sex="м"):
        """Формула Миффлина — Сан Жеора + профицит под набор массы."""
        sex_const = 5 if sex == "м" else -161
        bmr = 10 * weight + 6.25 * height - 5 * age + sex_const
        tdee = bmr * BodyPlanner.ACTIVITY[days]
        target = tdee + BodyPlanner.SURPLUS_KCAL
        protein = 2.0 * weight
        fat = 1.0 * weight
        carbs = max((target - protein * 4 - fat * 9) / 4, 0)
        # реалистичный ориентир: 0.5–0.75 кг в месяц на 6 месяцев
        return {
            "bmr": round(bmr),
            "tdee": round(tdee),
            "target": round(target),
            "protein": round(protein),
            "fat": round(fat),
            "carbs": round(carbs),
            "gain_min": round(0.5 * 6, 1),
            "gain_max": round(0.75 * 6, 1),
        }

    @staticmethod
    def split(days):
        return BodyPlanner.SPLITS[days]

    @staticmethod
    def current_stage(start_iso):
        """Возвращает (номер этапа 1..3, месяц 1..6)."""
        try:
            start = date.fromisoformat(start_iso)
        except (TypeError, ValueError):
            return 1, 1
        month = min(max((date.today() - start).days // 30 + 1, 1), 6)
        stage = 1 if month <= 2 else 2 if month <= 4 else 3
        return stage, month


# ======================================================================
#  КУРС B2: ГРАММАТИКА И СЛОВА
# ======================================================================
def _q(qid, topic, text, options, answer, explanation):
    return {"id": qid, "topic": topic, "text": text, "options": options,
            "answer": answer, "explanation": explanation}


class B2Curriculum:
    LEVELS = {
        "Present Simple / Continuous": "B2",
        "Present Perfect vs Past Simple": "B2",
        "Conditionals": "B2",
        "Passive Voice": "B2",
        "Modals of Deduction": "B2",
        "Negative Inversion": "B2+ (Advanced)",
        "Wish / If only": "B2+ (Advanced)",
    }

    STAGE_TOPICS = {
        1: ["Present Simple / Continuous", "Present Perfect vs Past Simple"],
        2: ["Conditionals", "Passive Voice", "Modals of Deduction"],
        3: ["Negative Inversion", "Wish / If only"],
    }

    QUESTIONS = [
        # --- Present Simple / Continuous ---
        _q("PS1", "Present Simple / Continuous",
           "Look! The athlete ___ (lift) a new personal record right now.",
           ["lifts", "is lifting", "lift"], 1,
           "'Right now' — действие происходит в момент речи: Present Continuous."),
        _q("PS2", "Present Simple / Continuous",
           "Water ___ (boil) at 100 degrees Celsius.",
           ["is boiling", "boils", "boil"], 1,
           "Общеизвестный факт — Present Simple."),
        _q("PS3", "Present Simple / Continuous",
           "I ___ (know) the answer right now.",
           ["am knowing", "know", "knows"], 1,
           "Глаголы состояния (know, believe, understand) не используются в Continuous."),
        _q("PS4", "Present Simple / Continuous",
           "Listen! Somebody ___ (shout) in the corridor.",
           ["shouts", "is shouting", "shout"], 1,
           "'Listen!' — действие идёт прямо сейчас: Present Continuous."),
        _q("PS5", "Present Simple / Continuous",
           "She usually ___ (train) in the morning, but this week she ___ (train) in the evening.",
           ["trains / is training", "is training / trains", "train / training"], 0,
           "Привычка — Present Simple, временная ситуация 'this week' — Present Continuous."),

        # --- Present Perfect vs Past Simple ---
        _q("PP1", "Present Perfect vs Past Simple",
           "I ___ (finish) my workout an hour ago.",
           ["have finished", "finished", "have been finished"], 1,
           "Точное время в прошлом ('an hour ago') — Past Simple."),
        _q("PP2", "Present Perfect vs Past Simple",
           "___ you ever ___ (try) a heavy deadlift?",
           ["Have / try", "Are / tried", "Have / tried"], 2,
           "'Ever' и опыт жизни — Present Perfect: Have you ever tried...?"),
        _q("PP3", "Present Perfect vs Past Simple",
           "He ___ (live) in Tashkent since 2019.",
           ["lived", "has lived", "is living"], 1,
           "'Since' + начало периода — Present Perfect."),
        _q("PP4", "Present Perfect vs Past Simple",
           "Last Monday I ___ (hit) a new personal record.",
           ["have hit", "hit", "had hit"], 1,
           "'Last Monday' — законченное время в прошлом: Past Simple."),
        _q("PP5", "Present Perfect vs Past Simple",
           "She ___ (already / finish) her English homework, so she can rest.",
           ["already finished has", "has already finished", "is already finishing"], 1,
           "Результат важен сейчас, 'already' — Present Perfect: has already finished."),

        # --- Conditionals ---
        _q("CO1", "Conditionals",
           "If I ___ (have) more time, I would train twice a day.",
           ["have", "had", "would have"], 1,
           "Second conditional (нереальное настоящее): If + Past Simple, would + verb."),
        _q("CO2", "Conditionals",
           "If she ___ (eat) enough protein last month, she would have gained more muscle.",
           ["ate", "had eaten", "would eat"], 1,
           "Third conditional (нереальное прошлое): If + Past Perfect, would have + V3."),
        _q("CO3", "Conditionals",
           "Unless you ___ (sleep) well, your muscles won't recover.",
           ["don't sleep", "sleep", "won't sleep"], 1,
           "'Unless' = 'if not', поэтому сам глагол стоит в утвердительной форме."),
        _q("CO4", "Conditionals",
           "If you heat ice, it ___ (melt).",
           ["melts", "would melt", "would have melted"], 0,
           "Zero conditional (законы природы): If + Present Simple, Present Simple."),
        _q("CO5", "Conditionals",
           "If it rains tomorrow, we ___ (train) at home.",
           ["would train", "will train", "trained"], 1,
           "First conditional (реальное будущее): If + Present Simple, will + verb."),

        # --- Passive Voice ---
        _q("PA1", "Passive Voice",
           "The new gym ___ (build) next year.",
           ["will build", "will be built", "is building"], 1,
           "Страдательный залог в будущем: will be + V3."),
        _q("PA2", "Passive Voice",
           "My phone ___ (steal) yesterday.",
           ["was stolen", "stolen", "was stole"], 0,
           "Past Simple Passive: was/were + V3 (stolen)."),
        _q("PA3", "Passive Voice",
           "The results ___ (already / announce).",
           ["have already been announced", "already announced", "are already announcing"], 0,
           "Present Perfect Passive: have/has been + V3."),
        _q("PA4", "Passive Voice",
           "He ___ (tell) to rest more by his coach.",
           ["was told", "told", "was telling"], 0,
           "Действие совершили над ним — Passive: was told."),
        _q("PA5", "Passive Voice",
           "The equipment ___ (clean) every evening.",
           ["is cleaned", "cleans", "is cleaning"], 0,
           "Регулярное действие над предметом — Present Simple Passive: is cleaned."),

        # --- Modals of Deduction ---
        _q("MO1", "Modals of Deduction",
           "He lifted 200 kg without any help — he ___ be very strong.",
           ["must", "can't", "shouldn't"], 0,
           "Уверенный вывод в положительную сторону — must be."),
        _q("MO2", "Modals of Deduction",
           "That ___ be Tom — he's on holiday in Spain this week.",
           ["must", "can't", "should"], 1,
           "Уверенный вывод, что это невозможно — can't be."),
        _q("MO3", "Modals of Deduction",
           "The gym is empty and the lights are off. Everyone ___ gone home.",
           ["must have", "must", "can have"], 0,
           "Вывод о прошлом — must have + V3."),
        _q("MO4", "Modals of Deduction",
           "I'm not sure where she is. She ___ be in the changing room.",
           ["must", "might", "can't"], 1,
           "Предположение без уверенности — might / may / could."),
        _q("MO5", "Modals of Deduction",
           "He didn't answer his phone. He ___ been training with headphones on.",
           ["might have", "might", "must be"], 0,
           "Возможное действие в прошлом — might have + V3."),

        # --- Negative Inversion ---
        _q("NI1", "Negative Inversion",
           "Not only ___ (improve) his stamina, but he also mastered complex grammar.",
           ["he improved", "did he improve", "he did improve"], 1,
           "После 'Not only' в начале предложения используется обратный порядок слов."),
        _q("NI2", "Negative Inversion",
           "Never ___ (I / see) such a heavy barbell.",
           ["I have seen", "have I seen", "I saw"], 1,
           "После 'Never' в начале — инверсия: have I seen."),
        _q("NI3", "Negative Inversion",
           "Hardly ___ (we / start) training when the power went out.",
           ["we had started", "had we started", "did we start"], 1,
           "Hardly ... when: после Hardly — Past Perfect с инверсией (had we started)."),
        _q("NI4", "Negative Inversion",
           "Under no circumstances ___ (you / skip) the warm-up.",
           ["you should skip", "should you skip", "you skip"], 1,
           "После 'Under no circumstances' — инверсия: should you skip."),
        _q("NI5", "Negative Inversion",
           "Rarely ___ (he / miss) a session.",
           ["he misses", "does he miss", "he does miss"], 1,
           "Rarely в начале предложения требует инверсии: does he miss."),

        # --- Wish / If only ---
        _q("WI1", "Wish / If only",
           "I wish I ___ (have) more free time now.",
           ["have", "had", "would have"], 1,
           "Сожаление о настоящем: wish + Past Simple."),
        _q("WI2", "Wish / If only",
           "If only I ___ (start) training earlier last year!",
           ["started", "had started", "would start"], 1,
           "Сожаление о прошлом: if only / wish + Past Perfect."),
        _q("WI3", "Wish / If only",
           "I wish it ___ (stop) raining so we could run outside.",
           ["stops", "would stop", "is stopping"], 1,
           "Раздражение и желание изменить ситуацию: wish + would."),
        _q("WI4", "Wish / If only",
           "She wishes she ___ (can) lift more.",
           ["could", "can", "would can"], 0,
           "У модального can в wish-конструкции форма could."),
        _q("WI5", "Wish / If only",
           "He wishes he ___ (not / eat) so much last night.",
           ["didn't eat", "hadn't eaten", "wouldn't eat"], 1,
           "Сожаление о прошлом — wish + Past Perfect: hadn't eaten."),
    ]

    VOCAB = [
        ("resilient", "adj", "выносливый, жизнестойкий",
         "A resilient mindset helps when progress slows down."),
        ("thrive", "verb", "процветать, хорошо развиваться",
         "Muscles thrive on progressive overload."),
        ("tedious", "adj", "скучный, утомительный",
         "Counting every calorie can feel tedious at first."),
        ("endure", "verb", "выдерживать, терпеть",
         "You have to endure the last reps to grow."),
        ("plateau", "noun", "плато, застой",
         "After a few months my strength hit a plateau."),
        ("consistent", "adj", "последовательный, стабильный",
         "Consistent training beats random hard sessions."),
        ("hinder", "verb", "мешать, препятствовать",
         "Lack of sleep can hinder recovery."),
        ("boost", "verb", "повышать, усиливать",
         "A good playlist can boost your motivation."),
        ("crucial", "adj", "критически важный",
         "Protein intake is crucial for muscle growth."),
        ("strive", "verb", "стремиться, прилагать усилия",
         "She strives to improve every single week."),
        ("relentless", "adj", "неумолимый, неутомимый",
         "His relentless effort finally paid off."),
        ("thorough", "adj", "тщательный, основательный",
         "Do a thorough warm-up before heavy squats."),
        ("reluctant", "adj", "неохотный",
         "I was reluctant to skip rest days, but I needed them."),
        ("overcome", "verb", "преодолевать",
         "He overcame his fear of heavy weights."),
        ("accomplish", "verb", "достигать, выполнять",
         "You can accomplish a lot in six months."),
        ("sustain", "verb", "поддерживать, выдерживать",
         "It is hard to sustain a calorie surplus without planning."),
        ("enhance", "verb", "улучшать, усиливать",
         "Stretching can enhance your flexibility."),
        ("demanding", "adj", "требовательный, тяжёлый",
         "Leg day is the most demanding session of the week."),
        ("setback", "noun", "неудача, откат назад",
         "An injury is a setback, not the end."),
        ("commit", "verb", "посвящать себя, обязываться",
         "Commit to the plan for at least eight weeks."),
        ("gradual", "adj", "постепенный",
         "Gradual progress is more sustainable than quick fixes."),
        ("deliberate", "adj", "намеренный, обдуманный",
         "Deliberate practice makes your grammar sharper."),
        ("tenacity", "noun", "упорство, настойчивость",
         "Tenacity separates beginners from veterans."),
        ("fatigue", "noun", "усталость",
         "Muscle fatigue is a signal, not a stop sign."),
        ("sufficient", "adj", "достаточный",
         "Seven hours of sleep is sufficient for most people."),
    ]

    def __init__(self, store):
        self.store = store
        self.b2 = store.data["b2"]
        self.by_id = {q["id"]: q for q in self.QUESTIONS}
        self.words = {w[0]: w for w in self.VOCAB}
        self._recent = []  # последние показанные вопросы (чтобы не повторять подряд)

    # ---------- выбор заданий ----------
    def pick_question(self, stage=None, only_mistakes=False):
        mistakes = [self.by_id[i] for i in self.b2["mistakes"] if i in self.by_id]
        fresh = [q for q in mistakes if q["id"] not in self._recent]
        if only_mistakes:
            q = random.choice(fresh or mistakes) if mistakes else None
        elif mistakes and random.random() < 0.4:
            q = random.choice(fresh or mistakes)
        else:
            if stage and random.random() < 0.7:
                topics = self.STAGE_TOPICS[stage]
                pool = [x for x in self.QUESTIONS if x["topic"] in topics]
            else:
                pool = self.QUESTIONS
            pool = [x for x in pool if x["id"] not in self._recent] or pool
            q = random.choice(pool)
        if q:
            self._recent = (self._recent + [q["id"]])[-6:]
        return q

    def pick_word(self):
        weak = [self.words[w] for w in self.b2["weak_words"] if w in self.words]
        if weak and random.random() < 0.4:
            return random.choice(weak)
        unseen = [w for w in self.VOCAB if w[0] not in self.b2["seen_words"]]
        return random.choice(unseen or self.VOCAB)

    # ---------- задания ----------
    def ask_question(self, q, ask):
        level = self.LEVELS.get(q["topic"], "B2")
        print("\n📘 [GRAMMAR | {} — {}]".format(level, q["topic"]))
        print(q["text"])
        for i, opt in enumerate(q["options"], 1):
            print("  {}) {}".format(i, opt))
        while True:
            raw = ask("Ответ (1/2/3): ")
            if raw in ("1", "2", "3"):
                choice = int(raw) - 1
                break
            print("Введи 1, 2 или 3.")
        ok = choice == q["answer"]
        self._record(q, ok)
        if ok:
            print("✅ Верно! {}".format(q["explanation"]))
        else:
            print("❌ Неверно. Правильный ответ: {}) {}".format(
                q["answer"] + 1, q["options"][q["answer"]]))
            print("💡 {}".format(q["explanation"]))
        return ok

    def _record(self, q, ok):
        self.b2["answered"] += 1
        topic = self.b2["topics"].setdefault(q["topic"], {"answered": 0, "correct": 0})
        topic["answered"] += 1
        if ok:
            self.b2["correct"] += 1
            topic["correct"] += 1
            if q["id"] in self.b2["mistakes"]:
                self.b2["mistakes"].remove(q["id"])
        elif q["id"] not in self.b2["mistakes"]:
            self.b2["mistakes"].append(q["id"])
        self.store.save()

    def show_card(self, word, ask):
        w, pos, tr, example = word
        print("\n📗 [B2 VOCABULARY CARD]")
        print("Слово:    {} ({}) — {}".format(w, pos, tr))
        print('Пример:   "{}"'.format(example))
        raw = ask("Знал это слово? (д/н): ").lower()
        known = raw not in ("н", "n", "нет", "no")
        if w not in self.b2["seen_words"]:
            self.b2["seen_words"].append(w)
        if known and w in self.b2["weak_words"]:
            self.b2["weak_words"].remove(w)
        elif not known and w not in self.b2["weak_words"]:
            self.b2["weak_words"].append(w)
        self.store.save()

    def pause_task(self, stage, ask):
        """Одно задание на время паузы: чаще грамматика, иногда слово."""
        if random.random() < 0.7:
            self.ask_question(self.pick_question(stage), ask)
        else:
            self.show_card(self.pick_word(), ask)


# ======================================================================
#  ПРИЛОЖЕНИЕ
# ======================================================================
class GrindForgeApp:
    def __init__(self):
        self.store = Storage(DATA_FILE)
        self.planner = BodyPlanner()
        self.b2 = B2Curriculum(self.store)

    # ---------- ввод ----------
    @staticmethod
    def ask(prompt):
        try:
            return input(prompt).strip()
        except EOFError:
            print("\nВвод закончился. Выход.")
            raise SystemExit(0)

    def ask_number(self, prompt, lo, hi, integer=False, default=None):
        while True:
            raw = self.ask(prompt).replace(",", ".")
            if raw == "" and default is not None:
                return default
            try:
                value = int(float(raw)) if integer else float(raw)
            except ValueError:
                print("Нужно число.")
                continue
            if lo <= value <= hi:
                return value
            print("Допустимый диапазон: {}–{}.".format(lo, hi))

    # ---------- профиль ----------
    def has_profile(self):
        p = self.store.data["profile"]
        return all(k in p for k in ("height", "weight", "days"))

    def update_profile(self):
        print("\n=== ПРОФИЛЬ ===")
        old = self.store.data["profile"]
        height = self.ask_number("Рост (см): ", 120, 230)
        weight = self.ask_number("Вес (кг): ", 35, 250)
        days = self.ask_number("Тренировок в неделю (3–6): ", 3, 6, integer=True)
        age = self.ask_number("Возраст [Enter = 25]: ", 14, 80, integer=True, default=25)
        while True:
            sex = self.ask("Пол (м/ж) [Enter = м]: ").lower() or "м"
            if sex in ("м", "m", "муж"):
                sex = "м"
                break
            if sex in ("ж", "f", "жен"):
                sex = "ж"
                break
            print("Введи м или ж.")
        self.store.data["profile"] = {
            "height": height,
            "weight": weight,
            "days": days,
            "age": age,
            "sex": sex,
            "start_date": old.get("start_date") or date.today().isoformat(),
        }
        self.store.save()
        print("✅ Профиль сохранён.")

    def ensure_profile(self):
        if not self.has_profile():
            print("Сначала нужен профиль — заполним его.")
            self.update_profile()

    # ---------- план ----------
    def show_plan(self):
        self.ensure_profile()
        p = self.store.data["profile"]
        r = self.planner.calculate(p["height"], p["weight"], p["days"],
                                   p.get("age", 25), p.get("sex", "м"))
        name, sessions, weekdays = self.planner.split(p["days"])
        stage, month = self.planner.current_stage(p.get("start_date"))

        print("\n" + "=" * 52)
        print("  ПЛАН НА 6 МЕСЯЦЕВ")
        print("=" * 52)
        print("Рост {:g} см | Вес {:g} кг | Тренировок в неделю: {}".format(
            p["height"], p["weight"], p["days"]))
        print("\n🔥 Калории")
        print("  Базовый обмен (BMR):       {} ккал".format(r["bmr"]))
        print("  Дневной расход (TDEE):     {} ккал".format(r["tdee"]))
        print("  Цель с профицитом (+{}):  {} ккал".format(
            self.planner.SURPLUS_KCAL, r["target"]))
        print("\n🍗 БЖУ в день")
        print("  Белки:    {} г".format(r["protein"]))
        print("  Жиры:     {} г".format(r["fat"]))
        print("  Углеводы: {} г".format(r["carbs"]))
        print("\n📈 Ориентир набора за 6 месяцев: +{}–{} кг".format(
            r["gain_min"], r["gain_max"]))
        print("   (это ориентир, а не обещание: смотри на тренд веса за 2–3 недели)")
        print("\n🗓  Сплит: {}".format(name))
        for day, session in zip(weekdays, sessions):
            print("  {} — {}".format(day, session))
        print("\n🎯 Этапы")
        for i, (title, period, focus) in enumerate(self.planner.STAGES, 1):
            mark = "▶" if i == stage else " "
            print(" {} {} ({}): {}".format(mark, title, period, focus))
        print("\nСейчас ты на {}-м месяце, этап {}.".format(month, stage))

    # ---------- подходы ----------
    def log_sets(self):
        self.ensure_profile()
        p = self.store.data["profile"]
        stage, _ = self.planner.current_stage(p.get("start_date"))
        rest = self.ask_number("Отдых между подходами, сек [Enter = 90]: ",
                               5, 600, integer=True, default=90)
        last_exercise = ""
        print("\nEnter — повторить прошлое упражнение, 0 — вернуться в меню.")
        while True:
            hint = " [{}]".format(last_exercise) if last_exercise else ""
            exercise = self.ask("\nУпражнение{}: ".format(hint)) or last_exercise
            if exercise == "0":
                return
            if not exercise:
                print("Введи название упражнения (или 0 для выхода).")
                continue
            last_exercise = exercise
            weight = self.ask_number("Рабочий вес (кг, 0 = своё тело): ", 0, 1000)
            reps = self.ask_number("Повторения: ", 1, 200, integer=True)
            self.store.data["sets"].append({
                "ts": datetime.now().isoformat(timespec="seconds"),
                "exercise": exercise,
                "weight": weight,
                "reps": reps,
            })
            self.store.save()
            print("💾 Записано: {} — {:g} кг × {}".format(exercise, weight, reps))

            started = time.time()
            self.b2.pause_task(stage, self.ask)
            left = int(rest - (time.time() - started))
            if left > 0:
                self.countdown(left)
            else:
                print("⏱  Пока ты решал задание, отдых уже закончился.")
            print("🔥 Следующий подход!")

    @staticmethod
    def countdown(seconds):
        try:
            for remaining in range(seconds, 0, -1):
                print("\r⏱  Отдых: {:02d}:{:02d}   (Ctrl+C — пропустить)  ".format(
                    remaining // 60, remaining % 60), end="", flush=True)
                time.sleep(1)
            print("\r✅ Отдых закончен!" + " " * 40)
        except KeyboardInterrupt:
            print("\r⏭  Отдых пропущен." + " " * 40)

    # ---------- тренажёр B2 ----------
    def trainer(self):
        while True:
            print("\n=== ТРЕНАЖЁР B2 ===")
            print("1. Грамматика (5 вопросов)")
            print("2. Слова B2 (5 карточек)")
            print("3. Работа над ошибками ({} в очереди)".format(
                len(self.store.data["b2"]["mistakes"])))
            print("0. Назад")
            choice = self.ask("Выбор: ")
            if choice == "1":
                p = self.store.data["profile"]
                stage = self.planner.current_stage(p.get("start_date"))[0] \
                    if p.get("start_date") else None
                score = sum(self.b2.ask_question(self.b2.pick_question(stage), self.ask)
                            for _ in range(5))
                print("\n🏁 Результат: {}/5".format(score))
            elif choice == "2":
                for _ in range(5):
                    self.b2.show_card(self.b2.pick_word(), self.ask)
            elif choice == "3":
                self.review_mistakes()
            elif choice == "0":
                return
            else:
                print("Выбери пункт из меню.")

    def review_mistakes(self):
        ids = [i for i in self.store.data["b2"]["mistakes"] if i in self.b2.by_id]
        if not ids:
            print("🎉 Ошибок в очереди нет — отлично!")
            return
        batch = random.sample(ids, min(5, len(ids)))
        score = 0
        for qid in batch:
            score += self.b2.ask_question(self.b2.by_id[qid], self.ask)
        print("\n🏁 Результат: {}/{}. Осталось ошибок в очереди: {}".format(
            score, len(batch), len(self.store.data["b2"]["mistakes"])))

    # ---------- статистика ----------
    @staticmethod
    def bar(value, total, width=20):
        filled = int(round(width * value / total)) if total else 0
        return "█" * filled + "░" * (width - filled)

    def show_stats(self):
        data = self.store.data
        sets = data["sets"]
        b2 = data["b2"]
        print("\n" + "=" * 52)
        print("  СТАТИСТИКА")
        print("=" * 52)

        print("\n🏋️  Тренировки")
        if not sets:
            print("  Подходов пока нет — запиши первый (пункт 3).")
        else:
            volume = sum(s["weight"] * s["reps"] for s in sets)
            days = len({s["ts"][:10] for s in sets})
            print("  Всего подходов:  {}".format(len(sets)))
            print("  Тренировочных дней: {}".format(days))
            print("  Общий тоннаж:    {:.0f} кг".format(volume))
            best = {}
            for s in sets:
                if s["weight"] > best.get(s["exercise"], (0, 0))[0]:
                    best[s["exercise"]] = (s["weight"], s["reps"])
            print("  Рекорды по весу:")
            for name, (w, r) in sorted(best.items(), key=lambda kv: -kv[1][0])[:5]:
                print("    {} — {:g} кг × {}".format(name, w, r))
            print("  Последние подходы:")
            for s in sets[-5:]:
                print("    {}  {} — {:g} кг × {}".format(
                    s["ts"].replace("T", " "), s["exercise"], s["weight"], s["reps"]))

        print("\n🧠 Английский B2")
        answered, correct = b2["answered"], b2["correct"]
        if not answered:
            print("  Заданий пока нет.")
        else:
            print("  Точность: {} {}/{} ({:.0f}%)".format(
                self.bar(correct, answered), correct, answered, 100 * correct / answered))
            for topic, t in b2["topics"].items():
                print("  {:<32} {} {}/{}".format(
                    topic, self.bar(t["correct"], t["answered"], 10),
                    t["correct"], t["answered"]))
        print("  Слов изучено: {}/{}".format(
            len(b2["seen_words"]), len(B2Curriculum.VOCAB)))
        print("  Ошибок в очереди: {}".format(len(b2["mistakes"])))
        print("  Слов на повтор:   {}".format(len(b2["weak_words"])))

    # ---------- главное меню ----------
    def run(self):
        while True:
            print("\n=== GRINDFORGE B2 & HYPERTROPHY ENGINE ===")
            print("1. Показать план на 6 месяцев (рост/вес/дни/КБЖУ)")
            print("2. Обновить рост, вес и кол-во дней в неделю")
            print("3. Записать подход + B2-тренировка в паузе")
            print("4. Отдельный тренажер грамматики и слов B2")
            print("5. Показать статистику")
            print("6. Выход")
            choice = self.ask("Выбор: ")
            try:
                if choice == "1":
                    self.show_plan()
                elif choice == "2":
                    self.update_profile()
                elif choice == "3":
                    self.log_sets()
                elif choice == "4":
                    self.trainer()
                elif choice == "5":
                    self.show_stats()
                elif choice == "6":
                    print("Увидимся на следующей тренировке! 💪")
                    return
                else:
                    print("Выбери пункт от 1 до 6.")
            except KeyboardInterrupt:
                print("\nВозврат в главное меню.")


def main():
    try:
        GrindForgeApp().run()
    except KeyboardInterrupt:
        print("\nДо встречи! 💪")


if __name__ == "__main__":
    main()
