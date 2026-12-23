import xml.etree.ElementTree as ET
from collections import Counter
import matplotlib.pyplot as plt


def load_users_data(filename="users.xml"):
    try:
        users_tree = ET.parse(filename)
        users = []
        for user_elem in users_tree.getroot().findall("user"):
            user = {
                "user_id": int(user_elem.find("user_id").text),
                "name": user_elem.find("name").text,
                "age": int(user_elem.find("age").text),
                "weight": int(user_elem.find("weight").text),
                "fitness_level": user_elem.find("fitness_level").text,
                "workouts": [],
            }
            users.append(user)
        return users
    except FileNotFoundError:
        print(f"Файл {filename} не найден")
        return []


def load_workouts_data(filename="workouts.xml"):
    try:
        workouts_tree = ET.parse(filename)
        workouts = []
        for w_elem in workouts_tree.getroot().findall("workout"):
            workout = {
                "workout_id": int(w_elem.find("workout_id").text),
                "user_id": int(w_elem.find("user_id").text),
                "date": w_elem.find("date").text,
                "type": w_elem.find("type").text,
                "duration": int(w_elem.find("duration").text),
                "distance": float(w_elem.find("distance").text),
                "calories": int(w_elem.find("calories").text),
                "avg_heart_rate": int(w_elem.find("avg_heart_rate").text),
                "intensity": w_elem.find("intensity").text,
            }
            workouts.append(workout)
        return workouts
    except FileNotFoundError:
        print(f"Файл {filename} не найден")
        return []


def get_stats(users, workouts):
    total_workouts = len(workouts)
    total_users = len(users)
    total_calories = sum(w["calories"] for w in workouts)
    total_hours = sum(w["duration"] for w in workouts) / 60
    total_distance = sum(w["distance"] for w in workouts)

    print("ОБЩАЯ СТАТИСТИКА")
    print("===========================")
    print(f"Всего тренировок: {total_workouts}")
    print(f"Всего пользователей: {total_users}")
    print(f"Сожжено калорий: {total_calories}")
    print(f"Общее время: {total_hours:.1f} часов")
    print(f"Пройдено дистанции: {total_distance:.1f} км\n")


def analyze_user_activity(users):
    sorted_users = sorted(users, key=lambda u: len(u["workouts"]), reverse=True)

    print("ТОП-3 АКТИВНЫХ ПОЛЬЗОВАТЕЛЕЙ:")
    for i, u in enumerate(sorted_users[:3], start=1):
        w_count = len(u["workouts"])
        cals = sum(w["calories"] for w in u["workouts"])
        hours = sum(w["duration"] for w in u["workouts"]) / 60
        print(f"{i}. {u['name']} ({u['fitness_level']}):")
        print(f"   Тренировок: {w_count}")
        print(f"   Калорий: {cals}")
        print(f"   Время: {hours:.1f} часов\n")


def analyze_workout_types(workouts):
    total = len(workouts)
    types_dict = {}

    for w in workouts:
        t = w["type"]
        if t not in types_dict:
            types_dict[t] = []
        types_dict[t].append(w)

    print("РАСПРЕДЕЛЕНИЕ ПО ТИПАМ ТРЕНИРОВОК:")
    for w_type, w_list in types_dict.items():
        count = len(w_list)
        percent = (count / total) * 100
        avg_dur = round(sum(w["duration"] for w in w_list) / count)
        avg_cal = round(sum(w["calories"] for w in w_list) / count)
        print(f"{w_type.capitalize()}: {count} тренировок ({percent:.1f}%)")
        print(f"   Средняя длительность: {avg_dur} мин")
        print(f"   Средние калории: {avg_cal} ккал")
    print()


def find_user_workouts(users, user_name):
    user = next(
        (u for u in users if u["name"].lower() == user_name.lower()), None
    )
    if user:
        return user["workouts"]
    return []


