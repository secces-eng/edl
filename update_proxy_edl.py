import ipaddress
import urllib.request

MAX_LINES = 25000
OUTPUT_FILE = "proxy_tor_edl.txt"

URLS = [
    "https://check.torproject.org/torbulkexitlist",
    "https://raw.githubusercontent.com/firehol/blocklist-ipsets/master/proxylist.ipset",
]


def fetch_lines(url):
  req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
  with urllib.request.urlopen(req, timeout=30) as resp:
    return resp.read().decode("utf-8", errors="ignore").splitlines()


def main():
  unique_entries = set()

  for url in URLS:
    try:
      lines = fetch_lines(url)
      for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
          continue
        line = line.split()[0]
        try:
          net = ipaddress.ip_network(line, strict=False)
          if net.version == 4:
            unique_entries.add(str(net))
        except ValueError:
          continue
    except Exception as e:
      print(f"Hata ({url}): {e}")

  collapsed = sorted(
      ipaddress.collapse_addresses(
          [ipaddress.ip_network(e, strict=False) for e in unique_entries]
      )
  )
  final_entries = [str(net) for net in collapsed][:MAX_LINES]

  with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(final_entries) + "\n")

  print(f"{OUTPUT_FILE} güncellendi. Toplam kayıt: {len(final_entries)}")


if __name__ == "__main__":
  main()
