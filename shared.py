"""קוד משותף לשתי הגרסאות: הכלים, ההגדרות ולולאת השיחה."""
from datetime import datetime

MODEL = "claude-haiku-5-5"   # המודל הזול והמהיר
MAX_STEPS = 5                # הגנה מלולאה אינסופית
SYSTEM_PROMPT = "אתה עוזר קצר ומדויק. ענה בעברית. השתמש בכלים כשצריך."

# הגדרת הכלים - כך Claude יודע אילו כלים קיימים ומה כל אחד מקבל
TOOLS = [
    {
        "name": "calculator",
        "description": "מחשב ביטוי חשבוני, למשל: 12*(3+4)",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
        },
    },
    {
        "name": "get_time",
        "description": "מחזיר את התאריך והשעה הנוכחיים",
        "input_schema": {"type": "object", "properties": {}},
    },
]


def calculator(expression):
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "ביטוי לא חוקי"
    try:
        return str(eval(expression, {"__builtins__": {}}))
    except Exception as error:
        return f"שגיאה בחישוב: {error}"


def get_time():
    return datetime.now().strftime("%d/%m/%Y %H:%M")


def run_tool(name, tool_input):
    """מפעיל את הכלי ש-Claude ביקש ומחזיר את התוצאה כטקסט."""
    print(f"  🔧 {name}({tool_input})")
    if name == "calculator":
        return calculator(tool_input["expression"])
    if name == "get_time":
        return get_time()
    return f"כלי לא מוכר: {name}"


def chat(run_agent):
    """לולאת שיחה בטרמינל. כתבי 'יציאה' כדי לסיים."""
    while True:
        question = input("\nשאלה: ").strip()
        if question in ("יציאה", "exit"):
            break
        if question:
            print("תשובה:", run_agent(question))
