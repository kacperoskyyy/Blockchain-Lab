import math
import requests

# --- KONFIGURACJA ---
# Mainnet: "https://mempool.space/api"
# Signet:  "https://mempool.space/signet/api"
API = "https://mempool.space/api"

# pizza: TXID = "a1075db55d416d3ca199f55b6084e2115b9345e16c5cf302fc80e9d5fbf5d48d"
#blok genezy: TXID = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"

TXID = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"

# Opcjonalnie: zdekodowanie scriptsig bloku genezy (Zadanie 2.1)
GENESIS_SCRIPTSIG_HEX = (
    "04ffff001d0104455468652054696d65732030332f4a616e2f3230303920"
    "4368616e63656c6c6f72206f6e206272696e6b206f66207365636f6e6420"
    "6261696c6f757420666f722062616e6b73"
)


def decode_genesis_message(hex_str: str) -> str:
    raw = bytes.fromhex(hex_str)
    decoded = raw.decode("ascii", errors="replace")
    idx = decoded.find("The Times")
    return decoded[idx:] if idx != -1 else decoded


def analyze_transaction(api_url: str, txid: str) -> None:
    tx_resp = requests.get(f"{api_url}/tx/{txid}", timeout=10)
    tx_resp.raise_for_status()
    tx = tx_resp.json()

    tip_resp = requests.get(f"{api_url}/blocks/tip/height", timeout=10)
    tip_resp.raise_for_status()
    tip_height = int(tip_resp.text.strip())

    vins = tx.get("vin", [])
    vouts = tx.get("vout", [])

    is_coinbase = any(
        bool(vin.get("is_coinbase")) or vin.get("prevout") is None
        for vin in vins
    )

    total_in = 0
    input_details = []
    for i, vin in enumerate(vins):
        prevout = vin.get("prevout")
        if prevout is None:
            input_details.append((i, "coinbase", None, None))
        else:
            val = prevout.get("value", 0)
            total_in += val
            input_details.append((
                i,
                prevout.get("scriptpubkey_type", "unknown"),
                prevout.get("scriptpubkey_address"),
                val,
            ))

    total_out = sum(vout.get("value", 0) for vout in vouts)
    weight = tx.get("weight", 0)
    vsize = math.ceil(weight / 4) if weight else 0

    status = tx.get("status", {})
    block_height = status.get("block_height")
    confirmations = (tip_height - block_height + 1) if block_height is not None else 0

    print("=" * 60)
    print(f"TXID: {tx.get('txid', txid)}")
    print(f"Typ transakcji: {'COINBASE' if is_coinbase else 'ZWYKŁA'}")
    print(f"Wejścia: {len(vins)} | Wyjścia: {len(vouts)}")
    print("-" * 60)

    for idx, itype, iaddr, ival in input_details:
        if itype == "coinbase":
            print(f"  Wejście [{idx}]: typ=coinbase (brak prevout)")
        else:
            print(f"  Wejście [{idx}]: typ={itype} | adres={iaddr} | kwota={ival} sat")

    print("-" * 60)
    for idx, vout in enumerate(vouts):
        print(
            f"  Wyjście [{idx}]: typ={vout.get('scriptpubkey_type', 'unknown')} | "
            f"adres={vout.get('scriptpubkey_address')} | "
            f"kwota={vout.get('value', 0)} sat"
        )

    print("-" * 60)
    if not is_coinbase:
        fee = total_in - total_out
        fee_rate = (fee / vsize) if vsize > 0 else 0.0
        print(f"Suma wejść:  {total_in / 1e8:.8f} BTC ({total_in} sat)")
        print(f"Suma wyjść:  {total_out / 1e8:.8f} BTC ({total_out} sat)")
        print(f"Opłata:      {fee / 1e8:.8f} BTC ({fee} sat)")
        print(f"Stawka opł.: {fee_rate:.2f} sat/vB")
    else:
        print(f"Suma wyjść (coinbase): {total_out / 1e8:.8f} BTC ({total_out} sat)")
        print("Opłata: brak (transakcja coinbase)")

    print(f"Rozmiar wirtualny (vsize): {vsize} vB")
    print(f"Blok transakcji: {block_height if block_height is not None else 'niepotwierdzona (mempool)'}")
    print(f"Wysokość tip w sieci: {tip_height}")
    print(f"Liczba potwierdzeń: {confirmations}")
    print("=" * 60)


if __name__ == "__main__":
    print("Tekst z bloku genezy (Zad. 2.1):", decode_genesis_message(GENESIS_SCRIPTSIG_HEX))
    print()
    analyze_transaction(API, TXID)