import xml.etree.ElementTree as ET
import pandas as pd
import matplotlib.pyplot as plt


def load_users_data():
    root = ET.parse('users.xml').getroot()
    return pd.DataFrame([
        {
            'user_id': int(u.find('user_id').text),
            'name': u.find('name').text,
            'age': int(u.find('age').text),
            'weight': int(u.find('weight').text),
            'fitness_level': u.find('fitness_level').text
        }
        for u in root.findall('user')
    ])


def load_workouts_data():
    root = ET.parse('workouts.xml').getroot()
    return pd.DataFrame([
        {
            'workout_id': int(w.find('workout_id').text),
            'user_id': int(w.find('user_id').text),
            'date': w.find('date').text,
            'type': w.find('type').text,
            'duration': int(w.find('duration').text),
            'distance': float(w.find('distance').text),
            'calories': int(w.find('calories').text),
            'avg_heart_rate': int(w.find('avg_heart_rate').text),
            'intensity': w.find('intensity').text
        }
        for w in root.findall('workout')
    ])


def get_stats(users, workouts):
    print("ОБЩАЯ СТАТИСТИКА")
    print("=" * 27)
    print(f"Всего тренировок: {len(workouts)}")
    print(f"Всего пользователей: {len(users)}")
    print(f"Сожжено калорий: {workouts['calories'].sum()}")
    print(f"Общее время: {workouts['duration'].sum() / 60:.1f} часов")
    print(f"Пройдено дистанции: {workouts['distance'].sum():.1f} км")


def analyze_user_activity(users, workouts):
    m = workouts.merge(users, on='user_id')
    agg = (
        m.groupby(['user_id', 'name', 'fitness_level'])
        .agg(
            workouts=('workout_id', 'count'),
            calories=('calories', 'sum'),
            duration=('duration', 'sum')
        )
        .reset_index()
        .sort_values('workouts', ascending=False)
        .head(3)
    )
    print("ТОП-3 АКТИВНЫХ ПОЛЬЗОВАТЕЛЕЙ:")
    for i, row in enumerate(agg.itertuples(), 1):
        print(f"{i}. {row.name} ({row.fitness_level}):")
        print(f" Тренировок: {row.workouts}")
        print(f" Калорий: {row.calories}")
        print(f" Время: {row.duration / 60:.1f} часов")


def analyze_workout_types(workouts):
    g = (
        workouts.groupby('type')
        .agg(
            count=('workout_id', 'count'),
            avg_dur=('duration', 'mean'),
            avg_cal=('calories', 'mean')
        )
        .sort_values('count', ascending=False)
    )
    total = len(workouts)
    print("РАСПРЕДЕЛЕНИЕ ПО ТИПАМ ТРЕНИРОВОК:")
    for t, row in g.iterrows():
        print(f"{t}: {int(row['count'])} тренировок ({row['count'] / total * 100:.1f}%)")
        print(f"Средняя длительность: {round(row['avg_dur'])} мин")
        print(f"Средние калории: {round(row['avg_cal'])} ккал")


def find_user_workouts(users, name):
    u = users[users['name'].str.lower() == name.lower()]
    if u.empty:
        return None, pd.DataFrame()
    return u.iloc[0].to_dict(), workouts_for(users, u.iloc[0]['user_id'])


def workouts_for(users, uid):
    # helper: workouts for a user_id via merge with users df
    pass


def analyze_user(user_row, workouts_df):
    if user_row is None:
        print("Пользователь не найден")
        return
    ws = workouts_df[workouts_df['user_id'] == user_row['user_id']]
    fav = ws['type'].mode().iloc[0] if not ws.empty else "—"
    print(f"ДЕТАЛЬНЫЙ АНАЛИЗ ДЛЯ ПОЛЬЗОВАТЕЛЯ: {user_row['name']}")
    print("=" * 43)
    print(f"Возраст: {user_row['age']} лет, Вес: {user_row['weight']} кг")
    print(f"Уровень: {user_row['fitness_level']}")
    print(f"Тренировок: {len(ws)}")
    print(f"Сожжено калорий: {ws['calories'].sum()}")
    print(f"Общее время: {ws['duration'].sum() / 60:.1f} часов")
    print(f"Пройдено дистанции: {ws['distance'].sum():.1f} км")
    print(f"Средние калории за тренировку: {round(ws['calories'].mean()) if len(ws) else 0}")
    print(f"Любимый тип тренировки: {fav}")
