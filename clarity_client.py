"""
Microsoft Clarity API Client
Documentação: https://learn.microsoft.com/en-us/clarity/clarity-api
"""

import os
import random
from datetime import datetime, timedelta

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

CLARITY_BASE_URL = "https://www.clarity.ms/export-data/api/v1"


class ClarityClient:
    """Cliente para a API do Microsoft Clarity."""

    def __init__(self, project_id: str | None = None, api_token: str | None = None):
        self.project_id = project_id or os.getenv("CLARITY_PROJECT_ID", "")
        self.api_token = api_token or os.getenv("CLARITY_API_TOKEN", "")
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
        }

    @property
    def is_configured(self) -> bool:
        return bool(self.project_id and self.api_token)

    def _get(self, endpoint: str, params: dict | None = None) -> dict:
        url = f"{CLARITY_BASE_URL}/{self.project_id}/{endpoint}"
        resp = requests.get(url, headers=self.headers, params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # Métricas agregadas
    # ------------------------------------------------------------------
    def get_metrics(self, start_date: str, end_date: str) -> dict:
        """
        Retorna métricas agregadas do projeto.
        start_date / end_date: formato 'YYYY-MM-DD'
        """
        return self._get("metrics", {"startDate": start_date, "endDate": end_date})

    def get_pages(self, start_date: str, end_date: str, top: int = 20) -> dict:
        """Top páginas por sessões."""
        return self._get(
            "pages",
            {"startDate": start_date, "endDate": end_date, "top": top},
        )

    def get_devices(self, start_date: str, end_date: str) -> dict:
        """Breakdown por tipo de dispositivo."""
        return self._get("devices", {"startDate": start_date, "endDate": end_date})

    def get_daily_metrics(self, start_date: str, end_date: str) -> dict:
        """Métricas diárias para gráficos de tendência."""
        return self._get(
            "metrics",
            {"startDate": start_date, "endDate": end_date, "granularity": "daily"},
        )


# ------------------------------------------------------------------
# Dados de demonstração (usados quando as credenciais não estão configuradas)
# ------------------------------------------------------------------

def _rng_seed(days_ago: int, metric: str) -> float:
    """Semente determinística para dados de demo consistentes."""
    random.seed(hash(f"{days_ago}-{metric}") % (2**32))
    return random.random()


def get_demo_data(days: int = 30) -> dict:
    """
    Gera dados realistas de demonstração para visualização.
    Simula métricas típicas de um projeto de médio porte.
    """
    today = datetime.today()

    # Tendência diária
    daily = []
    for i in range(days):
        d = today - timedelta(days=days - i - 1)
        weekend = d.weekday() >= 5
        base_sessions = 420 if not weekend else 180

        random.seed(i * 7 + 1)
        sessions = int(base_sessions * (0.7 + 0.6 * random.random()))
        users = int(sessions * (0.7 + 0.15 * random.random()))
        pageviews = int(sessions * (2.1 + 1.2 * random.random()))

        daily.append(
            {
                "date": d.strftime("%Y-%m-%d"),
                "sessions": sessions,
                "users": users,
                "pageviews": pageviews,
                "bounce_rate": round(35 + 25 * random.random(), 1),
                "avg_session_duration": round(90 + 120 * random.random(), 0),
                "scroll_depth": round(45 + 30 * random.random(), 1),
            }
        )

    df_daily = pd.DataFrame(daily)

    # Resumo geral
    total_sessions = df_daily["sessions"].sum()
    total_users = df_daily["users"].sum()
    total_pageviews = df_daily["pageviews"].sum()

    overview = {
        "total_sessions": int(total_sessions),
        "total_users": int(total_users),
        "total_pageviews": int(total_pageviews),
        "bounce_rate": round(df_daily["bounce_rate"].mean(), 1),
        "avg_session_duration": round(df_daily["avg_session_duration"].mean(), 0),
        "avg_scroll_depth": round(df_daily["scroll_depth"].mean(), 1),
        "rage_clicks": int(total_sessions * 0.043),
        "dead_clicks": int(total_sessions * 0.087),
        "js_errors": int(total_sessions * 0.021),
    }

    # Top páginas
    pages_data = [
        {"page": "/", "sessions": int(total_sessions * 0.31), "bounce_rate": 38.2, "avg_duration": 145},
        {"page": "/produto", "sessions": int(total_sessions * 0.18), "bounce_rate": 29.1, "avg_duration": 210},
        {"page": "/sobre", "sessions": int(total_sessions * 0.11), "bounce_rate": 52.7, "avg_duration": 88},
        {"page": "/contato", "sessions": int(total_sessions * 0.09), "bounce_rate": 41.3, "avg_duration": 73},
        {"page": "/blog", "sessions": int(total_sessions * 0.08), "bounce_rate": 33.8, "avg_duration": 195},
        {"page": "/faq", "sessions": int(total_sessions * 0.07), "bounce_rate": 25.4, "avg_duration": 162},
        {"page": "/checkout", "sessions": int(total_sessions * 0.05), "bounce_rate": 18.9, "avg_duration": 285},
        {"page": "/login", "sessions": int(total_sessions * 0.04), "bounce_rate": 22.1, "avg_duration": 95},
        {"page": "/perfil", "sessions": int(total_sessions * 0.04), "bounce_rate": 15.6, "avg_duration": 178},
        {"page": "/politica", "sessions": int(total_sessions * 0.03), "bounce_rate": 61.2, "avg_duration": 62},
    ]

    # Dispositivos
    devices_data = [
        {"device": "Mobile", "sessions": int(total_sessions * 0.58), "pct": 58.0},
        {"device": "Desktop", "sessions": int(total_sessions * 0.34), "pct": 34.0},
        {"device": "Tablet", "sessions": int(total_sessions * 0.08), "pct": 8.0},
    ]

    # Navegadores
    browsers_data = [
        {"browser": "Chrome", "sessions": int(total_sessions * 0.62)},
        {"browser": "Safari", "sessions": int(total_sessions * 0.19)},
        {"browser": "Firefox", "sessions": int(total_sessions * 0.09)},
        {"browser": "Edge", "sessions": int(total_sessions * 0.07)},
        {"browser": "Outros", "sessions": int(total_sessions * 0.03)},
    ]

    return {
        "overview": overview,
        "daily": df_daily,
        "pages": pd.DataFrame(pages_data),
        "devices": pd.DataFrame(devices_data),
        "browsers": pd.DataFrame(browsers_data),
        "project_name": "Demo Project (Clarity)",
        "period_label": f"Últimos {days} dias",
    }


def fetch_dashboard_data(client: ClarityClient, days: int = 30) -> dict:
    """
    Busca dados reais da API do Clarity.
    Retorna um dicionário com o mesmo schema de get_demo_data().
    """
    end = datetime.today()
    start = end - timedelta(days=days)
    start_str = start.strftime("%Y-%m-%d")
    end_str = end.strftime("%Y-%m-%d")

    raw_metrics = client.get_metrics(start_str, end_str)
    raw_pages = client.get_pages(start_str, end_str)
    raw_devices = client.get_devices(start_str, end_str)
    raw_daily = client.get_daily_metrics(start_str, end_str)

    # --- Parse overview ---
    m = raw_metrics.get("data", raw_metrics)
    overview = {
        "total_sessions": m.get("totalSessions", 0),
        "total_users": m.get("totalUsers", 0),
        "total_pageviews": m.get("totalPageviews", 0),
        "bounce_rate": m.get("bounceRate", 0),
        "avg_session_duration": m.get("avgSessionDuration", 0),
        "avg_scroll_depth": m.get("avgScrollDepth", 0),
        "rage_clicks": m.get("rageClicks", 0),
        "dead_clicks": m.get("deadClicks", 0),
        "js_errors": m.get("jsErrors", 0),
    }

    # --- Parse daily ---
    daily_records = raw_daily.get("data", [])
    df_daily = pd.DataFrame(daily_records) if daily_records else pd.DataFrame()

    # --- Parse pages ---
    pages_records = raw_pages.get("data", [])
    df_pages = pd.DataFrame(pages_records) if pages_records else pd.DataFrame()

    # --- Parse devices ---
    devices_records = raw_devices.get("data", [])
    df_devices = pd.DataFrame(devices_records) if devices_records else pd.DataFrame()

    return {
        "overview": overview,
        "daily": df_daily,
        "pages": df_pages,
        "devices": df_devices,
        "browsers": pd.DataFrame(),
        "project_name": f"Projeto {client.project_id}",
        "period_label": f"Últimos {days} dias",
    }
