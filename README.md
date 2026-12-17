# Faceless Studio — public content

Everything here is **finished and meant to be seen**: Instagram and Facebook can only post a file from a public link,
and the worksheets website is public. All code, plans, trackers and keys live in the private **faceless-studio** repo.
No keys or tokens are ever stored here.

| Folder | What it holds |
|---|---|
| `carousel/` | Life of P worksheet carousels, 1080x1350 (stays here until switchover so live posting links keep working; then moves to `life-of-p/carousel/`) |
| `life-of-p/worksheets-site/` | Copy of the lifeofpworksheets.com website (the live site still runs from lifeofp-worksheets until switchover) |
| `life-of-p/reels/` | Finished Life of P Shorts/reels |
| `curious-minds/` | Finished puzzle reels and posters |
| `flow-and-formula/` | Finished Flow & Formula reels |
| `rankrush/` | RankRush finished files (reels themselves are release assets) |
| Releases | Finished videos and thumbnails, tagged by brand: `lop-…` Life of P, `cm-…` Curious Minds, `ff-…` Flow & Formula |

## Switchover checklist
1. Run **Migrate releases** (needs the `MIGRATION_READ_TOKEN` secret here) to copy every finished video from the old repos.
2. Re-sync `life-of-p/worksheets-site/` from lifeofp-worksheets, point the nightly worksheet agent here, move the
   custom domain lifeofpworksheets.com to this repo's GitHub Pages.
3. Move `carousel/` to `life-of-p/carousel/` and update `MEDIA_BASE_URL` in faceless-studio.
4. Rename this repo to `faceless-studio-public`.
5. Archive lifeofp-videos, lifeofp-worksheets and curiousminds-puzzles.
