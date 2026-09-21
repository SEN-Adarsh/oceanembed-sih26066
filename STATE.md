# OceanEmbed — Session State (updated 2026-09-15)

## Status: Phase B COMPLETE (units bug found+fixed, hybrid ViT champion). Phase C chain (eval/casestudy/emb/product) running on Colab.

## CRITICAL DISCOVERY (2026-09-15)
13_baselines.py never denormalized preds/truth — its "rmse_c" was in NORMALIZED units.
The old scoreboard ("MLP 0.411 beats U-Net 0.694") was a units artifact. Fixed + rerun.

## The TRUE scoreboard (mean RMSE °C over 15 depths)

| Model | val 2023 | test 2024 |
|---|---|---|
| Climatology (doy) | 0.958 | 0.936 |
| Per-pixel MLP (14-256-256-15) | 0.746 | 0.780 |
| Hybrid trunk-only (per-pixel) | 0.683 | — |
| hybrid3 (lr 3e-4, aux 0.25, 60ep) | 0.640 | — |
| **OceanEmbedHybrid hybrid1 (champion)** | **0.627** | eval running |
| (old U-Net main, crop-trained) | 0.594 crop-val | 0.694 full-field vs GLORYS |

Prior session's Argo numbers (old U-Net ckpt): model-vs-Argo 0.838°C corr 0.911; GLORYS-vs-Argo 0.69°C corr 0.934.

