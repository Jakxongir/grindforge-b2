import json
import os
import random
import time
from datetime import datetime


class BodyPlanner:
    """Расчет нагрузки, дней тренировок и ориентиров питания на 6 месяцев."""

    @staticmethod
    def calculate_plan(height_cm: float, weight_kg: float, days_per_week: int) -> dict:
        # Ориентировочный целевой прирост за 6 месяцев для худощавого телосложения (lean bulk)
        target_gain_kg = 5.5 if weight_kg < 60 else 4.5
        target_weight_kg = round(weight_kg + target_gain_kg, 1)

        # Базовый расход энергии (Mifflin-St Jeor для мужчины, условный возраст 15 лет)
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * 15 + 5
        activity_mult = {
            3: 1.45,
            4: 1.55,
            5: 1.65,
            6: 1.72
        }.get(days_per_week, 1.55)

        tdee = bmr * activity_mult
        # Умеренный профицит (+300 ккал) для набора мышц с минимальным лишним жиром
        target_calories = int(round(tdee + 300, -1))
        protein_g = int(round(weight_kg * 1.9))
        fat_g = int(round(weight_kg * 0.9))
        carbs_g = max(80, int(round((target_calories - (protein_g * 4 + fat_g * 9)) / 4)))

        if days_per_week <= 3:
            split = "Full Body (3 дня: Пн / Ср / Пт — база + пресс/кора + отжимания/подтягивания)"
        elif days_per_week == 4:
            split = "Upper / Lower (4 дня: Верх / Низ / Отдых / Верх / Низ — рост массы + выносливость)"
        else:
            split = "Push / Pull / Legs + Conditioning (5–6 дней: жимы/тяга/ноги/кор)"

        return {
            "current_weight": weight_kg,
            "target_weight_6m": target_weight_kg,
            "gain_6m": target_gain_kg,
            "days_per_week": days_per_week,
            "split": split,
            "calories": target_calories,
            "protein_g": protein_g,
            "fat_g": fat_g,
            "carbs_g": carbs_g,
            "phases": [
                "Месяцы 1–2 (Фундамент): техника, рост рабочих повторений в отжиманиях/подтягиваниях/приседах, привычка к профициту калорий.",
                "Месяцы 3–4 (Гипертрофия): прогрессия нагрузки (добавление повторений, пауз, темпа, доп. веса), упор на спину, грудь, плечи и кор.",
                "Месяцы 5–6 (Шлифовка рельефа): закрепление массы, контроль качества питания, удержание объемов и силы."
            ]
        }


