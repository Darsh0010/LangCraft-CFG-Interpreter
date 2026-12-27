# LangCraft

## Simple Programming Language Interpreter Using CFG

LangCraft is a web-based programming language
interpreter developed using Theory of Computation
concepts, particularly Context-Free Grammar and
recursive descent parsing.

## Features

- Custom programming language
- Lexical analysis
- CFG-based syntax validation
- Abstract Syntax Tree visualization
- Arithmetic computations
- Variable declarations and assignments
- If-else statements
- While loops
- Production rule tracing
- Runtime and syntax error detection
- Integrated code editor
- Automated interpreter tests

## Technologies Used

- Python
- FastAPI
- React
- Vite
- Monaco Editor
- Pytest

## Start Backend

From the project root:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 -m uvicorn backend.main:app --reload
```

## Start Frontend

```bash
cd frontend
npm ci
npm run dev
```

## Run Tests

From the project root:

```bash
python3 -m pytest -v tests
```

## Example Program

```javascript
let a = 10;
let b = 20;
print(a + b);
```

Output: 30

## Academic Details

Course: Theory of Computation
Course Code: BCS503
Assignment: 2
Institution: Bangalore Institute of Technology
Academic Year: 2026-2027