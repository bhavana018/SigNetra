import argparse
import os
import sys

from sigcore.schema import (
    AnalysisResult, Provenance, FileInfo, FormatCandidate, SignalResult,
    ModeId, Param, Verification, Uncertainty, BitsInfo
)
from sigcore.io.reader import read_wav, sniff_format, sha256sum
from sigcore.params.estimator import estimate_fsk_params
from sigcore.demod.fsk import demodulate_fsk
from sigcore.protocols.rtty_ita2 import decode_ita2
from sigcore.modes import identify_mode

def analyze_file(filename: str, out_json: str):
    if not os.path.exists(filename):
        print(f"File not found: {filename}")
        sys.exit(1)
        
    file_sha = sha256sum(filename)
    sniff = sniff_format(filename)
    
    iq, fs = read_wav(filename)
    params_res = estimate_fsk_params(iq, fs)
    shift = params_res["shift"]["value"]
    baud = params_res["baud"]["value"]
    snr = params_res["snr"]["value"]
    
    soft, hard = demodulate_fsk(iq, fs, baud, shift)
    
    # Try decoding
    passed, text, metrics, inv = decode_ita2(hard, try_polarity=True)
    
    mode_info = identify_mode("2FSK", baud, shift, "ITA2")
    
    mode_id = ModeId(**mode_info) if mode_info else None
    
    ver = Verification(
        tier="SOFT" if passed else "NONE",
        check="ITA2 start/stop framing + readable-text ratio",
        passed=passed,
        metric=metrics.get("framing_ratio", 0.0),
        threshold=0.85,
        detail=f"Framing: {metrics.get('framing_ratio', 0.0):.2f}, Text: {metrics.get('readable_ratio', 0.0):.2f}",
        why_not_hard="RTTY has no CRC"
    )
    
    params = {
        "sample_rate": Param("sample_rate", fs, "Hz", status="ESTIMATED"),
        "shift": Param("shift", shift, "Hz", 
                       uncertainty=Uncertainty(plus_minus=params_res["shift"]["std"], n=params_res["shift"]["n"]),
                       status="ESTIMATED"),
        "baud": Param("baud", baud, "Bd", 
                      uncertainty=Uncertainty(plus_minus=params_res["baud"]["std"], n=params_res["baud"]["n"]),
                      status="ESTIMATED"),
        "snr": Param("snr", snr, "dB", status="ESTIMATED"),
        "modulation": Param("modulation", "2FSK", status="ESTIMATED"),
        "polarity_inverted": Param("polarity_inverted", inv, status="VERIFIED" if passed else "ESTIMATED")
    }
    
    sig_res = SignalResult(
        signal_id="S1",
        box={"f_lo": -shift, "f_hi": shift, "t0": 0.0, "t1": len(iq)/fs},
        mode=mode_id,
        params=params,
        bits=BitsInfo(decoded_bits=hard.tolist()[:100]), # Just store a snippet
        text=text,
        verification=ver
    )
    
    prov = Provenance(
        file_sha256=file_sha,
        file_name=os.path.basename(filename),
        file_size=os.path.getsize(filename),
        engine_version="0.1.0",
        config_sha256="",
        model_sha256="",
        analyst="cli",
    )
    
    file_info = FileInfo(
        format_selected=sniff.get("format_selected", "wav"),
        candidates=[FormatCandidate(**c) for c in sniff.get("candidates", [])],
        header_info=sniff.get("header_info", {})
    )
    
    res = AnalysisResult(
        provenance=prov,
        file=file_info,
        signals=[sig_res]
    )
    
    with open(out_json, "w") as f:
        f.write(res.to_json())
        
    print(f"Analysis complete. Wrote to {out_json}")
    if passed:
        print(f"Decoded text: {text}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SigNetra CLI")
    parser.add_argument("command", help="Command to run (analyze)")
    parser.add_argument("file", help="File to analyze")
    parser.add_argument("--json", help="Output JSON file")
    
    args = parser.parse_args()
    
    if args.command == "analyze":
        if not args.json:
            print("--json is required")
            sys.exit(1)
        analyze_file(args.file, args.json)
    else:
        print("Unknown command")
