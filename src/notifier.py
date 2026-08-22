import json
import logging
import urllib.error
import urllib.request

logger = logging.getLogger(__name__)


class NotificationError(Exception):
    """Falha ao enviar a notificacao (rede, timeout ou erro da API)."""


class Notifier:
    def send(self, message: str) -> None:
        raise NotImplementedError


class ConsoleNotifier(Notifier):
    """Notificador de apoio para desenvolvimento/testes locais."""

    def send(self, message: str) -> None:
        logger.info("Alerta enviado (console)")
        print(message)


class TelegramNotifier(Notifier):
    def __init__(self, bot_token: str, chat_id: str, timeout: int = 10):
        if not bot_token or not chat_id:
            raise ValueError("TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID sao obrigatorios.")
        self._url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        self._chat_id = chat_id
        self._timeout = timeout

    def send(self, message: str) -> None:
        payload = json.dumps({"chat_id": self._chat_id, "text": message}).encode(
            "utf-8"
        )
        request = urllib.request.Request(
            self._url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise NotificationError(
                f"Falha de rede ao enviar mensagem ao Telegram: {exc}"
            ) from exc
        except json.JSONDecodeError as exc:
            raise NotificationError(f"Resposta invalida do Telegram: {exc}") from exc

        if not body.get("ok"):
            raise NotificationError(f"Telegram retornou erro: {body}")

        logger.info("Alerta enviado (telegram)")