class B2Curriculum:
    """База грамматики (от основ до B2) и словарного запаса уровня B2."""

    def __init__(self):
        self.grammar_bank = [
            {
                "id": "ps_pc_1",
                "level": "A2-B1 (Base)",
                "topic": "Present Simple vs Present Continuous",
                "prompt": "Look! He ___ (perform) slow diamond push-ups to build triceps endurance.",
                "options": ["1) performs", "2) is performing", "3) perform"],
                "answer": "2",
                "rule": "Действие прямо в момент речи ('Look!') -> Present Continuous (am/is/are + V-ing)."
            },
            {
                "id": "ps_pc_2",
                "level": "A2-B1 (Base)",
                "topic": "Present Simple vs Present Continuous",
                "prompt": "I usually ___ (track) my workouts and protein intake in a JSON file.",
                "options": ["1) am tracking", "2) tracks", "3) track"],
                "answer": "3",
                "rule": "Регулярная привычка ('usually') -> Present Simple."
            },
            {
                "id": "pp_ps_1",
                "level": "B1 (Bridge)",
                "topic": "Present Perfect vs Past Simple",
                "prompt": "She ___ (already / complete) three sets of pull-ups this morning.",
                "options": ["1) already completed", "2) has already completed", "3) was already completing"],
                "answer": "2",
                "rule": "Результат к настоящему моменту в незавершенный период ('this morning', 'already') -> Present Perfect."
            },
            {
                "id": "cond_2_3",
                "level": "B2 (Core)",
                "topic": "Conditionals (2nd & Mixed)",
                "prompt": "If you ___ (eat) enough protein consistently for six months, you would gain noticeable muscle.",
                "options": ["1) ate", "2) would eat", "3) had eaten"],
                "answer": "1",
                "rule": "Second Conditional (маловероятное/гипотетическое условие в настоящем): If + Past Simple, ... would + V1."
            },
            {
                "id": "passive_b2",
                "level": "B2 (Core)",
                "topic": "Passive Voice (Continuous / Perfect)",
                "prompt": "New recovery protocols ___ (test) by athletes right now.",
                "options": ["1) are testing", "2) are being tested", "3) have tested"],
                "answer": "2",
                "rule": "Действие над объектом прямо сейчас -> Present Continuous Passive (am/is/are + being + V3)."
            },
            {
                "id": "modals_ded",
                "level": "B2 (Core)",
                "topic": "Modals of Deduction",
                "prompt": "He ___ (be) exhausted — he just finished 80 push-ups in two minutes.",
                "options": ["1) must", "2) can't", "3) might not"],
                "answer": "1",
                "rule": "'Must + infinitive' выражает сильную логическую уверенность в настоящем ('наверняка')."
            },
            {
                "id": "inversion_b2",
                "level": "B2+ (Advanced)",
                "topic": "Negative Inversion",
                "prompt": "Not only ___ (improve) his stamina, but he also mastered complex grammar.",
                "options": ["1) he improved", "2) did he improve", "3) he did improve"],
                "answer": "2",
                "rule": "После 'Not only' в начале предложения используется обратный порядок слов (вспомогательный глагол перед подлежащим)."
            },
            {
                "id": "subj_wish",
                "level": "B2+ (Advanced)",
                "topic": "Wish / If only",
                "prompt": "I wish I ___ (start) tracking my macros earlier this year.",
                "options": ["1) started", "2) had started", "3) would start"],
                "answer": "2",
                "rule": "Сожаление о прошлом действии -> 'wish + Past Perfect (had + V3)'."
            }
        ]

        self.vocab_bank = [
            {
                "word": "consistent",
                "pos": "adj",
                "translation": "последовательный, стабильный",
                "example": "Consistent training beats sporadic extreme workouts."
            },
            {
                "word": "resilient",
                "pos": "adj",
                "translation": "выносливый, быстро восстанавливающийся, жизнестойкий",
                "example": "A resilient mindset helps when progress slows down."
            },
            {
                "word": "ambiguous",
                "pos": "adj",
                "translation": "двусмысленный, неясный",
                "example": "Avoid ambiguous wording in your IELTS essays."
            },
            {
                "word": "mitigate",
                "pos": "verb",
                "translation": "смягчать, уменьшать (риск, последствия)",
                "example": "Proper warm-up mitigates the risk of injury."
            },
            {
                "word": "inevitable",
                "pos": "adj",
                "translation": "неизбежный",
                "example": "Muscle soreness is inevitable when you increase volume."
            },
            {
                "word": "fluctuate",
                "pos": "verb",
                "translation": "колебаться, меняться (о цифрах, весе, настроении)",
                "example": "Body weight can fluctuate by a kilo due to water retention."
            },
            {
                "word": "feasible",
                "pos": "adj",
                "translation": "осуществимый, реалистичный",
                "example": "Gaining 5 kg of lean mass in six months is feasible with discipline."
            },
            {
                "word": "substantiate",
                "pos": "verb",
                "translation": "подтверждать фактами, обосновывать",
                "example": "You must substantiate your argument with clear evidence."
            }
        ]

    def pick_grammar_item(self, weak_ids: list) -> dict:
        # 50% шанс повторить вопрос, в котором раньше была ошибка
        if weak_ids and random.random() < 0.5:
            matching = [q for q in self.grammar_bank if q["id"] in weak_ids]
            if matching:
                return random.choice(matching)
        return random.choice(self.grammar_bank)

    def pick_vocab_item(self) -> dict:
        return random.choice(self.vocab_bank)


