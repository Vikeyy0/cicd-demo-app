
# 🚀 CI/CD Demo App (Python)

![CI](https://github.com/ThisIsMikeyS/cicd-demo-app/actions/workflows/python-app.yml/badge.svg)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg)
![Lint](https://img.shields.io/badge/lint-passing-brightgreen.svg)
![Last Commit](https://img.shields.io/github/last-commit/ThisIsMikeyS/cicd-demo-app)
[![codecov](https://codecov.io/gh/ThisIsMikeyS/cicd-demo-app/branch/main/graph/badge.svg)](https://codecov.io/gh/ThisIsMikeyS/cicd-demo-app)


A minimal Python project to demonstrate continuous integration (CI) and code quality enforcement using GitHub Actions, `unittest`, `coverage.py`, and `flake8`.

---

## ✨ Features

- ✅ Basic Python calculator module (`add`, `subtract`, `multiply`, `divide`)
- 🧪 Unit-tested with `unittest`
- 📊 Coverage reporting via `coverage.py`
- 🧼 Linting enforced using `flake8` for code quality
- 🔁 CI pipeline with GitHub Actions
- 🛠 Compatible with Visual Studio 2022 on Windows 11

---

## 📁 Project Structure

```
CICDDemoApp/
├── src/
│   └── calculator.py            # Application logic
├── tests/
│   └── test_calculator.py       # Unit tests
├── .github/
│   └── workflows/
│       └── python-app.yml       # CI/CD pipeline config
├── .coveragerc                  # Coverage config
├── .flake8                      # Flake8 linting config
├── requirements.txt             # Project dependencies
├── README.md                    # Project documentation
├── LICENSE                      # MIT License
```

---

## 🧪 Running the Tests Locally

```bash
# Run unit tests
python -m unittest discover -s tests

# Run tests with coverage
coverage run -m unittest discover -s tests
coverage report
```

---

## 🧼 Lint Check (flake8)

```bash
flake8 src tests
```

---

## ⚙️ CI/CD Pipeline (GitHub Actions)

This repo includes a GitHub Actions workflow that:

- Runs on `push` and `pull_request` to `main`
- Installs Python 3.10
- Installs dependencies from `requirements.txt`
- Runs `flake8` for code linting
- Runs `unittest` with coverage tracking
- Fails the build if linting or tests fail

Workflow location:

```
.github/workflows/python-app.yml
```

---

## 🚀 Getting Started (Development)

### Prerequisites

- Python 3.10+
- GitHub account
- (Optional) Visual Studio 2022 with Python development tools

### Clone and Run

```bash
git clone https://github.com/ThisIsMikeyS/cicd-demo-app.git
cd cicd-demo-app
python src/calculator.py
```

---

## 🧑‍💻 Author

**Michael Saunders**  
Freelance Software & Systems Developer | Technical Writer  
[LinkedIn](https://www.linkedin.com/in/michael-saunders-805785128/) · [GitHub](https://github.com/ThisIsMikeyS)

---

## 📚 License

This project is licensed under the MIT License – see the `LICENSE` file for details.
## Лабораторная работа: Jenkins, Docker, Ansible

Приложение использует функции калькулятора и принимает HTTP-запросы.
Jenkins, Docker и Ansible работают на одном компьютере с Linux.

### Подготовка и проверки

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-ci.txt
.venv/bin/ansible-galaxy collection install -r ansible/requirements.yml

.venv/bin/flake8 src tests
.venv/bin/coverage run --source=src -m unittest discover -s tests -v
.venv/bin/coverage xml -o coverage.xml
.venv/bin/coverage report -m
```

### Сборка и локальный запуск

```bash
docker build -t student-app:manual .

.venv/bin/ansible-playbook -i localhost, ansible/deploy.yml --syntax-check -e "app_image=student-app:manual app_port=18080"

.venv/bin/ansible-playbook -i localhost, ansible/deploy.yml -e "app_image=student-app:manual app_port=18080"
```

Проверка приложения:

```bash
curl --fail http://127.0.0.1:18080/health
curl --fail "http://127.0.0.1:18080/add?a=2&b=3"
```

Ожидаемые ответы: {"status":"ok"} и {"result":5}.
Неверные числа в /add возвращают HTTP 400.

### Jenkins

Нужно создать Job типа Pipeline, выбрать Pipeline script
и вставить содержимое Jenkinsfile.

Параметры:
- REPO_URL — адрес собственного Fork.
- GIT_BRANCH — ветка, по умолчанию master.
- RUN_TESTS — запуск тестов, по умолчанию true.
- DEPLOY — локальный деплой, по умолчанию false.
- APP_PORT — порт приложения, по умолчанию 18080.

Стадии: Checkout, Validate, Lint, Test, Build Image, Deploy, Verify.
При ошибке проверки сборка образа и деплой не выполняются.
DEPLOY=true разрешён только при RUN_TESTS=true.

Образ получает тег student-app:НОМЕР_СБОРКИ-КОРОТКИЙ_SHA.
Результат сборки и доступные отчёты сохраняются в Jenkins Artifacts.

### Как работает Ansible

Ansible выполняет задачи локально и обращается к Docker
через /var/run/docker.sock. Поэтому SSH здесь не нужен.
Контейнер называется student-app и доступен на 127.0.0.1:18080.

Для проверки идемпотентности нужно повторить запуск плейбука
с тем же образом и портом. Ожидается changed=0.
ID контейнера и время StartedAt должны остаться прежними:

```bash
docker inspect --format '{{.Id}} {{.State.StartedAt}}' student-app
```

### Остановка и удаление учебного контейнера

```bash
docker stop student-app
docker rm student-app
```
