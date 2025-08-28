import json
import base64
import io

try:
    import PyPDF2
except ImportError:
    # PyPDF2 precisa estar empacotada no Lambda
    pass

def lambda_handler(event, context):
    try:
        # Pega o body de forma segura
        body = event.get("body", "")
        if not body:
            return {
                "statusCode": 400,
                "body": json.dumps({"erro": "Nenhum body recebido"})
            }

        # Verifica se o body vem em base64
        if event.get("isBase64Encoded", False):
            body_bytes = base64.b64decode(body)
        else:
            body_bytes = body.encode("utf-8")

        # Detecta PDF pelo cabeçalho "%PDF"
        if body_bytes[:4] == b"%PDF":
            reader = PyPDF2.PdfReader(io.BytesIO(body_bytes))
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            char_count = len(text)

        # Detecta TXT ou texto puro
        else:
            # Se veio como base64 (upload de .txt), decodifica
            try:
                text = body_bytes.decode("utf-8")
            except UnicodeDecodeError:
                return {
                    "statusCode": 400,
                    "body": json.dumps({"erro": "Não foi possível decodificar o TXT"})
                }
            char_count = len(text)

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"caracteres": char_count})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"erro": str(e), "event": event})
        }