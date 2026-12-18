#!/usr/bin/env python3
"""Estimate raw weight bytes only. No model loads, packages, or network."""
import argparse
from decimal import Decimal, InvalidOperation

MODELS = {"Nano": Decimal("95.2"), "Flash": Decimal("422.1")}

def positive(text):
    try:
        x = Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("use a positive decimal number")
    if not x.is_finite() or x <= 0:
        raise argparse.ArgumentTypeError("use a positive decimal number")
    return x

def weight_gb(params_in_billions, bits_per_weight):
    """Decimal GB: billions of params * bits per weight / 8."""
    return params_in_billions * bits_per_weight / 8

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bits", type=positive, default=Decimal(4))
    args = parser.parse_args()
    for name, p in MODELS.items():
        print(f"Mistral 5 {name:<5} {p:>5}B total  ->  {weight_gb(p,args.bits):>6.2f} GB")
    print("Ideal raw weights only: excludes quantization overhead, KV cache and runtime memory.")

if __name__ == "__main__":
    main()
