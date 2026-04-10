from fastmcp import FastMCP
import psutil
import shutil
import platform

# Initialize FastMCP server
mcp = FastMCP("SystemMonitor")


@mcp.tool()
def get_cpu_usage() -> dict:
    """Get the current CPU usage percentage and core count."""
    return {
        "usage_percent": psutil.cpu_percent(interval=1),
        "physical_cores": psutil.cpu_count(logical=False),
        "total_cores": psutil.cpu_count(logical=True),
        "frequency_mhz": psutil.cpu_freq().current if psutil.cpu_freq() else "N/A"
    }


@mcp.tool()
def get_memory_usage() -> dict:
    """Check RAM and Swap memory statistics."""
    mem = psutil.virtual_memory()
    return {
        "total_gb": round(mem.total / (1024**3), 2),
        "available_gb": round(mem.available / (1024**3), 2),
        "used_percent": mem.percent
    }


@mcp.tool()
def get_disk_space() -> dict:
    """Check free and used disk space on the primary partition."""
    total, used, free = shutil.disk_usage("/")
    return {
        "total_gb": total // (2**30),
        "used_gb": used // (2**30),
        "free_gb": free // (2**30),
        "percent_used": round((used / total) * 100, 2)
    }


@mcp.tool()
def get_battery_status() -> dict:
    """Check battery level and whether the computer is plugged in."""
    battery = psutil.sensors_battery()
    if battery is None:
        return {"status": "No battery detected (likely a desktop)"}

    return {
        "percent": battery.percent,
        "power_plugged": battery.power_plugged,
        "seconds_left": battery.secsleft if battery.secsleft != -1 else "Calculating..."
    }


@mcp.tool()
def get_system_info() -> dict:
    """Retrieve general OS and architecture information."""
    return {
        "os": platform.system(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor()
    }


if __name__ == "__main__":
    # Use stdio transport for local integration with Claude Desktop or other clients
    mcp.run(transport="stdio")
