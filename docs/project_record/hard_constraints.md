<!-- CLAUDE.md section "Hard constraints". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Hard constraints

1. **Existing datasets only.** No real-world or field data collection of any kind.
2. **SEWA images are identifiable patient photographs.** They must never be redistributed, re-uploaded, pasted into any
   chat, or committed to version control. All image processing stays local to the current machine. Only aggregate
   statistics, metrics and figures leave the project. (The same applies to every dataset's images: Eyes-Defy, Girija, CP-AnemiC and any later one.) Never display or describe
   individual images in a Claude session; work with aggregates.
3. Published outputs must cite every dataset actually used and its associated publication: currently Eyes-Defy-Anemia
   (Dimauro et al., IEEE DataPort doi:10.21227/t5s2-4j73, plus the papers the depositors ask to be cited), and SEWA if
   it is used. CP-AnemiC is NOT cited as a data source (excluded). Girija et al. (doi:10.21227/n7km-nr64) is cited as
   a data source ONLY for the label-free analyses its scoped status permits (amended 2026-12-09, Phase 8.2).
4. The project is developed across multiple machines. No code may assume a specific GPU, VRAM size, RAM size, or absolute
   path.
5. Tracked outputs (`docs/`, `results/`, `logs/`) are aggregate-only: no participant identifiers, no per-participant
   rows. Statistics for any stratum with fewer than 10 participants are suppressed. Participant-level tables live only in
   `data/` (git-ignored).
6. **The score-displacement decomposition (Claim 1b) requires PAIRED images:** the same image in clean and perturbed
   form. It is therefore a PRE-DEPLOYMENT STRESS TEST and NEVER a deployment monitor; on unpaired natural shift it can
   be tested only at the level of the whole score distribution. Any manuscript text describing it must say so
   explicitly. (Added 2026-12-09, Phase 7.1; correction 2.)
7. **Power ceiling on the current cohorts (standing constraint, recorded 2026-12-09, Phase 8.2; not a phase finding).**
   At n = 217 (Eyes-Defy) and n = 1,366 (Girija), none of the blind-regime effects can be told apart from zero:
   Eyes-Defy gamma ΔAUROC −0.027 against MDE80 0.072; Girija exposure −0.020 against 0.040; JPEG +0.006 against 0.049.
   All their CIs contain 0. **"Calibration moved while AUROC held" cannot be demonstrated on this data by any
   method.** P3 of Claim 1b cannot be tested here. Any future phase that proposes to demonstrate the blind regime on
   these cohorts MUST BE REFUSED on this basis. Only a larger dataset (SEWA, NiADA or a Phase 8.5 lead) or a design
   whose MDE is shown in advance to be below the effect lifts this constraint.

### Code conventions that enforce the constraints

- All paths come from `src/pallorshift/config.py` (`PROJECT_ROOT` derived from `Path(__file__).resolve()`). Use
  `pathlib.Path` only; never string path concatenation, never absolute paths.
- Device via `config.get_device()` (CUDA if available, else CPU). Hardware via `utils.hardware.describe_hardware()`: detect
  and record, never assert.
- Process data incrementally (shards/batches); never assume large RAM.
- `.gitignore` excludes all of `data/` (except `.gitkeep`), all image/media, array/parquet/pickle formats and model weights.
  `results/figures`, `results/tables`, `results/metrics` are explicitly allowed (aggregate outputs only; never save patient
  images or crops there). Do not weaken `.gitignore`. Before every commit, check that no image or data file is staged.
- **Figures:** every figure is saved through `pallorshift.utils.figures.save_figure(fig, name, contains_imagery, dpi=300,
  formats=None)`; direct `savefig` calls are not permitted. `contains_imagery` is required (no default). True routes to
  `results/figures_private/` (`config.FIGURES_PRIVATE`, git-ignored, only `.gitkeep` tracked): use it for anything with
  patient image content (crops, segmentation overlays, vessel maps, heatmaps/attention maps over images, montages).
  False routes to `results/figures/`. Every save is logged to `logs/figure_saves.log` (timestamp, path, flag).
- **Pre-commit guard:** `scripts/check_no_private_data.py` inspects the STAGED files and blocks the commit if any is under
  `data/` or `results/figures_private/` (except `.gitkeep`), has an image/video/DICOM extension (jpg jpeg png tif tiff bmp
  webp gif mp4 avi mov dcm), an array/table/weight extension (parquet arrow h5 hdf5 npz npy pkl pt pth ckpt safetensors),
  case-insensitive, or is named `.env`. Installed as `.git/hooks/pre-commit` (calls the venv Python explicitly); a
  versioned copy is `scripts/pre-commit-hook.sh`. The hook does not travel with a clone: reinstall on every machine.
  The guard blocks PNG everywhere, including `results/figures/`, so `save_figure` writes non-imagery figures as **both
  .svg and .pdf by default and raises an error if .png is requested for them**. Imagery figures default to .png in the
  untracked private directory. Do not bypass the guard with `--no-verify`. `.gitignore` and the guard block the same
  image set, gif included.
- `RANDOM_SEED = 42` everywhere.
