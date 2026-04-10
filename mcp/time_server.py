from datetime import datetime
from zoneinfo import ZoneInfo
from fastmcp import FastMCP

# Initialisation du serveur
mcp = FastMCP("TimeManager")


@mcp.tool()
def get_current_time(timezone: str = "UTC") -> str:
    """
    Récupère l'heure exacte au moment de l'appel.
    Fuseaux recommandés : 'Europe/Paris', 'America/New_York', 'UTC'.
    """
    try:
        # L'heure est calculée dynamiquement ici
        now = datetime.now(ZoneInfo(timezone))
        return now.strftime("%Y-%m-%d %H:%M:%S %Z")
    except Exception as e:
        return f"Erreur : Fuseau horaire non reconnu. {str(e)}"


@mcp.tool()
def get_current_date(timezone: str = "UTC") -> str:
    """
    Récupère la date actuelle uniquement.
    Format : YYYY-MM-DD
    """
    try:
        now = datetime.now(ZoneInfo(timezone))
        return now.strftime("%Y-%m-%d")
    except Exception as e:
        return f"Erreur : Fuseau horaire non reconnu. {str(e)}"


@mcp.tool()
def time_until_deadline(deadline: str) -> str:
    """
    Calcule le temps restant entre 'maintenant' et une date limite.
    Format attendu : 'YYYY-MM-DD HH:MM:SS'
    """
    fmt = "%Y-%m-%d %H:%M:%S"
    try:
        target = datetime.strptime(deadline, fmt)
        # 'now' est rafraîchi à chaque appel de l'outil
        now = datetime.now()

        if target < now:
            return "La date limite est déjà passée."

        diff = target - now
        heures, reste = divmod(diff.seconds, 3600)
        minutes, _ = divmod(reste, 60)

        return f"Temps restant : {diff.days}j {heures}h {minutes}m"
    except ValueError:
        return "Erreur : Utilisez le format 'YYYY-MM-DD HH:MM:SS'"


@mcp.tool()
def is_it_business_hours(timezone: str = "Europe/Paris") -> str:
    """
    Vérifie si nous sommes actuellement dans les heures de bureau (9h-18h, Lun-Ven).
    """
    try:
        now = datetime.now(ZoneInfo(timezone))
        is_weekday = now.weekday() < 5
        is_hours = 9 <= now.hour < 18

        status = "OUVERT" if (is_weekday and is_hours) else "FERMÉ"
        return f"Statut actuel à {timezone} : {status} ({now.strftime('%H:%M')})"
    except Exception as e:
        return f"Erreur : {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
