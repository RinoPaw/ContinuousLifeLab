import argparse
import json
from .reference import replay, ref

def main():
    p = argparse.ArgumentParser(description="Replay frozen original 9B reference")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--tau", type=float, required=True, help="stock recovery time constant")
    p.add_argument("--arm", choices=ref.ARMS, default="fixed20")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    r = replay(a.seed, a.tau, a.out, a.arm)
    print(json.dumps(r["audit"], indent=2))

if __name__ == "__main__":
    main()
