import argparse
import json
from pathlib import Path
from .engine import FEATURES, evaluate, official_inputs, config_check


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["features","validate","plan","dry"])
    parser.add_argument("paths",nargs="*",help="dataset manifest configuration")
    args=parser.parse_args()
    if args.command=="features":
        print(json.dumps(FEATURES))
        return
    if len(args.paths)!=3:
        parser.error("Expected dataset manifest configuration")
    dataset,manifest=official_inputs(*args.paths[:2])
    cfg=json.loads(Path(args.paths[2]).read_text())
    fold=config_check(cfg,manifest)
    if args.command=="dry":
        if cfg["mode"]!="dry":
            parser.error("Official dry runs require dry mode")
        print(json.dumps(evaluate(dataset,manifest,cfg,None)))
    else:
        print(json.dumps({"fold":fold["id"],"configuration":cfg,"features":FEATURES[cfg["policy"]]}))


if __name__=="__main__":
    main()
