"""Reproduce descriptive M2.7 tables and figures from frozen artifacts."""
import json
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from naval_benchmark.engine import digest
from naval_benchmark.metrics import metrics, summarise
from naval_data import load_dataset
from naval_benchmark.final import frozen_configurations

OUT = Path("artifacts/m27-analysis")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    groups = defaultdict(list)
    expected = {digest(cfg) for cfg in frozen_configurations()}
    seen = set()
    for path in sorted(Path("artifacts/m27-final/runs").glob("*.json")):
        record = json.loads(path.read_bytes())
        checksum = record.pop("content_sha256")
        if digest(record) != checksum:
            raise ValueError("Corrupt source")
        cfg = record["configuration"]
        if digest(cfg) not in expected or digest(cfg) in seen:
            raise ValueError("Unexpected or duplicate configuration")
        seen.add(digest(cfg))
        records.append(record)
        groups[(cfg["protocol"], cfg["estimator"])].append(record)
    if seen != expected:
        raise ValueError("Incomplete final results")
    tables = []
    for record in records:
        cfg = record["configuration"]
        validation_cfg = cfg | {"mode": "validation"}
        validation = json.loads((Path("artifacts/m27-validation/runs") /
                                 (digest(validation_cfg)+".json")).read_bytes())
        content = dict(validation)
        checksum = content.pop("content_sha256")
        if digest(content) != checksum:
            raise ValueError("Validation artifact checksum mismatch")
        tables.append({"protocol":cfg["protocol"], "fold":cfg["fold"], "family":cfg["estimator"],
                       "metrics":record["aggregate"], "regimes":record["regimes"],
                       "worst_regimes":record["summary"], "runtime":record["runtime"],
                       "validation":validation["aggregate"]})
    (OUT/"fold-results.json").write_text(json.dumps(tables, indent=2))
    summaries = {}
    for (protocol,family), values in sorted(groups.items()):
        fold_scores = {r["configuration"]["fold"]:r["aggregate"] for r in values}
        summary = ({"scenarios": fold_scores} if protocol == "blocked-region"
                   else {"fold_macro_and_worst":summarise(fold_scores)})
        if protocol != "blocked-region":
            summary["pooled"] = metrics([row for r in values for row in r["records"]])
        if protocol == "operating-point":
            for label, speeds in (("interior",range(6,25,3)), ("boundary",(3,27))):
                summary[label] = metrics([row for r in values for row in r["records"] if row["speed"] in speeds])
                summary[label+"_macro_and_worst"] = summarise({
                    r["configuration"]["fold"]:r["aggregate"] for r in values
                    if r["records"][0]["speed"] in speeds})
        summaries[protocol+"/"+family] = summary
    (OUT/"summaries.json").write_text(json.dumps(summaries, indent=2))
    plt.rcParams.update({"font.size":9,"svg.hashsalt":"m27"})
    def save(name):
        plt.tight_layout()
        plt.savefig(OUT/(name+".png"),dpi=180)
        plt.savefig(OUT/(name+".svg"),metadata={"Date":None})
        plt.close()
    for protocol in ("random-row","operating-point","condition-pair","blocked-region"):
        plt.figure(figsize=(9,4))
        for family in sorted({r["family"] for r in tables}):
            rows = sorted([r for r in tables if r["protocol"]==protocol and r["family"]==family],key=lambda r:r["fold"])
            plt.plot([r["fold"] for r in rows],
                     [sum(t["normalised_mae"] for t in r["metrics"]["targets"].values())/2 for r in rows],
                     "o-",label=family)
        plt.xticks(rotation=35,ha="right"); plt.ylabel("Mean range-normalised MAE"); plt.title(protocol)
        plt.legend(ncol=7); save("normalised-"+protocol)
    # Every family is displayed; panels use one protocol at a time.
    for target_index,target in enumerate(("kMc","kMt")):
        fig,axes=plt.subplots(2,4,figsize=(13,6))
        for ax,family in zip(axes.flat,sorted({r["family"] for r in tables})):
            rows=[row for r in groups[("operating-point",family)] for row in r["records"]]
            actual=np.array([r["actual"][target_index] for r in rows])
            predicted=np.array([r["prediction"][target_index] for r in rows])
            ax.scatter(actual,predicted,s=1,alpha=.15); ax.plot([actual.min(),actual.max()],[actual.min(),actual.max()],"k--")
            ax.set_title(family); ax.set_xlabel("Reference coefficient"); ax.set_ylabel("Estimate")
        axes.flat[-1].axis("off"); save("predicted-reference-"+target)
        fig,axes=plt.subplots(1,2,figsize=(11,4))
        for family in sorted({r["family"] for r in tables}):
            items=sorted(groups[("operating-point",family)],key=lambda r:r["records"][0]["speed"])
            axes[0].plot([r["records"][0]["speed"] for r in items],
                         [r["aggregate"]["targets"][target]["mae"] for r in items],"o-",label=family)
            errors=[row["prediction"][target_index]-row["actual"][target_index] for r in items for row in r["records"]]
            axes[1].hist(errors,bins=60,histtype="step",density=True,label=family)
        axes[0].set_xlabel("Held-out speed (knots)"); axes[0].set_ylabel("MAE (coefficient)")
        axes[1].set_xlabel("Signed error (coefficient)"); axes[1].set_ylabel("Density"); axes[0].legend()
        save("speed-and-residual-"+target)
    fig, axes = plt.subplots(2,2,figsize=(11,7))
    for ax, protocol in zip(axes.flat,("random-row","condition-pair","operating-point","blocked-region")):
        for family in sorted({r["family"] for r in tables}):
            items=[r for r in tables if r["family"]==family and r["protocol"]==protocol]
            ax.scatter([r["runtime"]["fit_seconds"]+r["runtime"]["predict_seconds"] for r in items],
                       [sum(t["normalised_mae"] for t in r["metrics"]["targets"].values())/2 for r in items],label=family)
        ax.set_title(protocol); ax.set_xlabel("Fit + prediction seconds"); ax.set_ylabel("Mean range-normalised MAE")
    axes.flat[0].legend(ncol=4)
    save("cost-accuracy")
    data = load_dataset("navalplantmaintenance.csv")
    fig, axes = plt.subplots(1,2,figsize=(9,4))
    pairs = sorted({r[-2:] for r in data.rows})
    points = sorted({r[:2] for r in data.rows})
    axes[0].scatter([r[0] for r in pairs], [r[1] for r in pairs],s=2)
    axes[0].set_xlabel("Compressor multiplier kMc"); axes[0].set_ylabel("Turbine multiplier kMt")
    axes[1].scatter([r[0] for r in points],[r[1] for r in points])
    axes[1].set_xlabel("Lever setting"); axes[1].set_ylabel("Speed (knots)")
    save("grid-structure")
    for j,target in enumerate(("kMc","kMt")):
        fig,axes=plt.subplots(2,4,figsize=(13,6))
        for ax,family in zip(axes.flat,sorted({r["family"] for r in tables})):
            cells=defaultdict(list)
            for r in groups[("operating-point",family)]:
                for row in r["records"]:
                    source=data.rows[row["id"]-1]
                    cells[(round(source[-2]*1000)-950,round(source[-1]*1000)-975)].append(
                        abs(row["prediction"][j]-row["actual"][j]))
            image=np.full((26,51),np.nan)
            for (c,t),errors in cells.items():
                image[t,c]=np.mean(errors)
            im=ax.imshow(image,origin="lower",aspect="auto",extent=(.9495,1.0005,.9745,1.0005))
            fig.colorbar(im,ax=ax,label="MAE (coefficient)")
            ax.set_title(family); ax.set_xlabel("kMc"); ax.set_ylabel("kMt")
        axes.flat[-1].axis("off"); save("degradation-error-"+target)
    plt.figure(figsize=(10,4))
    for family in sorted({r["family"] for r in tables}):
        items=[r for r in tables if r["protocol"]=="blocked-region" and r["family"]==family]
        items.sort(key=lambda r:r["fold"])
        plt.plot([r["fold"] for r in items],[r["metrics"]["joint_success"] for r in items],"o-",label=family)
    plt.xticks(rotation=35,ha="right"); plt.ylabel("Joint one-grid-step success fraction")
    plt.legend(ncol=7); save("blocked-joint-success")
    for protocol in ("random-row","condition-pair","operating-point"):
        ranking=[]
        for family in sorted({r["family"] for r in tables}):
            report=summaries[protocol+"/"+family]["pooled"]
            ranking.append((sum(t["normalised_mae"] for t in report["targets"].values())/2,family,
                            report["targets"]["kMc"]["mae"],report["targets"]["kMt"]["mae"],report["joint_success"]))
        print(protocol, sorted(ranking))


if __name__=="__main__":
    main()
