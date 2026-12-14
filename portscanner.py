#!/usr/bin/env python3
"""
PortScanner - Çoklu iş parçacıklı TCP port tarayıcı.

YALNIZCA kendi sistemlerinizde veya yazılı izniniz olan sistemlerde kullanın.
İzinsiz port taraması birçok ülkede yasa dışıdır.
"""

import argparse
import json
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

# En sık kullanılan portlar (--top seçeneği için)
COMMON_PORTS = [
    20, 21, 22, 23, 25, 53, 67, 80, 110, 111, 123, 135, 139, 143, 161,
    389, 443, 445, 465, 514, 587, 631, 993, 995, 1433, 1521, 2049, 3306,
    3389, 5432, 5900, 6379, 8000, 8080, 8443, 9200, 27017,
]

HTTP_PORTS = {80, 8000, 8080, 8443, 443}


def parse_ports(spec: str) -> list[int]:
    """'22,80,100-200' formatındaki metni port listesine çevirir."""
    ports = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = part.split("-", 1)
            start, end = int(start), int(end)
            if start > end:
                raise ValueError(f"Geçersiz aralık: {part}")
            ports.update(range(start, end + 1))
        else:
            ports.add(int(part))
    for p in ports:
        if not 1 <= p <= 65535:
            raise ValueError(f"Port 1-65535 arasında olmalı: {p}")
    return sorted(ports)


def service_name(port: int) -> str:
    """Port numarasına karşılık gelen standart servis adını döndürür."""
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "bilinmiyor"


def grab_banner(sock: socket.socket, host: str, port: int) -> str:
    """Açık porttan banner (servis bilgisi) okumaya çalışır."""
    try:
        sock.settimeout(1.5)
        if port in HTTP_PORTS:
            sock.sendall(f"HEAD / HTTP/1.0\r\nHost: {host}\r\n\r\n".encode())
        data = sock.recv(256)
        return data.decode(errors="ignore").strip().splitlines()[0][:100] if data else ""
    except (OSError, IndexError):
        return ""


def scan_port(host: str, port: int, timeout: float, banner: bool) -> dict | None:
    """Tek bir portu tarar. Açıksa sonuç sözlüğü, değilse None döndürür."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            if sock.connect_ex((host, port)) == 0:
                result = {"port": port, "service": service_name(port), "banner": ""}
                if banner:
                    result["banner"] = grab_banner(sock, host, port)
                return result
    except OSError:
        pass
    return None


def run_scan(host: str, ports: list[int], threads: int, timeout: float, banner: bool) -> list[dict]:
    """Portları paralel olarak tarar ve açık olanları döndürür."""
    open_ports = []
    done = 0
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = [pool.submit(scan_port, host, p, timeout, banner) for p in ports]
        for future in as_completed(futures):
            done += 1
            result = future.result()
            if result:
                open_ports.append(result)
            print(f"\rİlerleme: {done}/{len(ports)}", end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)
    return sorted(open_ports, key=lambda r: r["port"])


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Çoklu iş parçacıklı TCP port tarayıcı (yalnızca izinli sistemlerde kullanın)."
    )
    parser.add_argument("target", help="Hedef IP adresi veya alan adı (örn. 127.0.0.1)")
    parser.add_argument("-p", "--ports", default="1-1024",
                        help="Taranacak portlar (örn. 22,80,443 veya 1-1000). Varsayılan: 1-1024")
    parser.add_argument("--top", action="store_true", help="Yalnızca en yaygın portları tara")
    parser.add_argument("-t", "--threads", type=int, default=100, help="İş parçacığı sayısı (varsayılan: 100)")
    parser.add_argument("--timeout", type=float, default=1.0, help="Bağlantı zaman aşımı, saniye (varsayılan: 1.0)")
    parser.add_argument("-b", "--banner", action="store_true", help="Servis banner bilgisini okumaya çalış")
    parser.add_argument("-o", "--output", help="Sonuçları JSON dosyasına kaydet (örn. sonuc.json)")
    args = parser.parse_args()

    try:
        ports = COMMON_PORTS if args.top else parse_ports(args.ports)
    except ValueError as e:
        print(f"Hata: {e}", file=sys.stderr)
        return 1

    try:
        ip = socket.gethostbyname(args.target)
    except socket.gaierror:
        print(f"Hata: '{args.target}' çözümlenemedi.", file=sys.stderr)
        return 1

    print(f"Hedef: {args.target} ({ip}) | {len(ports)} port taranıyor...")
    start = time.time()
    try:
        results = run_scan(ip, ports, args.threads, args.timeout, args.banner)
    except KeyboardInterrupt:
        print("\nTarama kullanıcı tarafından durduruldu.")
        return 130
    elapsed = time.time() - start

    print(f"\n{'PORT':<8}{'SERVİS':<15}BANNER")
    print("-" * 50)
    for r in results:
        print(f"{r['port']:<8}{r['service']:<15}{r['banner']}")
    print(f"\n{len(results)} açık port bulundu. Süre: {elapsed:.2f} sn")

    if args.output:
        report = {
            "target": args.target,
            "ip": ip,
            "scanned_ports": len(ports),
            "date": datetime.now().isoformat(timespec="seconds"),
            "duration_seconds": round(elapsed, 2),
            "open_ports": results,
        }
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"Rapor kaydedildi: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())