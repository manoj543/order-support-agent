# Order Support Agent

Ask about a sample order using plain English. FastAPI accepts the question, LangChain runs a tool-calling loop, and Groq supplies the chat model. The response includes the answer and the names of the tools that actually ran.

## Run locally on Windows

From this directory in PowerShell, with Python 3.12 installed:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:GROQ_API_KEY = Read-Host "Enter your Groq API key" -MaskInput
$env:GROQ_MODEL = "llama-3.3-70b-versatile"
.\.venv\Scripts\python -m uvicorn main:app --reload
```

The masked input command requires PowerShell 7.1+. In Windows PowerShell 5.1 you can set GROQ_API_KEY through your IDE's run configuration and launch Uvicorn from that configuration instead. On macOS/Linux, create the venv with python3.12, activate it with `source .venv/bin/activate`, export the two variables and run `python -m uvicorn main:app --reload`.

Open http://127.0.0.1:8000/docs, expand **POST /ask**, select **Try it out**, and execute:

```json
{"question": "Can I return order 1042?"}
```

Example response (wording varies):

```json
{"answer": "Yes. Your desk lamp was delivered 5 days ago, within the 14-day return window.", "tools_used": ["get_order", "get_return_policy"]}
```

## Compare the decisions

| Question | Expected behavior |
| --- | --- |
| Where is order 1043? | Look up the order and report that the shirt is in transit. |
| Can I return order 1042? | Look up the lamp, then its home-category policy. Five days is inside the 14-day window. |
| Can I return order 1044? | Apply the same policy to the mug. Eighteen days exceeds the window. |
| Where is my order? | Ask for an order ID without calling a tool. |
| Where is order 9999? | Report the unsuccessful lookup and ask the user to check the ID. |

Each request is independent. After a clarification, send the complete question with its ID. The data is a fixed snapshot and the demo only answers questions.

## Follow a request in the code

1. **main.py** validates the question and passes it to the agent.
2. **agent.py** registers the tools with LangChain's `create_agent`. The model chooses a tool and supplies its arguments. LangChain executes the Python function and sends its result back to the model. A return question can require a second lookup before the model has enough information to answer.
3. **order_tools.py** holds the sample orders and category policies. The service collects tool names from the resulting LangChain tool messages.

## Run the offline tests

Install the development dependencies in the same virtual environment and run the tests from this directory:

```powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m pytest -q
```

The API test uses a scripted chat model to exercise the real LangChain loop and both Python tools. No API key is required for tests. To check the live model's routing, compare the prompts above with the returned tools_used list.

If Groq reports an unavailable model, select a tool-capable model enabled for your Groq project, update GROQ_MODEL and restart Uvicorn. See the [Groq tool-use model table](https://console.groq.com/docs/tool-use/overview) and [LangChain agent documentation](https://docs.langchain.com/oss/python/langchain/agents).
