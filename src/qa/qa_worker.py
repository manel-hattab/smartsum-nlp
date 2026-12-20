import sys
import json
import traceback
from transformers import pipeline

def send(data):
    print(json.dumps(data, ensure_ascii=False), flush=True)

try:
    model_name = sys.argv[1]

    print("Loading CamemBERT...", file=sys.stderr, flush=True)

    qa = pipeline(
        "question-answering",
        model=model_name,
        tokenizer=model_name,
        device=-1,
        framework="pt"
    )

    send({"status": "ready"})

except Exception as e:
    send({
        "status": "error",
        "message": f"{type(e).__name__}: {e}"
    })
    sys.exit(1)

for line in sys.stdin:
    try:
        request = json.loads(line)

        if request.get("action") == "shutdown":
            break

        result = qa(
            question=request["question"],
            context=request["context"],
            top_k=request.get("top_k", 1),
            max_answer_len=100
        )

        send({
            "status": "ok",
            "result": result
        })

    except Exception as e:
        send({
            "status": "error",
            "message": f"{type(e).__name__}: {e}"
        })
