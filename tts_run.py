"""Запуск edge-tts с системным набором сертификатов (SSL_CERT_FILE), если он задан: проверка TLS остаётся включённой."""
import os
import certifi
_ca = os.environ.get("SSL_CERT_FILE")
if _ca and os.path.exists(_ca): certifi.where = lambda: _ca
from edge_tts.__main__ import main as main
main()
