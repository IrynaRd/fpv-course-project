# Система автономного керування безпілотним літальним апаратом (курсовий проєкт, варіант 44)

Система автономного польоту FPV в симуляції: Gazebo Sim (Harmonic) +
ArduPilot SITL + ROS 2 Humble + Python. Дрон піднімається, проходить маршрут з
п'яти точок у лабіринті, будує шлях алгоритмом A*, обходить перешкоди та
здійснює приземлення. Результати польотів записуються в журнал.

## Індивідуальне завдання (варіант 44)

| Параметр | Значення |
|---|---|
| Маршрут | R02 (5 точок, маршрут задано у `config/routes/r02.yaml`) |
| Алгоритм | A: A\*, евристика мангеттенська, 4 сусіди, вага 1,0 |
| Безпечний відступ | 0,8 м |
| Гранична швидкість | 0,7 м/с |
| Досліджуваний параметр | згладжування маршруту (вимкнене / одна ітерація / до припинення змін) |
| Базове значення | до припинення змін |
| Допуск досягнення точки | 0,2 м |

**Примітка.** П'яту точку зсунуто з Δx = 4,0 до 4,9, бо
початкова позиція потрапляла на стіну лабіринту: `waypoints_dx: [5.2, 7.8, 8.2, 5.8, 4.9]`,
`waypoints_dy: [-0.1, 0.8, -0.4, -1.1, 0.2]`.

## Вимоги

- Ubuntu 22.04 (у тому числі WSL2)
- ROS 2 Humble
- Gazebo Sim Harmonic та пакети ArduPilot для ROS 2 (`ardupilot_gz`,
  `ardupilot_gazebo`, `ardupilot_msgs`), зібрані у робочому просторі
  `~/ardu_ws`
- `slam_toolbox`, `ros_gz_sim`, `tf2_ros`
- Python 3.10, `pytest`, `pytest-cov`, `PyYAML`

```bash
sudo apt install ros-humble-slam-toolbox ros-humble-ros-gzharmonic \
  python3-pytest python3-pytest-cov python3-yaml
```

Робочий простір ArduPilot очікується в `~/ardu_ws`.

## Складання

```bash
cd ~/fpv_course_project
source /opt/ros/humble/setup.bash
source ~/ardu_ws/install/setup.bash
colcon build --symlink-install --packages-select course_project
source install/setup.bash
```

## Запуск

**Термінал 1: симуляція (Gazebo + ArduPilot SITL + лабіринт):**

```bash
cd ~/fpv_course_project
./src/course_project/scripts/start_sim_maze.sh
```

Треба дочекатися, поки ArduPilot завантажиться і дрон з'явиться в лабіринті.

**Термінал 2: місія (SLAM, планувальник, керування, безпека, журнал):**

```bash
cd ~/fpv_course_project
./src/course_project/scripts/start_course_project.sh [експеримент]
```

Експерименти (config/experiments/):

| Аргумент | Призначення |
|---|---|
| `smoothing_disabled` | згладжування вимкнене |
| `smoothing_one_iteration` | одна ітерація згладжування |
| `smoothing_changes_cease` | до припинення змін - базове значення |
| `obstacle_static` | сценарій Т3 (статична перешкода) |
| `obstacle_dynamic` | сценарій Т4 (динамічна перешкода) |

Другий необов'язковий аргумент задає маршрут: ім'я файлу в
`src/course_project/config/routes/` без розширення (за замовчуванням `r02`).
Приклад: `./src/course_project/scripts/start_course_project.sh smoothing_changes_cease r02`.
Новий маршрут додається окремим файлом `config/routes/<ім'я>.yaml` зі списками
`waypoints_dx` і `waypoints_dy`, код змінювати не потрібно.

Місія виконується автоматично: перевірка готовності, перемикання в GUIDED,
arm, зліт на 1,5 м, прохід маршруту, посадка. Після посадки всі вузли
завершуються самі.

### Перешкоди (Т3, Т4)

```bash
./src/course_project/scripts/spawn_obstacle.sh 2.1 3.0 t3
./src/course_project/scripts/spawn_obstacle.sh -4.4 2.5 t4
./src/course_project/scripts/remove_obstacle.sh t3
```

Координати можна задавати будь-які. У наведеному приклаі t3 - назва (необов'язкова) перешкоди, яка задається до старту місії, t4 - динамічна перешкода, під час польоту, координати X, Y у системі карти (map). Остання команда прибирає перешкоду.

### Візуалізація

RViz запускається разом із симуляцією. Конфігурація:
`src/course_project/RViz/demonstration.rviz`. Показує карту
`/map`, запланований шлях `/planner/path`, дані лідара `/scan`.

## Зупинка

- Нормальне завершення: після посадки місія завершується сама.
- Примусова зупинка місії: `Ctrl+C` у терміналі 2. Вузли завершуються і припиняють надсилати команди.
- Зупинка симуляції: `Ctrl+C` у терміналі 1 або
  `pkill -f gz; pkill -f mavproxy; pkill -f arducopter`.

## Перевірка - тести

Модульні тести перевіряють логіку без ROS і симуляції (планування, згладжування,
швидкість, правила безпеки, метрики):

```bash
./src/course_project/scripts/run_tests.sh
```

Покриття коду: 37 тестів проходять, покриття модулів логіки 98%.

```bash
cd src/course_project
python3 -m pytest test \
  --ignore=test/test_copyright.py --ignore=test/test_flake8.py --ignore=test/test_pep257.py \
  --cov=course_project/planning --cov=course_project/control \
  --cov=course_project/safety --cov=course_project/mission \
  --cov=course_project/mission_logging --cov-report=term-missing
```

Вузли ROS 2, обробники станів та взаємодія з ArduPilot перевіряються
сценаріями Т1 - Т5 у симуляції.

## Результати

Журнали пишуться в `~/course_project_logs/`, поза репозиторієм:

- `events_<час>.jsonl`: події місії (`route_created`, `waypoint_reached`,
  `replan`, `mission_end` тощо);
- `results.csv`: показники кожного запуску (довжина шляху, час планування,
  розгорнуті клітини, перебудови, тривалість місії, мінімальна відстань,
  похибка проходження точок, результат).

Примітка: `min_range_m = 0.5` - "не більше 0,5 м", це нижня межа
вимірювання лідара (`range_min = 0.5 м`), а не точна відстань.


## Структура репозиторію

```
src/course_project/
├── course_project/
│   ├── planning/         реалізований алгоритм, згладжування, робота з картою
│   ├── control/          швидкість і напрямок руху
│   ├── mission/          маршрут і цільові точки
│   ├── safety/           правила безпеки (лідар, тайм-аути)
│   ├── mission_logging/  метрики та журнал
│   ├── handlers/         обробники станів місії
│   ├── utils/            геометричні обрахунки, позиція з TF
│   └── *_node.py, main.py   вузли ROS 2 (менеджер місії, планувальник,
│                            слідування, безпека, логер)
├── config/               mission_params.yaml, routes/, experiments/, slam_params.yaml
├── launch/               mission.launch.py
├── models/               модель перешкоди obstacle_box
├── scripts/              запуск, перешкоди, тести
├── RViz/                 конфігурація RViz
└── test/                 модульні тести
```
