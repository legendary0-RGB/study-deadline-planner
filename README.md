# Study Deadline Planner

面向学生的课程截止日期管理命令行工具。读取 JSON 任务清单，统计已逾期、今日到期、未到期及已完成任务，并按截止日期和优先级安排待办顺序，帮助学生发现需要优先完成的课程作业。

- 支持按课程筛选，以及按需显示已完成任务。
- 对日期、任务名称、课程、优先级和完成状态进行校验。
- 只使用 Python 标准库，无需安装第三方依赖。

## 快速开始

环境要求为 Python 3.10 或更高版本。在克隆或解压本项目后，进入项目根目录执行：

```bash
python -m study_deadline_planner examples/tasks.json --today 2027-01-04
```

示例清单包含 5 个任务，其中 1 个已逾期、2 个今日到期、1 个将来到期、1 个已完成。默认只列出待办任务。`--today` 用于固定参考日期以复现实验结果，省略它时使用用户本地日期。

```bash
python -m study_deadline_planner examples/tasks.json --today 2027-01-04 --course "Open Source" --include-completed
python -m study_deadline_planner --help
```

## 任务清单格式

任务文件使用 UTF-8 编码，顶层为 JSON 数组。示例见 [`examples/tasks.json`](examples/tasks.json)。每个任务的格式如下：

```json
[
  {
    "title": "Lab report",
    "course": "Operating Systems",
    "deadline": "2027-01-04",
    "priority": "high",
    "completed": false
  }
]
```

- `title`、`course`：非空字符串。
- `deadline`：有效日期，格式为 `YYYY-MM-DD`。
- `priority`：`high`、`medium` 或 `low`。
- `completed`：布尔值，可省略，默认为 `false`。

逾期天数为截止日期与参考日期的差值，负数表示已逾期。待办任务先按日期升序排序，同日按高、中、低优先级排序，再按任务标题排序。若显示已完成任务，它们排在待办任务后面。课程筛选忽略英文字母大小写，统计范围为筛选后的全部记录。

## 本地测试

在项目根目录使用标准库 `unittest` 运行自动化测试：

```bash
python -m unittest discover -s tests -v
```

测试覆盖示例加载、截止状态与剩余天数、排序、课程筛选、完成状态、统计、无效字段、记录定位以及命令行正常与异常情况。

## 项目结构

```text
study-deadline-planner/
├── study_deadline_planner/  # 任务模型、业务规则与命令行入口
├── examples/tasks.json      # 可复现的演示输入
├── tests/test_planner.py    # 自动化测试
├── README.md
├── CONTRIBUTING.md
└── LICENSE
```

## 参与贡献与许可证

欢迎通过 Issue 报告问题或提出功能建议，通过 Pull Request 贡献代码、测试和文档。提交前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。项目采用 [MIT License](LICENSE)。