def analyze_user(user, workouts):
    if not user:
        print("Пользователь не найден.\n")
        return

    w_count = len(workouts)
    total_cal = sum(w["calories"] for w in workouts)
    total_hours = sum(w["duration"] for w in workouts) / 60
    total_dist = sum(w["distance"] for w in workouts)
    avg_cal = round(total_cal / w_count) if w_count else 0

    fav_type = "нет"
    if workouts:
        fav_type = Counter(w["type"] for w in workouts).most_common(1)[0][0]

    print(f"ДЕТАЛЬНЫЙ АНАЛИЗ ДЛЯ ПОЛЬЗОВАТЕЛЯ: {user['name']}")
    print("=========================================")
    print(f"Возраст: {user['age']} лет, Вес: {user['weight']} кг")
    print(f"Уровень: {user['fitness_level']}")
    print(f"Тренировок: {w_count}")
    print(f"Сожжено калорий: {total_cal}")
    print(f"Общее время: {total_hours:.1f} часов")
    print(f"Пройдено дистанции: {total_dist:.1f} км")
    print(f"Средние калории за тренировку: {avg_cal}")
    print(f"Любимый тип тренировки: {fav_type}\n")


def visualize_data(users, workouts):
    type_counts = Counter(w["type"] for w in workouts)
    plt.figure(figsize=(7, 6))
    plt.pie(
        type_counts.values(),
        labels=type_counts.keys(),
        autopct="%1.1f%%",
        startangle=90,
    )
    plt.title("Распределение типов тренировок")
    plt.tight_layout()
    plt.show()

    sorted_users = sorted(users, key=lambda u: len(u["workouts"]), reverse=True)
    names = [u["name"] for u in sorted_users]
    counts = [len(u["workouts"]) for u in sorted_users]

    plt.figure(figsize=(10, 5))
    bars = plt.bar(names, counts, color="lightblue")
    plt.title("Активность пользователей (количество тренировок)")
    plt.xlabel("Пользователи")
    plt.ylabel("Количество тренировок")
    plt.xticks(rotation=45)
    for bar in bars:
        yval = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            yval + 0.15,
            int(yval),
            ha="center",
        )
    plt.tight_layout()
    plt.show()

    eff_dict = {}
    for w in workouts:
        eff_dict.setdefault(w["type"], []).append(w["calories"] / w["duration"])

    avg_eff = {k: sum(v) / len(v) for k, v in eff_dict.items()}
    sorted_eff = sorted(avg_eff.items(), key=lambda x: x[1], reverse=True)
    eff_types = [x[0] for x in sorted_eff]
    eff_vals = [x[1] for x in sorted_eff]

    plt.figure(figsize=(9, 5))
    bars = plt.bar(eff_types, eff_vals, color="purple", alpha=0.75)
    plt.title("Эффективность тренировок (калории/минуту)")
    plt.xlabel("Тип тренировки")
    plt.ylabel("Калории в минуту")
    plt.xticks(rotation=45)
    for bar in bars:
        yval = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            yval + 0.15,
            f"{yval:.2f}",
            ha="center",
        )
    plt.tight_layout()
    plt.show()

    users_by_cal = sorted(
        users,
        key=lambda u: sum(w["calories"] for w in u["workouts"]),
        reverse=True,
    )
    cal_names = [u["name"] for u in users_by_cal]
    cal_vals = [sum(w["calories"] for w in u["workouts"]) for u in users_by_cal]
    color_map = {
        "продвинутый": "red",
        "средний": "orange",
        "начальный": "green",
    }
    bar_colors = [color_map[u["fitness_level"]] for u in users_by_cal]

    plt.figure(figsize=(10, 5))
    bars = plt.bar(cal_names, cal_vals, color=bar_colors, alpha=0.8)
    plt.title("Сравнение пользователей по общим затраченным калориям")
    plt.xlabel("Пользователи")
    plt.ylabel("Общие калории")
    plt.xticks(rotation=45)

    for bar in bars:
        yval = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            yval + 50,
            f"{yval:,}",
            ha="center",
            fontsize=8,
        )

    legend_handles = [
        plt.Rectangle((0, 0), 1, 1, color=color, alpha=0.8)
        for color in color_map.values()
    ]
    plt.legend(legend_handles, ["Продвинутый", "Средний", "Начальный"])
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    users_data = load_users_data("users.xml")
    workouts_data = load_workouts_data("workouts.xml")

    for u in users_data:
        u["workouts"] = [
            w for w in workouts_data if w["user_id"] == u["user_id"]
        ]

    get_stats(users_data, workouts_data)
    analyze_user_activity(users_data)
    analyze_workout_types(workouts_data)

    target_user = next(
        (u for u in users_data if u["name"].lower() == "борис"), None
    )
    boris_workouts = find_user_workouts(users_data, "Борис")
    analyze_user(target_user, boris_workouts)

    visualize_data(users_data, workouts_data)
