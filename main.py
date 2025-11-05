# app.py
import pandas as pd
import dash
from dash import dcc, html, Input, Output, State, dash_table
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import base64
import io
import numpy as np

# Инициализация приложения Dash
app = dash.Dash(__name__)
app.title = "Аналитика разработки ПО"

# Стили
styles = {
    'container': {
        'backgroundColor': '#f8f9fa',
        'padding': '20px',
        'fontFamily': 'Arial, sans-serif'
    },
    'header': {
        'textAlign': 'center',
        'color': '#2c3e50',
        'marginBottom': '30px'
    },
    'card': {
        'backgroundColor': 'white',
        'padding': '15px',
        'borderRadius': '10px',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
        'marginBottom': '20px'
    },
    'metric-card': {
        'backgroundColor': 'white',
        'padding': '15px',
        'borderRadius': '8px',
        'textAlign': 'center',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
        'margin': '5px'
    }
}

app.layout = html.Div(style=styles['container'], children=[
    html.H1("📊 Дашборд анализа разработки ПО", style=styles['header']),

    # Загрузка файла
    html.Div(style=styles['card'], children=[
        html.H3("📁 Загрузка данных"),
        dcc.Upload(
            id='upload-data',
            children=html.Div([
                'Перетащите или ',
                html.A('выберите CSV файл')
            ]),
            style={
                'width': '100%',
                'height': '60px',
                'lineHeight': '60px',
                'borderWidth': '1px',
                'borderStyle': 'dashed',
                'borderRadius': '5px',
                'textAlign': 'center',
                'margin': '10px 0'
            },
            multiple=False
        ),
        html.Div(id='upload-status'),
        dcc.Store(id='stored-data')
    ]),

    # Фильтры и контролы
    html.Div(style=styles['card'], children=[
        html.H3("🎛️ Фильтры и настройки"),
        html.Div([
            html.Div([
                html.Label("Период анализа:", style={'fontWeight': 'bold'}),
                dcc.Dropdown(
                    id='period-dropdown',
                    options=[
                        {'label': 'День', 'value': 'D'},
                        {'label': 'Неделя', 'value': 'W'},
                        {'label': 'Месяц', 'value': 'M'},
                        {'label': 'Квартал', 'value': 'Q'}
                    ],
                    value='W',
                    style={'width': '200px'}
                )
            ], style={'display': 'inline-block', 'marginRight': '20px'}),

            html.Div([
                html.Label("Тип проекта:", style={'fontWeight': 'bold'}),
                dcc.Dropdown(
                    id='project-type-dropdown',
                    options=[],
                    multi=True,
                    placeholder="Все проекты",
                    style={'width': '250px'}
                )
            ], style={'display': 'inline-block', 'marginRight': '20px'}),

            html.Div([
                html.Label("Команда:", style={'fontWeight': 'bold'}),
                dcc.Dropdown(
                    id='team-dropdown',
                    options=[],
                    multi=True,
                    placeholder="Все команды",
                    style={'width': '200px'}
                )
            ], style={'display': 'inline-block'})
        ])
    ]),

    # Ключевые метрики
    html.Div(id='key-metrics-container', style=styles['card']),

    # Графики
    html.Div([
        html.Div([
            dcc.Graph(id='timeline-chart')
        ], style={**styles['card'], 'width': '100%'}),
    ]),

    html.Div([
        html.Div([
            dcc.Graph(id='category-pie-chart')
        ], style={**styles['card'], 'width': '48%', 'display': 'inline-block'}),

        html.Div([
            dcc.Graph(id='efficiency-histogram')
        ], style={**styles['card'], 'width': '48%', 'display': 'inline-block', 'float': 'right'}),
    ]),

    html.Div([
        html.Div([
            dcc.Graph(id='correlation-scatter-plot')
        ], style={**styles['card'], 'width': '48%', 'display': 'inline-block'}),

        html.Div([
            dcc.Graph(id='velocity-gauge')
        ], style={**styles['card'], 'width': '48%', 'display': 'inline-block', 'float': 'right'}),
    ]),

    # Таблица данных
    html.Div([
        html.H3("📋 Детальные данные"),
        html.Div(id='data-table-container')
    ], style=styles['card'])
])


def parse_uploaded_data(contents):
    """Парсинг загруженного CSV файла"""
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)

    try:
        df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
        # Конвертация даты
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        return df
    except Exception as e:
        print(f"Ошибка загрузки файла: {e}")
        return None


