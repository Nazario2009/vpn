import subprocess
import os
import platform

WG_INTERFACE = "wg0"
DEV_MODE = os.getenv("DEV_MODE", "").lower() in ("1", "true", "yes") or platform.system() == "Windows"


def run_cmd(cmd: str) -> str:
    if DEV_MODE:
        return ""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(f"Command failed: {cmd}\n{result.stderr}")
    return result.stdout.strip()


def generate_keys():
    if DEV_MODE:
        return ("DEV_PRIVATE_KEY", "DEV_PUBLIC_KEY")
    private_key = run_cmd("wg genkey")
    public_key = run_cmd(f"echo '{private_key}' | wg pubkey")
    return private_key.strip(), public_key.strip()


def add_peer(public_key: str, allowed_ip: str):
    if DEV_MODE:
        return
    cmd = f"sudo wg set {WG_INTERFACE} peer {public_key} allowed-ips {allowed_ip}"
    run_cmd(cmd)
    run_cmd(f"sudo wg-quick save {WG_INTERFACE}")


def remove_peer(public_key: str):
    if DEV_MODE:
        return
    cmd = f"sudo wg set {WG_INTERFACE} peer {public_key} remove"
    run_cmd(cmd)
    run_cmd(f"sudo wg-quick save {WG_INTERFACE}")



    # TyC+fn8lsanIU0qicJHz7gHuNmun5pG4KTCO7xwI+zc=