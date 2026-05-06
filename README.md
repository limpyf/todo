# CLI TODO Manager

Simple command-line task manager written in Python.

## Features

- Add, delete, and complete tasks
- Priorities (low/medium/high)
- Deadlines
- Filtering and sorting
- Colorized command-line output
- Store in JSON format

## Usage
```
python main.py add "Buy milk" -p high -d 2026-05-10
python main.py list
python main.py done 1
python main.py delete 1
```
## Installation

```bash
git clone https://github.com/limpyf/todo-cli.git
cd todo-cli
pip install -r requirements.txt