# Callback для загрузки данных
@app.callback(
    [Output('stored-data', 'data'),
     Output('upload-status', 'children'),
     Output('project-type-dropdown', 'options'),
     Output('team-dropdown', 'options')],
    [Input('upload-data', 'contents')],
    [State('upload-data', 'filename')]
)
def update_data(contents, filename):
    if contents is None:
        return None, html.Div(['Ожидание загрузки файла...']), [], []

    df = parse_uploaded_data(contents)
    if df is None:
        return None, html.Div(['Ошибка загрузки файла'], style={'color': 'red'}), [], []

    # Создание options для dropdown'ов
    project_options = [{'label': pt, 'value': pt} for pt in
                       df['project_type'].unique()] if 'project_type' in df.columns else []
    team_options = [{'label': team, 'value': team} for team in df['team'].unique()] if 'team' in df.columns else []

    status = html.Div([
        html.Span(f'✅ Файл {filename} успешно загружен! ', style={'color': 'green'}),
        html.Span(f'Записей: {len(df)}')
    ])

    return df.to_dict('records'), status, project_options, team_options


# Callback для обновления графиков и метрик
@app.callback(
    [Output('key-metrics-container', 'children'),
     Output('timeline-chart', 'figure'),
     Output('category-pie-chart', 'figure'),
     Output('efficiency-histogram', 'figure'),
     Output('correlation-scatter-plot', 'figure'),
     Output('velocity-gauge', 'figure'),
     Output('data-table-container', 'children')],
    [Input('stored-data', 'data'),
     Input('period-dropdown', 'value'),
     Input('project-type-dropdown', 'value'),
     Input('team-dropdown', 'value')]
)
def update_dashboard(data, period, project_types, teams):
    if data is None:
        empty_fig = go.Figure()
        empty_fig.add_annotation(text="Загрузите данные", x=0.5, y=0.5, showarrow=False)
        return (
            html.Div("Загрузите данные для отображения"),
            empty_fig, empty_fig, empty_fig, empty_fig, empty_fig, ""
        )

    df = pd.DataFrame(data)

    # Фильтрация данных
    filtered_df = df.copy()
    if 'date' in df.columns:
        filtered_df['date'] = pd.to_datetime(filtered_df['date'])

    if project_types and len(project_types) > 0:
        filtered_df = filtered_df[filtered_df['project_type'].isin(project_types)]
    if teams and len(teams) > 0:
        filtered_df = filtered_df[filtered_df['team'].isin(teams)]

    if len(filtered_df) == 0:
        empty_fig = go.Figure()
        empty_fig.add_annotation(text="Нет данных", x=0.5, y=0.5, showarrow=False)
        return (
            html.Div("Нет данных для отображения"),
            empty_fig, empty_fig, empty_fig, empty_fig, empty_fig, ""
        )

    # 1. Ключевые метрики
    metrics_html = create_metrics_cards(filtered_df)

    # 2. График временного ряда
    timeline_fig = create_timeline_chart(filtered_df, period)

    # 3. Круговая диаграмма
    pie_fig = create_pie_chart(filtered_df)

    # 4. Гистограмма
    hist_fig = create_histogram(filtered_df)

    # 5. График рассеяния
    scatter_fig = create_scatter_plot(filtered_df)

    # 6. Индикатор скорости
    gauge_fig = create_gauge_chart(filtered_df)

    # 7. Таблица данных
    table = create_data_table(filtered_df)

    return metrics_html, timeline_fig, pie_fig, hist_fig, scatter_fig, gauge_fig, table


def create_metrics_cards(df):
    """Создание карточек с ключевыми метриками"""
    total_tasks = df['tasks_completed'].sum() if 'tasks_completed' in df.columns else 0
    total_bugs = df['bugs_found'].sum() if 'bugs_found' in df.columns else 0
    avg_efficiency = df['efficiency'].mean() if 'efficiency' in df.columns else 0
    avg_velocity = df['velocity'].mean() if 'velocity' in df.columns else 0

    metrics = [
        {'label': 'Всего задач', 'value': f"{total_tasks:,}", 'color': '#27ae60'},
        {'label': 'Найдено багов', 'value': f"{total_bugs:,}", 'color': '#e74c3c'},
        {'label': 'Эффективность', 'value': f"{avg_efficiency:.1f}%", 'color': '#3498db'},
        {'label': 'Скорость', 'value': f"{avg_velocity:.1f}", 'color': '#9b59b6'}
    ]

    return html.Div([
        html.H3("📈 Ключевые метрики"),
        html.Div([
            html.Div([
                html.Div(metric['value'], style={
                    'fontSize': '24px',
                    'fontWeight': 'bold',
                    'color': metric['color']
                }),
                html.Div(metric['label'], style={
                    'fontSize': '14px',
                    'color': '#7f8c8d',
                    'marginTop': '5px'
                })
            ], style=styles['metric-card'])
            for metric in metrics
        ], style={'display': 'flex', 'justifyContent': 'space-around', 'flexWrap': 'wrap'})
    ])