## HEADLINE RESULTS (hybrid1, this session, all verified °C)
- vs GLORYS 2024 (full field): 0.663°C mean over 15 depths (old U-Net: 0.694)
- vs independent Argo 2024 (39,100 matchups): 0.821°C, corr 0.918
  (GLORYS itself vs Argo: 0.690°C, corr 0.934 — GLORYS assimilates Argo; we're satellite-only)
- Model BEATS GLORYS vs Argo at 1000m (0.330 vs 0.385). Worst gap at 100-125m (1.69/1.51 vs 1.33/1.16).
- Embedding linear probe R2 (basin-mean T): 0.97 surface, 0.82-0.90 thermocline, 0.53-0.75 deep.
- Local copies: results/{eval_glorys_2024,eval_argo_model,glorys_vs_argo,baseline_metrics}.json,
  checkpoints/hybrid_checkpoint_best.pt (18MB, epoch 5).

## Architecture (final): OceanEmbedHybrid (10_model.py)
Per-pixel trunk (1x1 convs 14→384→384→192, GELU, no norm) → base head (192→15)
+ patch-embed (8×8, 192) → sine pos-2D → 4-layer pre-LN transformer (d=192, 8 heads, ff=768, dropout 0.1) → bilinear up ×8 → zero-init residual head.
4.54M params. Joint end-to-end training, bf16, AdamW lr 3e-4 wd 0.05, cosine+warmup 500, 40 epochs full-field batch 8. Best at ~ep 8 (early-stop would help next time).
Embedding = 192-d (trunk feature mean) per day; per-column embedding map available via feat.

## Run inventory (this session, VM /content/oceanembedd_runs/)
- hybrid1: BEST 0.6269 (ckpt on VM + https://transfer.archivete.am/tXovw/checkpoint_best.pt)
- hybrid2: killed (fp32 lr 1e-3 aux 0.5, unstable)
- hybrid3: 0.6396 (https://transfer.archivete.am/Ip1fl/checkpoint_best.pt)
- trunk1: 0.6832 (https://transfer.archivete.am/ZmpDN/checkpoint_best.pt) — trunk-only ablation ref
- baselines2: corrected °C baselines (https://transfer.archivete.am/baseline_metrics_C.json after chain)

## VM data (fresh VM rebuild procedure — works)
Manifest-driven download: local → transfer.archivete.am (oed2_ prefix) → VM. ~35 min for 10 GB at ~4 MB/s aggregate (2 parallel streams). Files: X/Y 2015-2024, masks, stats, argo_profiles_ps15.npz, all code. Verify downloads by CONTENT (size check missed a stale-file false positive once).

## Gotchas (new this session)
- 13_baselines units bug (fixed; denormalize before metrics).
- NaN×0=NaN in masked metrics — use np.where(m, d², 0).
- Verify code downloads functionally (call the function), not by string grep.
- Colab cell runs that block >~60s time out MCP — poll via get_cells includeOutputs or a status cell.
- 12_train val metric is correct °C (denormalizes); 14_eval correct too.

## Ablations (val 2023, 20-ep runs; full model 0.6269)
- remove SSH (sla,adt): 0.6735 (+0.047) — **the key non-SST input** (dynamic height -> thermocline)
- remove SSS: 0.6310 (+0.004) — marginal
- remove winds (u10,v10): 0.6255 (-0.001) — no contribution (redundant w/ SST/SSH)
- remove currents (uo,vo,ugos,vgos): 0.6247 (-0.002) — no contribution
Histories in results/ablations/, figure fig7_ablations.png. Story: surface geostrophy (SSH) carries the subsurface signal; winds/currents are redundant at 0.25-deg daily.

## Backup URL registry (transfer.archivete.am, ~14-day retention from 2026-09-15; ALL key items also local)
- Product NetCDF 2024 (293MB): https://transfer.archivete.am/AnjrF/prod_oceanembed_temp_2024.nc  [local: results\product\]
- hybrid1 champion ckpt: https://transfer.archivete.am/tXovw/checkpoint_best.pt  [local: checkpoints\hybrid_checkpoint_best.pt]
- trunk1 ckpt / history: ZmpDN / oKCnB  [local ckpt]
- hybrid3 ckpt / history: Ip1fl / FB71B  [local ckpt]
- Ablation ckpts: sss=O3omU u10v10=HT4ZJ slaadt=D0RWO currents=onL5V (histories cFTrf/8meg5/lDKyV/EwBXn)  [local: checkpoints\ablations\]
- eval_glorys_2024.json=13pLBQ eval_argo_model.json=6z3WQ glorys_vs_argo.json=sqxzQ
- baseline_metrics_C.json=dN2ax  embeddings_2024=zvHir  pred_2024_first8=Ayw1U  argo_scatter=fK1A7
- emb_analysis: json=Fceey npz=SyeFl  casestudy: summary=PwdCU remal=RALV5 upwelling=RlGyq westcoast=uL4mL
(prefix https://transfer.archivete.am/<code>/<name>; all also local under results\)

## Session close checklist (all done)
- VM: nothing running (ABLATIONS_ALL_DONE). Notebook can be closed/discarded.
- Local: datasets\training (10GB, verified), all ckpts, all results JSONs/npz, 18 figures, product NetCDF, working demo.
- Demo run: streamlit run scripts/train/19_demo.py  (CPU, 0.4 s/day).

## Local files
- Data: `datasets\training\{X,Y}_{2015..2024}.npy + masks.npz + stats.json` (train 2015-22, val 2023, test 2024), `datasets\era5_daily\`, `datasets\{ostia,glorys_ps15,duacs,currents,sss,bathymetry,argo_eval,argo_incois}\`, raw argo quarterly.
- Code: `scripts\prep\{06_argo_eval_prep,07a_era5_to_daily,07_harmonize}.py`; `scripts\train\{10_model,11_dataset,12_train,13_baselines,14_eval}.py` (10_model.py on disk = v2 dense-skip + pad16).
- Checkpoints: `checkpoints\{main,main2,main3,main4}_checkpoint_best.pt` (~44 MB each) + train logs.
- Results: `results\{eval_glorys_2024,eval_argo_model,glorys_vs_argo,baseline_metrics}.json`.
- Note: main ckpt = epoch 3 (best-crop-val 0.594, fast overfit); eval used it.

## Remote backups (transfer.archivete.am, ~14-day retention — re-upload if expired)
- Checkpoints: main=qpANG/main_checkpoint_best.pt, main2=1TRP9, main3=xIOrW, main4=NmelW
- Eval: eval_glorys_2024=Xrztk, eval_argo_model=O80HA, glorys_vs_argo=11UMUs, embeddings_2024=cwaLL, pred_2024_first8=2tUu2, baseline_metrics=gmUmf
- Data manifests: datasets\phaseA_manifest.json + aux_manifest.json + urls.json (keys: ostia_sst_*, glorys_ps15_*, duacs_ssh_*, globcurrent_uv_*, sss_weekly, era5_daily_*)
- PS PDF (read, OCR'd): SIH26066 (1).pdf at D:\OceanEmbedd\

## Resume checklist
1. Reconnect Colab (fresh VM): re-download shards via the URLs above (harmonize.py re-runnable, but shards already built — direct X/Y download preferable) OR just re-run the harmonize pipeline from raw .nc (all still on archivete).
2. Build two-stage hybrid model (trunk 1×1 + residual U-Net), train: expect < 0.43 vs GLORYS.
3. Ablations (−SSS, −winds, −SLA, −currents): use `--ablate sss` etc. in 12_train.py.
4. Phase C rest: cyclone Remal (May 2024) case study, seasonal skill breakdown, embedding UMAP + linear probe (embeddings_2024.npy already extracted).
5. Phase D: demo (Streamlit, BoB/AS), product NetCDF, PPT figure pack.
6. User task pending: NASA Earthdata account (OSCAR/CCMP exact-PS products) — optional.

## Gotchas learned
- Colab GPU was RTX PRO 6000 Blackwell; bf16 autocast fine; ~6-14 s/epoch.
- MCP run_code_cell times out on long cells — poll via status cell; short sleeps (user credits!).
- 101×241 needs pad-to-16 in U-Net; crops 96 OK.
- Argo day indexing: profiles npz time is datetime64 anchored 2015-01-01; predictions per-year need year offset (fixed in 14_eval.py).
- PowerShell: avoid inline python -c with f-strings/quotes — write temp .py files.