class GrindForgeApp:
    """Главный класс приложения: тело, тренировки, английский B2 и сохранение в JSON."""

    def __init__(self, filepath: str = "profile_data.json"):
        self.filepath = filepath
        self.curriculum = B2Curriculum()
        self.state = self._load_state()

    def _default_state(self) -> dict:
        # Стартовые параметры по умолчанию под твои данные (173.5 см, 53.5 кг, 4 дня/нед)
        return {
            "profile": {
                "height_cm": 173.5,
                "weight_kg": 53.5,
                "days_per_week": 4
            },
            "stats": {
                "workouts_count": 0,
                "total_sets": 0,
                "total_reps": 0,
                "grammar_correct": 0,
                "grammar_total": 0,
                "vocab_reviewed": 0
            },
            "weak_grammar_ids": [],
            "learned_words": [],
            "logs": []
        }

    def _load_state(self) -> dict:
        if os.path.exists(self.filepath):
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        state = self._default_state()
        self._save_state_raw(state)
        return state

    def _save_state_raw(self, state: dict):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=4)

    def save(self):
        self._save_state_raw(self.state)

    def update_profile(self):
        print("\n--- ОБНОВЛЕНИЕ ПАРАМЕТРОВ ТЕЛА И ГРАФИКА ---")
        try:
            h = float(input(f"Рост в см [{self.state['profile']['height_cm']}]: ") or self.state["profile"]["height_cm"])
            w = float(input(f"Текущий вес в кг [{self.state['profile']['weight_kg']}]: ") or self.state["profile"]["weight_kg"])
            d = int(input(f"Тренировок в неделю (3-6) [{self.state['profile']['days_per_week']}]: ") or self.state["profile"]["days_per_week"])
            if d < 3 or d > 6:
                print("⚠️ Выбери от 3 до 6 дней в неделю.")
                return
            self.state["profile"] = {"height_cm": h, "weight_kg": w, "days_per_week": d}
            self.save()
            print("✅ Профиль обновлен!")
            self.show_6m_blueprint()
        except ValueError:
            print("⚠️ Введи корректные числа.")

    def show_6m_blueprint(self):
        p = self.state["profile"]
        plan = BodyPlanner.calculate_plan(p["height_cm"], p["weight_kg"], p["days_per_week"])
        print("\n" + "=" * 54)
        print("🏋️ ПЛАН НА 6 МЕСЯЦЕВ (НАБОР МЫШЕЧНОЙ МАССЫ И ФОРМЫ)")
        print("=" * 54)
        print(f"Рост / Вес сейчас: {p['height_cm']} см / {plan['current_weight']} кг")
        print(f"Цель через 6 мес:   ~{plan['target_weight_6m']} кг (+{plan['gain_6m']} кг)")
        print(f"Частота:           {plan['days_per_week']} дней/неделю")
        print(f"Сплит:             {plan['split']}")
        print("-" * 54)
        print(f"Ориентир КБЖУ в день: ~{plan['calories']} ккал | Белок: {plan['protein_g']}г | Жиры: {plan['fat_g']}г | Углеводы: {plan['carbs_g']}г")
        print("-" * 54)
        for phase in plan["phases"]:
            print(f"• {phase}")
        print("=" * 54 + "\n")

    def english_drill_b2(self):
        item = self.curriculum.pick_grammar_item(self.state["weak_grammar_ids"])
        print(f"\n📘 [GRAMMAR | {item['level']} — {item['topic']}]")
        print(item["prompt"])
        for opt in item["options"]:
            print(f"  {opt}")

        ans = input("Ответ (1/2/3): ").strip()
        self.state["stats"]["grammar_total"] += 1

        if ans == item["answer"]:
            self.state["stats"]["grammar_correct"] += 1
            if item["id"] in self.state["weak_grammar_ids"]:
                self.state["weak_grammar_ids"].remove(item["id"])
            print(f"✅ Верно! {item['rule']}")
        else:
            if item["id"] not in self.state["weak_grammar_ids"]:
                self.state["weak_grammar_ids"].append(item["id"])
            print(f"❌ Ошибка (вариант {item['answer']}). {item['rule']}")

        vocab = self.curriculum.pick_vocab_item()
        print("\n📗 [B2 VOCABULARY CARD]")
        print(f"Слово:    {vocab['word']} ({vocab['pos']}) — {vocab['translation']}")
        print(f"Пример:   \"{vocab['example']}\"")
        input("Нажми Enter, когда запомнишь слово...")

        self.state["stats"]["vocab_reviewed"] += 1
        if vocab["word"] not in self.state["learned_words"]:
            self.state["learned_words"].append(vocab["word"])
        self.save()

    def log_set_and_rest(self):
        print("\n--- ЗАПИСЬ ПОДХОДА ---")
        exercise = input("Упражнение (например, Push-ups / Pull-ups / Squats / Dips): ").strip() or "Calisthenics Set"
        try:
            reps = int(input("Повторения / секунды: ").strip())
        except ValueError:
            print("⚠️ Нужно ввести целое число.")
            return

        self.state["stats"]["total_sets"] += 1
        self.state["stats"]["total_reps"] += reps
        self.state["logs"].append({
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "exercise": exercise,
            "reps": reps
        })
        self.save()
        print(f"💾 Сохранено: {exercise} x {reps}")

        choice = input("Пройти B2-блок английского + таймер отдыха? (y/n): ").strip().lower()
        if choice == "y":
            self.english_drill_b2()
            try:
                sec = int(input("Секунд отдыха [30]: ").strip() or "30")
            except ValueError:
                sec = 30
            for rem in range(sec, 0, -1):
                print(f"\r⏳ Отдых: {rem:2d} сек...", end="", flush=True)
                time.sleep(1)
            print("\n🔥 Погнали к следующему подходу!\n")

    def show_dashboard(self):
        st = self.state["stats"]
        acc = (st["grammar_correct"] / st["grammar_total"] * 100) if st["grammar_total"] else 0.0
        print("\n" + "=" * 54)
        print("📊 ДАШБОРД ПРОГРЕССА (BODY + B2 ENGLISH)")
        print("=" * 54)
        print(f"Подходов выполнено:     {st['total_sets']} (всего повторений/сек: {st['total_reps']})")
        print(f"Грамматика:            {st['grammar_correct']}/{st['grammar_total']} ({acc:.1f}% точности)")
        print(f"Изучено слов B2:        {len(self.state['learned_words'])} (повторений карточек: {st['vocab_reviewed']})")
        print(f"Тем на повторении:      {len(self.state['weak_grammar_ids'])}")
        print("=" * 54 + "\n")

    def run(self):
        while True:
            print("=== GRINDFORGE B2 & HYPERTROPHY ENGINE ===")
            print("1. Показать план на 6 месяцев (рост/вес/дни/КБЖУ)")
            print("2. Обновить рост, вес и кол-во дней в неделю")
            print("3. Записать подход + B2-тренировка в паузе")
            print("4. Отдельный тренажер грамматики и слов B2")
            print("5. Показать статистику")
            print("6. Выход")
            cmd = input("Выбор: ").strip()

            if cmd == "1":
                self.show_6m_blueprint()
            elif cmd == "2":
                self.update_profile()
            elif cmd == "3":
                self.log_set_and_rest()
            elif cmd == "4":
                self.english_drill_b2()
            elif cmd == "5":
                self.show_dashboard()
            elif cmd == "6":
                self.save()
                print("Прогресс сохранен. Держи темп!")
                break
            else:
                print("⚠️ Неизвестная команда.\n")


if __name__ == "__main__":
    GrindForgeApp().run()
