# 调度说明（3日报 / 周报）

本项目支持两层配置：

- 报表模式：`daily` / `tri_daily` / `weekly`
- 系统调度：Windows Task Scheduler（通过 `schedule_manager.py` 管理）

## 1. 报表模式配置

在 `.env` 中配置：

```env
REPORT_MODE=daily
REPORT_WINDOW_DAYS=0
```

说明：

- `REPORT_MODE`：`daily` / `tri_daily` / `weekly`
- `REPORT_WINDOW_DAYS`：`0` 表示自动跟随模式（日报=2天窗口，3日报=3天窗口，周报=7天窗口）
- 如果你填了 `REPORT_WINDOW_DAYS>0`，会覆盖自动窗口

## 2. 调度任务管理

使用 `schedule_manager.py`：

```bash
python schedule_manager.py --help
```

可用子命令：

- `install`：创建/更新计划任务
- `show`：查看计划任务详情
- `remove`：删除计划任务
- `run-once`：立即按指定模式跑一次

## 3. 创建 3日报任务（每3天）

```bash
python schedule_manager.py install \
  --mode tri_daily \
  --time 09:00 \
  --task-name AI-Newsletter-3Day
```

## 4. 创建周报任务（每周）

```bash
python schedule_manager.py install \
  --mode weekly \
  --time 10:00 \
  --weekday MON \
  --task-name AI-Newsletter-Weekly
```

`--weekday` 可选：`MON TUE WED THU FRI SAT SUN`

## 5. 查看/删除任务

```bash
python schedule_manager.py show --task-name AI-Newsletter-3Day
python schedule_manager.py show --task-name AI-Newsletter-Weekly

python schedule_manager.py remove --task-name AI-Newsletter-3Day
python schedule_manager.py remove --task-name AI-Newsletter-Weekly
```

## 6. 灵活调整建议

- 调整运行时间：改 `--time HH:MM`
- 调整周报日期：改 `--weekday`
- 调整取数窗口：改 `--window-days`
- 调整 Python 路径：`--python-path "C:\\Path\\python.exe"`
- 同时保留多个任务：用不同 `--task-name`

## 7. 立即验证

```bash
python schedule_manager.py run-once --mode tri_daily
python schedule_manager.py run-once --mode weekly
```