def create_timeline_chart(df, period):
    """Создание графика временного ряда"""
    if 'date' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Нет данных о датах", x=0.5, y=0.5, showarrow=False)
        return fig

    try:
        grouped = df.groupby(pd.Grouper(key='date', freq=period)).agg({
            'tasks_completed': 'sum',
            'bugs_found': 'sum',
            'code_commits': 'sum'
        }).reset_index()

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=grouped['date'], y=grouped['tasks_completed'],
                                 mode='lines', name='Задачи', line=dict(color='#27ae60')))
        fig.add_trace(go.Scatter(x=grouped['date'], y=grouped['bugs_found'],
                                 mode='lines', name='Багги', line=dict(color='#e74c3c')))
        fig.add_trace(go.Scatter(x=grouped['date'], y=grouped['code_commits'],
                                 mode='lines', name='Коммиты', line=dict(color='#3498db')))

        fig.update_layout(
            title='Динамика разработки',
            xaxis_title='Дата',
            yaxis_title='Количество',
            hovermode='x unified'
        )
        return fig
    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(text=f"Ошибка: {e}", x=0.5, y=0.5, showarrow=False)
        return fig


def create_pie_chart(df):
    """Создание круговой диаграммы"""
    if 'project_type' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Нет данных о типах проектов", x=0.5, y=0.5, showarrow=False)
        return fig

    category_data = df.groupby('project_type').agg({
        'tasks_completed': 'sum'
    }).reset_index()

    fig = px.pie(category_data, names='project_type', values='tasks_completed',
                 title='Распределение задач по типам проектов')
    return fig


def create_histogram(df):
    """Создание гистограммы"""
    if 'efficiency' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Нет данных об эффективности", x=0.5, y=0.5, showarrow=False)
        return fig

    fig = px.histogram(df, x='efficiency',
                       title='Распределение эффективности команды',
                       labels={'efficiency': 'Эффективность (%)'})
    return fig


def create_scatter_plot(df):
    """Создание графика рассеяния"""
    if 'code_commits' not in df.columns or 'efficiency' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Недостаточно данных", x=0.5, y=0.5, showarrow=False)
        return fig

    fig = px.scatter(df, x='code_commits', y='efficiency', color='team',
                     title='Корреляция: Коммиты vs Эффективность',
                     labels={'code_commits': 'Коммиты', 'efficiency': 'Эффективность (%)'})
    return fig


def create_gauge_chart(df):
    """Создание индикатора скорости"""
    if 'velocity' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Нет данных о скорости", x=0.5, y=0.5, showarrow=False)
        return fig

    current_velocity = df['velocity'].mean()
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=current_velocity,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Средняя скорость команды"},
        gauge={
            'axis': {'range': [None, 20]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 5], 'color': "red"},
                {'range': [5, 10], 'color': "yellow"},
                {'range': [10, 20], 'color': "green"}]
        }))
    return fig


def create_data_table(df):
    """Создание таблицы данных"""
    # Ограничим количество столбцов для лучшего отображения
    display_columns = [col for col in df.columns if
                       col in ['date', 'project_type', 'team', 'tasks_completed', 'bugs_found', 'efficiency',
                               'velocity']]

    table = dash_table.DataTable(
        data=df[display_columns].to_dict('records'),
        columns=[{"name": col, "id": col} for col in display_columns],
        page_size=10,
        style_table={'overflowX': 'auto'},
        style_cell={
            'textAlign': 'left',
            'padding': '10px',
            'whiteSpace': 'normal',
            'height': 'auto',
        },
        style_header={
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight': 'bold'
        },
    )
    return table


# Исправленный запуск сервера
if __name__ == '__main__':
    app.run(debug=True)