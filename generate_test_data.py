import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_software_dev_data():
    """Генерация тестовых данных для разработки ПО"""
    np.random.seed(42)

    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 1, 1)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')

    project_types = ['Web-разработка', 'Мобильное приложение', 'Desktop приложение', 'API разработка']
    teams = ['Frontend', 'Backend', 'Mobile', 'QA', 'DevOps']

    data = []

    for i, date in enumerate(dates):
        project_type = np.random.choice(project_types)
        team = np.random.choice(teams)

        # Базовые метрики
        base_tasks = 5 + 0.002 * i
        seasonal = 2 * np.sin(2 * np.pi * i / 30)

        tasks_completed = max(1, int(base_tasks + seasonal + np.random.normal(0, 1.5)))
        bugs_found = max(0, int(tasks_completed * 0.25 + np.random.normal(0, 1)))
        code_commits = max(1, int(tasks_completed * 1.8 + np.random.normal(0, 2)))

        # Расчет эффективности и скорости
        efficiency = min(100, max(0, 70 + np.random.normal(0, 10)))
        velocity = tasks_completed * np.random.uniform(0.5, 1.5)

        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'project_type': project_type,
            'team': team,
            'tasks_completed': tasks_completed,
            'bugs_found': bugs_found,
            'code_commits': code_commits,
            'efficiency': round(efficiency, 1),
            'velocity': round(velocity, 1)
        })

    return pd.DataFrame(data)


# Создание и сохранение тестовых данных
if __name__ == '__main__':
    df = generate_software_dev_data()
    df.to_csv('software_development_data.csv', index=False, encoding='utf-8')
    print("Тестовые данные сохранены в 'software_development_data.csv'")
    print(f"Размер датасета: {df.shape}")
    print("\nПервые 5 строк:")
    print(df.head())