# Dummy MCP Server

테스트/학습용 MCP 서버입니다. 계산, 시간 조회, 아이템 CRUD, 텍스트 포맷 등 5가지 툴을 제공합니다.

---

## 시스템 요구사항 (Windows)

- **Windows 10/11**
- **Python 3.10 이상**
- Python 설치 시 반드시 **"Add Python to PATH"** 체크

Python 버전 확인:
```cmd
python --version
```

> **주의:** Windows에서 `python` 명령이 없으면 `py` 명령을 사용하세요.  
> CMD에서 한글이 깨지는 경우 `chcp 65001` 입력 후 재시도하세요.

---

## 설치

```cmd
git clone 
cd dummy-mcp

python -m vend venv
venv\Scripts\activate.bat

pip install mcp pydantic
```

PowerShell을 사용하는 경우:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
pip install mcp pydantic
```

---

## Operations

### 1. `calculate` — 수학 계산

두 숫자로 사칙연산을 수행합니다.

| 파라미터 | 타입 | 필수 | 설명 |
|---|---|---|---|
| `a` | number | ✅ | 첫 번째 숫자 |
| `b` | number | ✅ | 두 번째 숫자 |
| `operation` | string | ✅ | `add` / `subtract` / `multiply` / `divide` |

**예시:**
```json
{ "a": 10, "b": 3, "operation": "multiply" }
```
```json
{ "result": 30.0, "operation": "multiply", "a": 10.0, "b": 3.0 }
```

---

### 2. `get_time` — 현재 시간 조회

서버의 현재 시간을 반환합니다.

| 파라미터 | 타입 | 필수 | 설명 |
|---|---|---|---|
| `timezone` | string | ❌ | 타임존 이름 (예: `Asia/Seoul`, `UTC`) |

> **주의:** 타임존 파라미터를 받지만 실제 변환은 하지 않고 서버 로컬 시간을 반환합니다.

**예시:**
```json
{ "timezone": "Asia/Seoul" }
```
```json
{ "timezone": "Asia/Seoul", "time": "2026-06-04T01:00:00.000000" }
```

---

### 3. `search_items` — 아이템 검색

내장된 50개 샘플 아이템을 검색합니다. (카테고리: Development, Design, Marketing, Sales, Support)

| 파라미터 | 타입 | 필수 | 설명 |
|---|---|---|---|
| `query` | string | ❌ | 검색어 (이름 기준, 미입력 시 전체 반환) |
| `limit` | integer | ❌ | 반환 개수 (기본값: 20) |
| `offset` | integer | ❌ | 시작 위치 (기본값: 0) |

**예시:**
```json
{ "query": "Item 1", "limit": 5, "offset": 0 }
```
```json
{ "total": 6, "count": 5, "offset": 0, "items": [...] }
```

---

### 4. `create_item` — 아이템 생성

새 아이템을 생성합니다. (메모리에만 저장, 서버 재시작 시 초기화)

| 파라미터 | 타입 | 필수 | 설명 |
|---|---|---|---|
| `name` | string | ✅ | 아이템 이름 |
| `description` | string | ❌ | 설명 |
| `tags` | array | ❌ | 태그 목록 |

**예시:**
```json
{ "name": "새 프로젝트", "description": "테스트용", "tags": ["test", "demo"] }
```
```json
{ "id": "item-247", "name": "새 프로젝트", "description": "테스트용", "tags": ["test", "demo"], "created_at": "..." }
```

---

### 5. `format_text` — 텍스트 포맷 변환

텍스트를 지정한 형식으로 변환합니다.

| 파라미터 | 타입 | 필수 | 설명 |
|---|---|---|---|
| `text` | string | ✅ | 변환할 텍스트 |
| `format_type` | string | ✅ | `uppercase` / `lowercase` / `title` / `reverse` |

**예시:**
```json
{ "text": "hello world", "format_type": "title" }
```
```
Hello World
```

---

## Claude Code 연결

프로젝트 루트의 `.mcp.json`에 아래 설정을 추가합니다:

```json
{
  "mcpServers": {
    "dummy": {
      "command": "python",
      "args": ["server.py의 FULL PATH"]
    }
  }
}
```

`.claude/settings.local.json`에서 활성화:

```json
{
  "enabledMcpjsonServers": ["dummy"]
}
```

Claude Code 재시작 후 툴이 `mcp__dummy__*` 형태로 등록됩니다.

---

## Gemini CLI 연결

`~/.gemini/settings.json` (없으면 생성)에 추가합니다:

```json
{
  "mcpServers": {
    "dummy": {
      "command": "python",
      "args": ["server.py의 FULL PATH"]
    }
  }
}
```

또는 프로젝트 단위로 적용하려면 `.gemini/settings.json`:

```json
{
  "mcpServers": {
    "dummy": {
      "command": "python",
      "args": ["server.py의 FULL PATH"]
    }
  }
}
```

Gemini CLI 재시작 후 툴이 자동으로 등록됩니다.

---

## 동작 방식

stdio 트랜스포트를 사용합니다. Claude Code / Gemini CLI가 시작될 때 `py server.py` 프로세스를 한 번 실행하고, 이후 모든 툴 호출은 stdin/stdout으로 JSON 메시지를 주고받습니다. 매 호출마다 재시작하지 않습니다.

```
CLI 시작 → py server.py 실행 (상시 대기)
             ↕ stdin/stdout (JSON-RPC)
툴 호출 → 결과 반환
```

---

## 트러블슈팅

**`py` 명령을 찾을 수 없음**
```cmd
where py
# 없으면 python으로 대체
```
`.mcp.json`의 `"command": "py"` → `"command": "python"` 으로 변경

**패키지 import 오류**
```cmd
venv\Scripts\activate.bat
pip install mcp pydantic
```
venv를 사용하는 경우 `.mcp.json`의 command를 venv 경로로 지정:
```json
{
  "command": "C:\\Users\\sanglee\\cpdemo\\dummy-mcp\\venv\\Scripts\\python.exe",
  "args": ["C:\\Users\\sanglee\\cpdemo\\dummy-mcp\\server.py"]
}
```
